"""Evalúa si la geometría de dos velas cerradas anticipa pérdidas antes de abrir."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from herramientas.buscar_reglas_2h import buscar
from herramientas.direccion_dos_horas import flujos, preparar
from herramientas.entrenar_entradas import FIN, leer_bloques
from probable.entradas_dos_horas import muestras
from probable.g01 import DURACION, ET, sesion_regular

PLAZOS = (15, 30, 60, 120)
BASE = ["lado", "minutos", "amplitud"]
FORMA = ["impulso", "curvatura", "desviacion"]


def rasgos(b):
    """Recibe barras de sesión regular. Solo usa las dos barras que acaban de cerrar."""
    b = b.set_index("timestamp").sort_index()
    if not b.index.is_unique:
        raise ValueError("Barras duplicadas")
    precios = b[["open", "high", "low", "close"]]
    validas = (
        np.isfinite(precios).all(axis=1)
        & precios.gt(0).all(axis=1)
        & b.high.ge(precios.max(axis=1))
        & b.low.le(precios.min(axis=1))
        & np.isfinite(b.volume)
        & b.volume.ge(0)
    )
    b = b.loc[validas]
    previo = b.reindex(b.index - DURACION).set_axis(b.index)
    rango = np.maximum(previo.high, b.high) - np.minimum(previo.low, b.low)
    volumen = previo.volume + b.volume
    valido = previo.sesion.eq(b.sesion) & rango.gt(0) & volumen.gt(0)
    tipico = (b.high + b.low + b.close) / 3
    tipico_previo = (previo.high + previo.low + previo.close) / 3
    centro = (tipico * b.volume + tipico_previo * previo.volume) / volumen.where(volumen > 0)
    den = rango.where(rango > 0)
    x = pd.DataFrame(index=b.index)
    hora = b.disponible_desde.dt.tz_convert(ET)
    x["minutos"] = 60 * hora.dt.hour + hora.dt.minute - 570
    x["amplitud"] = rango / previo.open
    x["impulso"] = (b.close - previo.open) / den
    x["curvatura"] = ((b.close - previo.close) - (previo.close - previo.open)) / den
    x["desviacion"] = (b.close - centro) / den
    x["cierre_sesion"] = b.cierre_sesion
    x.index = pd.DatetimeIndex(b.disponible_desde, name="decision")
    return x.loc[valido.to_numpy()].dropna()


def escenarios(x, aperturas, plazo):
    entrada = x.index + DURACION
    salida = entrada + pd.Timedelta(minutes=plazo)
    dentro = salida < x.cierre_sesion
    f = x.loc[dentro].copy()
    compra = aperturas.reindex(entrada[dentro]).to_numpy()
    venta = aperturas.reindex(salida[dentro]).to_numpy()
    if not np.isfinite(compra).all() or not np.isfinite(venta).all():
        raise ValueError(f"Falta una apertura exacta dentro del horario para {plazo} minutos")
    f["salida"] = salida[dentro]
    largo, corto = flujos(venta / compra - 1)
    larga = f.assign(lado=1, neto=largo)
    corta = f.assign(lado=-1, neto=corto)
    corta[FORMA] *= -1
    return pd.concat([larga, corta]).sort_index()


def ajustar(filas, variables):
    modelo = make_pipeline(StandardScaler(), LogisticRegression(C=1, max_iter=500))
    return modelo.fit(filas[variables], filas.neto.le(0))


def estado_final(filas, simbolo, plazo):
    variables = BASE + FORMA
    ajuste = ajustar(filas.loc[filas.salida < FIN], variables)
    escala, regresion = ajuste.steps[0][1], ajuste.steps[1][1]
    return {
        "activo": simbolo,
        "plazo_min": plazo,
        "desde": FIN.isoformat(),
        "variables": variables,
        "centro": escala.mean_.tolist(),
        "escala": escala.scale_.tolist(),
        "coef": regresion.coef_[0].tolist(),
        "intercepto": float(regresion.intercept_[0]),
    }


def diagnosticar(estado, barras_regulares, decision, lado):
    """Puntúa una propuesta en sombra con un estado exportado y datos disponibles al consultarlo."""
    decision = pd.Timestamp(decision)
    if decision.tz is None or decision < pd.Timestamp(estado["desde"]) or lado not in (-1, 1):
        raise ValueError("Hora o sentido incompatible con el modelo")
    conocidas = barras_regulares.loc[barras_regulares.disponible_desde.le(decision)]
    if not conocidas.empty and not conocidas.symbol.eq(estado["activo"]).all():
        raise ValueError("Activo incompatible con el entrenamiento")
    x = rasgos(conocidas)
    if decision not in x.index:
        return {"accion": "observar", "motivo": "faltan dos velas consecutivas utilizables"}
    if (
        decision + DURACION + pd.Timedelta(minutes=estado["plazo_min"])
        >= x.at[decision, "cierre_sesion"]
    ):
        return {"accion": "observar", "motivo": "el horizonte excede la sesión"}
    fila = x.loc[decision, ["minutos", "amplitud", *FORMA]].astype(float).copy()
    fila[FORMA] *= lado
    fila["lado"] = lado
    valores = fila[estado["variables"]].to_numpy()
    aportes = (valores - estado["centro"]) / estado["escala"] * estado["coef"]
    prob = float(expit(estado["intercepto"] + aportes.sum()))
    return {
        "accion": "observar" if prob >= 0.5 else "aceptar_simulada",
        "p_perdida": prob,
        "aportes_log_odds": dict(zip(estado["variables"], aportes.tolist(), strict=True)),
    }


def evaluar_plazo(f):
    puntuadas, metricas = [], []
    for anio in range(2018, 2022):
        corte = pd.Timestamp(f"{anio}-01-01", tz="UTC")
        previas = f.loc[f.salida < corte]
        prueba = f.loc[f.index.year == anio]
        y = previas.neto.le(0)
        if y.nunique() != 2 or prueba.empty:
            raise ValueError(f"Historia o evaluación insuficiente para {anio}")
        q = prueba[["lado", "neto"]].copy()
        for nombre, variables in (("simple", BASE), ("forma", BASE + FORMA)):
            modelo = ajustar(previas, variables)
            q[nombre] = modelo.predict_proba(prueba[variables])[:, 1]
        puntuadas.append(q)
        metricas.append(
            {
                "anio": anio,
                "entrenamiento": len(previas),
                "evaluacion": len(q),
                "brier_simple": ((q.simple - q.neto.le(0).astype(float)) ** 2).mean(),
                "brier_forma": ((q.forma - q.neto.le(0).astype(float)) ** 2).mean(),
            }
        )
    return pd.concat(puntuadas), pd.DataFrame(metricas)


def aplicar(diario, puntajes):
    s = (
        diario.loc[diario.lado != 0]
        .reset_index()
        .merge(
            puntajes.reset_index(),
            on=["decision", "lado"],
            how="left",
            validate="one_to_one",
            suffixes=("", "_verificacion"),
        )
    )
    presentes = s.forma.notna()
    if not np.allclose(
        s.loc[presentes, "neto"], s.loc[presentes, "neto_verificacion"], atol=1e-12, rtol=0
    ):
        raise ValueError("Los dos simuladores discrepan en la ejecución de las señales")
    for nombre in ("simple", "forma"):
        s["acepta_" + nombre] = s[nombre].lt(0.5)
    return s.set_index("decision").sort_index()


def controles(s, turnos, replicas=100000, semilla=84):
    rng = np.random.default_rng(semilla)
    total = np.zeros(replicas)
    for _, grupo in s.groupby([s.index.year, "lado"]):
        n = int(grupo.acepta_forma.sum())
        if n == 0:
            continue
        if n == len(grupo):
            total += grupo.neto.sum()
            continue
        for i in range(0, replicas, 1024):
            lote = min(1024, replicas - i)
            # Las primeras n posiciones de cada permutación son una muestra sin reemplazo.
            muestras = rng.permuted(np.tile(grupo.neto.to_numpy(), (lote, 1)), axis=1)[:, :n]
            total[i : i + lote] += muestras.sum(axis=1)
    return total * 10000 / turnos


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parquet", type=Path, nargs="+")
    parser.add_argument("--salidas", type=Path, default=Path("salidas/detector_velas"))
    args = parser.parse_args()
    metricas, diarios, resumen = [], [], []
    estados = {}
    vistos = set()
    for simbolo, b in leer_bloques(args.parquet):
        if simbolo in vistos:
            raise ValueError(f"Duplicado: {simbolo}")
        vistos.add(simbolo)
        d, _ = buscar(preparar(muestras(b).assign(activo=simbolo)))
        reg = sesion_regular(b)
        x = rasgos(reg)
        for plazo in PLAZOS:
            f = escenarios(x, reg.set_index("timestamp").open, plazo)
            q, m = evaluar_plazo(f)
            metricas.append(m.assign(activo=simbolo, plazo=plazo))
            if plazo == 120:
                s = aplicar(d, q)
                estados[simbolo] = estado_final(f, simbolo, plazo)
        aleatorio = controles(s, len(d))
        acepta = s.acepta_forma
        pb = s.neto.where(acepta, 0).sum() * 10000 / len(d)
        resumen.append(
            {
                "activo": simbolo,
                "turnos": len(d),
                "propuestas": len(s),
                "sin_rasgos": int(s.forma.isna().sum()),
                "aceptadas": int(acepta.sum()),
                "perdidas_bloqueadas": int((~acepta & s.neto.lt(0)).sum()),
                "ganancias_omitidas": int((~acepta & s.neto.gt(0)).sum()),
                "original_pb": d.neto.mean() * 10000,
                "simple_pb": s.neto.where(s.acepta_simple, 0).sum() * 10000 / len(d),
                "forma_pb": pb,
                "azar_pb": aleatorio.mean(),
                "azar_igual_o_mejor": (aleatorio >= pb - 1e-12).mean(),
            }
        )
        diarios.append(s)
    if not vistos:
        raise ValueError("Sin barras de diseño")
    args.salidas.mkdir(parents=True, exist_ok=True)
    (args.salidas / "modelos_2h.json").write_text(json.dumps(estados, indent=2), encoding="utf-8")
    pd.concat(metricas).to_csv(args.salidas / "evaluacion.csv", index=False)
    pd.concat(diarios).to_csv(args.salidas / "senales.csv")
    tabla = pd.DataFrame(resumen)
    tabla.to_csv(args.salidas / "resumen.csv", index=False)
    print(tabla.to_string(index=False))


if __name__ == "__main__":
    main()
