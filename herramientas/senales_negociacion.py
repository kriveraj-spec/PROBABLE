"""Compara si el VWAP y el número de transacciones mejoran las decisiones de dos horas."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.direccion_dos_horas import elegir, flujos, liquidar, preparar
from herramientas.entrenar_entradas import evaluar as evaluar_original
from herramientas.entrenar_entradas import leer_bloques
from probable.entradas_dos_horas import RASGOS, entrenar, muestras, puntuar
from probable.g01 import DURACION

CLAUDE = {
    "SPY",
    "QQQ",
    "IWM",
    "DIA",
    "XLE",
    "XLF",
    "XLK",
    "XLV",
    "TLT",
    "GLD",
    "CPER",
    "FCX",
    "SCCO",
    "NVDA",
    "AAPL",
    "MSFT",
}
VARIANTES = {
    "base": [],
    "vwap": ["distancia_vwap"],
    "transacciones": ["intensidad"],
    "conjunta": ["distancia_vwap", "intensidad"],
}


def nuevas_senales(panel, barras):
    """Dos barras exactas, cerradas antes de la decisión. La referencia de actividad va retrasada."""
    b = barras.set_index("timestamp")
    if not b.index.is_unique:
        raise ValueError("Duplicados por símbolo")
    prev, ult = (b.reindex(panel.index - k * DURACION).set_axis(panel.index) for k in (2, 1))
    volumen = prev.volume + ult.volume
    precio = (prev.vwap * prev.volume + ult.vwap * ult.volume) / volumen.where(volumen > 0)
    conteo = (prev.trade_count + ult.trade_count).where(
        (prev.trade_count > 0) & (ult.trade_count > 0)
    )
    mediana = conteo.groupby(panel.tarde).transform(lambda x: x.shift().rolling(20).median())
    return panel.assign(
        distancia_vwap=(ult.close / precio.where((prev.vwap > 0) & (ult.vwap > 0)) - 1)
        / panel.riesgo,
        intensidad=np.sign(panel.impulso) * np.log(conteo / mediana.where(mediana > 0)),
    ).replace([np.inf, -np.inf], np.nan)


def comparar(f):
    filas, mercados = [], []
    for anio in range(2018, 2022):
        corte = pd.Timestamp(f"{anio}-01-01", tz="UTC")
        cal = f.loc[f.salida < corte]
        pr = f.loc[f.index.year == anio]
        for nombre, extras in VARIANTES.items():
            modelos = entrenar(cal, "objetivo", RASGOS + extras)
            q = puntuar(pr, modelos)
            if q.empty or not np.isfinite(q.bruto).all():
                raise ValueError(f"Sin cobertura evaluable en {anio}")
            if nombre == "base":
                mercados.append(q[["activo", "bruto", "tarde"]])
            d = liquidar(elegir(q, True))
            d["n_candidatos"] = q.groupby(level=0).size()
            filas.append(
                d[["activo", "lado", "neto_ejecutado", "salida", "n_candidatos"]].assign(
                    variante=nombre
                )
            )
    return pd.concat(filas), pd.concat(mercados)


def cambios(resultados):
    base = resultados.loc[resultados.variante.eq("base"), ["activo", "lado", "neto_ejecutado"]]
    d = resultados.join(base.add_suffix("_base"), validate="many_to_one")
    d["cambio"] = d.lado.ne(d.lado_base) | (d.lado.ne("esperar") & d.activo.ne(d.activo_base))
    d["delta"] = d.neto_ejecutado - d.neto_ejecutado_base
    return d


def con_memoria(d):
    elegidas = []
    for anio, actual in d.groupby(d.index.year):
        previas = d[d.salida < pd.Timestamp(f"{anio}-01-01", tz="UTC")]
        nombre, mejor = "base", 0.0
        for variante in list(VARIANTES)[1:]:
            v = previas[previas.variante.eq(variante)]
            if v.cambio.sum() >= 20 and v.delta.mean() > mejor:
                nombre, mejor = variante, v.delta.mean()
        elegidas.append(
            actual[actual.variante.eq(nombre)].assign(modelo_elegido=nombre, variante="memoria")
        )
    return pd.concat(elegidas)


def control_frecuencia(decisiones, mercado, replicas=10000):
    """Reasigna las órdenes entre turnos con idéntico universo operable, año y hora."""
    rng = np.random.default_rng(84)
    bruto = mercado.reset_index().pivot(index="decision", columns="activo", values="bruto")
    bruto = bruto.reindex(decisiones.index)
    codigos = {a: i + 1 for i, a in enumerate(bruto.columns)}
    lados = decisiones.lado.map({"largo": 1, "corto": -1, "esperar": 0})
    ordenes = (decisiones.activo.map(codigos) * lados).to_numpy(dtype=int)
    horarios = mercado.groupby(level=0).tarde.first().reindex(decisiones.index)
    mascara = bruto.notna().to_numpy()
    claves = pd.DataFrame(
        {
            "anio": decisiones.index.year,
            "turno": horarios.to_numpy(),
            "universo": [fila.tobytes() for fila in mascara],
        }
    )
    acumulado = np.zeros(replicas)
    observado = 0.0
    for indices in claves.groupby(["anio", "turno", "universo"]).indices.values():
        cod = ordenes[indices]
        r = bruto.iloc[indices].to_numpy()
        largo, corto = flujos(r)
        # Las columnas en orden inverso permiten indexar los cortos con -1, -2, ...
        pagos = np.column_stack([np.zeros(len(indices)), largo, corto[:, ::-1]])
        tiempos = np.arange(len(indices))
        observado += pagos[tiempos, cod].sum()
        if np.all(cod == cod[0]):
            acumulado += pagos[tiempos, cod].sum()
            continue
        for i in range(0, replicas, 128):
            lote = min(128, replicas - i)
            perm = rng.permuted(np.tile(cod, (lote, 1)), axis=1)
            acumulado[i : i + lote] += pagos[tiempos, perm].sum(axis=1)
    if not np.isclose(observado, decisiones.neto_ejecutado.sum(), atol=1e-10, rtol=0):
        raise ValueError("El control no reproduce los flujos reales")
    factor = 1e4 / len(decisiones)
    p = (1 + np.count_nonzero(acumulado >= observado - 1e-12)) / (1 + replicas)
    return {
        "azar_pb_turno": acumulado.mean() * factor,
        "exceso_pb_turno": (observado - acumulado.mean()) * factor,
        "p_control": p,
        "replicas": replicas,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parquet", type=Path, nargs="+")
    parser.add_argument(
        "--claude16", action="store_true", help="Exige el universo de 16 símbolos de Claude"
    )
    parser.add_argument("--salidas", type=Path, default=Path("salidas/senales_negociacion"))
    args = parser.parse_args()
    paneles, originales, vistos = [], [], set()
    for ticker, b in leer_bloques(args.parquet, ("vwap", "trade_count")):
        if args.claude16 and ticker not in CLAUDE:
            continue
        if ticker in vistos:
            raise ValueError(f"Símbolo repetido: {ticker}")
        vistos.add(ticker)
        p = muestras(b).assign(activo=ticker)
        originales.append(p)
        riesgo = preparar(p)[["riesgo", "objetivo"]]
        paneles.append(nuevas_senales(p.join(riesgo), b))
    if args.claude16 and vistos != CLAUDE:
        raise ValueError(f"Faltan históricos SIP: {sorted(CLAUDE - vistos)}")
    if not paneles:
        raise ValueError("Sin históricos")
    p = pd.concat(paneles).sort_index().dropna(subset=VARIANTES["conjunta"])
    resultados, mercado = comparar(p)
    d = cambios(resultados)
    d = pd.concat([d, con_memoria(d)])
    original = evaluar_original(pd.concat(originales).sort_index())
    args.salidas.mkdir(parents=True, exist_ok=True)
    original.to_csv(args.salidas / "referencia_original.csv")
    if args.claude16:
        referencia = pd.DataFrame(
            {"turnos_claude": [499, 501, 504, 503], "compras_claude": [187, 60, 150, 111]},
            index=pd.Index(range(2018, 2022), name="anio"),
        )
        grupos = original.groupby(original.index.year)
        referencia["turnos_reproducidos"] = grupos.size()
        referencia["compras_reproducidas"] = (
            original.accion.eq("abrir_simulado").groupby(original.index.year).sum()
        )
        referencia["coinciden_conteos"] = (
            referencia.turnos_claude == referencia.turnos_reproducidos
        ) & (referencia.compras_claude == referencia.compras_reproducidas)
        referencia.to_csv(args.salidas / "contraste_claude.csv")
        print(referencia.to_string())
    d.to_csv(args.salidas / "decisiones.csv")
    ids = sorted(vistos)
    print("Universo:", ", ".join(ids))
    resumen = []
    for v, f in d.groupby("variante", sort=False):
        c = f.loc[f.cambio]
        resumen.append(
            {
                "variante": v,
                **control_frecuencia(f, mercado),
                "turnos": len(f),
                "cambios": len(c),
                "ayudan": int(c.delta.gt(0).sum()),
                "perjudican": int(c.delta.lt(0).sum()),
                "largos": int(f.lado.eq("largo").sum()),
                "cortos": int(f.lado.eq("corto").sum()),
                "neto_pb_turno": 1e4 * f.neto_ejecutado.mean(),
                "delta_pb_cambio": 1e4 * c.delta.mean(),
            }
        )
    tabla = pd.DataFrame(resumen)
    tabla.to_csv(args.salidas / "resumen.csv", index=False)
    print(tabla.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
