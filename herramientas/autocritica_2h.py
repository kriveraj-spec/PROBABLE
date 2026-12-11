"""Prueba el aprendizaje por episodios, las pausas y la salida temprana en simulación."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.buscar_reglas_2h import resultado
from herramientas.direccion_adaptativa import control, intervalo, reproducir, simular
from herramientas.direccion_dos_horas import flujos
from herramientas.entrenar_entradas import leer_bloques
from probable.direccion_adaptativa import Memoria, contextos
from probable.episodios_2h import auditar, dictamen, ejemplos, escenarios, recordar
from probable.g01 import DURACION, ET


def preparar(barras):
    x = escenarios(contextos(barras))
    b = barras.set_index(pd.to_datetime(barras.timestamp, utc=True))
    if x.empty or not (x.cierre_sesion - DURACION).isin(b.index).all():
        raise ValueError("Faltan sesiones completas")
    entrada = b.open.reindex(x.entrada).to_numpy()
    # En el minuto 45 se conoce el cierre de la vela iniciada en el minuto 30.
    x["avance45"] = b.close.reindex(x.entrada + 2 * DURACION).to_numpy() / entrada - 1
    x["bruto60"] = b.open.reindex(x.entrada + 4 * DURACION).to_numpy() / entrada - 1
    x["bruto"] = b.open.reindex(x.salida).to_numpy() / entrada - 1
    if not np.isfinite(x[["bruto", "bruto60", "avance45"]]).all().all():
        raise ValueError("Falta un precio exacto para evaluar el plan")
    local = x.index.tz_convert(ET)
    x["minuto"] = local.hour * 60 + local.minute
    return x


def sensibilidad(x):
    """Retira marzo de 2020 del entrenamiento supervisado y de la medición."""
    m = Memoria(x.activo.iloc[0])
    partes = []
    for t, dia in x.groupby("cierre_sesion"):
        if (t.year, t.month) == (2020, 3):
            continue
        p = m.cerrar(dia, dia.bruto, t)
        if 2018 <= t.year <= 2021 and p.sesiones_previas.iloc[0] >= 60:
            partes.append(dia[["salida", "bruto", "cierre_sesion"]].join(p))
    if not partes:
        raise ValueError("Sin histórico para la prueba de sensibilidad")
    f = pd.concat(partes)
    _, lado = simular(f, "ajustado")
    return {
        "activo": m.activo,
        "sesiones": f.cierre_sesion.nunique(),
        "operaciones": np.count_nonzero(lado),
        "neto_pb_sesion": resultado(lado, f.bruto).sum()
        * 1e4
        / f.cierre_sesion.nunique(),
    }


def ejecutar(d):
    d = d.copy()
    d["largo"], d["corto"] = flujos(d.bruto)
    d["largo60"], d["corto60"] = flujos(d.bruto60)
    largo, corto = flujos(d.estimado)
    d["margen"] = np.maximum(largo, corto)
    d["propuesta"], d["lado_base"] = simular(d, "estimado")
    d["neto_base"] = resultado(d.lado_base, d.bruto)
    d = auditar(d)
    d["temprana"] = d.restante45 * d.lado_base < 0
    bruto = d.bruto.where(~d.temprana, d.bruto60)
    d["neto_solo_salida"] = resultado(d.lado_base, bruto)
    d["neto_solo_filtro"] = resultado(d.lado_final, d.bruto)
    d["neto_final"] = resultado(d.lado_final, bruto)
    d["neto_doble"] = resultado(d.lado_final, bruto, costo=0.001, prestamo=0.0004)
    d["salida_final"] = d.salida.where(~d.temprana, d.entrada + 4 * DURACION).where(
        d.lado_final.ne(0)
    )
    d = d.loc[(d.index.year >= 2018) & (d.index.year < 2022)].copy()
    if set(d.index.year) != set(range(2018, 2022)) or d.estimado.isna().any():
        raise ValueError("Falta cobertura de evaluación en 2018–2021")
    return d


def cartera(diario):
    """Una unidad de capital. El orden de prioridad solo mira información de entrada."""
    candidatas = (
        diario.loc[diario.lado_final.ne(0)].rename_axis("decision").reset_index()
    )
    orden = candidatas.sort_values(
        ["decision", "margen", "activo"], ascending=[True, False, True]
    )
    elegidas = []
    libre = diario.index.min()
    for fila in orden.itertuples():
        if fila.decision >= libre:
            elegidas.append(fila.Index)
            libre = fila.salida
    return candidatas.loc[elegidas].set_index("decision")


def medir(d):
    azar = control(d, "lado_final", salida_temprana="temprana")
    filas = []
    for periodo, f in [("total", d), *d.groupby(d.index.year)]:
        medias = (
            f.groupby("cierre_sesion")[
                [
                    "neto_base",
                    "neto_solo_filtro",
                    "neto_solo_salida",
                    "neto_final",
                    "neto_doble",
                ]
            ].sum()
            * 1e4
        )
        fila = {
            "activo": f.activo.iloc[0],
            "periodo": periodo,
            "sesiones": len(medias),
            "ventanas": len(f),
            "base": int(f.lado_base.ne(0).sum()),
            "largos": int(f.lado_final.gt(0).sum()),
            "cortos": int(f.lado_final.lt(0).sum()),
            "salidas_60": int((f.lado_final.ne(0) & f.temprana).sum()),
            "ganadoras": int(f.neto_final.gt(0).sum()),
            **{k + "_pb_sesion": v for k, v in medias.mean().items()},
        }
        if periodo == "total":
            fila["ic_neto_inf"], fila["ic_neto_sup"] = intervalo(medias.neto_final)
            fila["ic_delta_inf"], fila["ic_delta_sup"] = intervalo(
                medias.neto_final - medias.neto_base
            )
            fila["azar_pb_sesion"] = azar.mean()
            fila["fraccion_azar_iguala_o_supera"] = (
                1 + np.count_nonzero(azar >= medias.neto_final.mean() - 1e-12)
            ) / (len(azar) + 1)
        filas.append(fila)
    return pd.DataFrame(filas)


def revision(d, lado, neto, bruto, fraccion_azar):
    doble = pd.Series(
        resultado(d[lado], bruto, costo=0.001, prestamo=0.0004), index=d.index
    )
    diarios = d[neto].groupby(d.cierre_sesion).sum()
    inferior, _ = intervalo(diarios)
    return dictamen(
        diarios, doble.groupby(d.cierre_sesion).sum(), inferior, fraccion_azar
    )


def revisar_lineal(barras):
    d, _ = reproducir(barras)
    azar = control(d, "lado_memoria")
    fraccion = (1 + (azar >= d.neto_memoria.mean() * 1e4 - 1e-12).sum()) / (
        1 + len(azar)
    )
    return revision(d, "lado_memoria", "neto_memoria", d.bruto, fraccion)


def errores(diario):
    d = diario.loc[diario.lado_base.ne(0)].copy()
    d["accion"] = np.where(d.lado_base.gt(0), "largo", "corto")
    d["aceptada"] = d.lado_final.ne(0)
    d["a_favor"] = d.lado_base * d.bruto > 0
    d["ganadora"] = d.neto_base.gt(0)
    d["salida_mejora"] = d.neto_solo_salida > d.neto_base
    d["salida_empeora"] = d.neto_solo_salida < d.neto_base
    d["perdida_evitada"] = ~d.aceptada & d.neto_base.lt(0)
    d["ganancia_omitida"] = ~d.aceptada & d.ganadora
    d["beneficio_final"] = d.neto_final.gt(0)
    return d.groupby(["activo", "escenario", "accion"], as_index=False).agg(
        simuladas=("lado_base", "size"),
        direccion_acertada=("a_favor", "sum"),
        ganancias_base=("ganadora", "sum"),
        aceptadas=("aceptada", "sum"),
        ganancias_finales=("beneficio_final", "sum"),
        perdidas_evitadas=("perdida_evitada", "sum"),
        ganancias_omitidas=("ganancia_omitida", "sum"),
        adelantos_favorables=("salida_mejora", "sum"),
        adelantos_desfavorables=("salida_empeora", "sum"),
        neto_final=("neto_final", "sum"),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parquet", nargs="+", type=Path)
    parser.add_argument("--salidas", type=Path, default=Path("salidas/autocritica_2h"))
    args = parser.parse_args()
    paneles, sensibilidad_lineal, revisiones = {}, [], {}
    for simbolo, barras in leer_bloques(args.parquet):
        if simbolo in paneles:
            raise ValueError(f"Activo repetido: {simbolo}")
        x = preparar(barras)
        paneles[simbolo] = x
        sensibilidad_lineal.append(sensibilidad(x))
        revisiones[simbolo] = {"lineal": revisar_lineal(barras)}
    if not paneles:
        raise ValueError("Sin barras para el estudio")
    panel = recordar(pd.concat(paneles.values()))
    diarios, resultados = [], []
    for simbolo, grupo in panel.groupby("activo"):
        d = ejecutar(grupo)
        diarios.append(d)
        metricas = medir(d)
        resultados.append(metricas)
        revisiones[simbolo]["episodios"] = revision(
            d,
            "lado_final",
            "neto_final",
            d.bruto.where(~d.temprana, d.bruto60),
            metricas.iloc[0].fraccion_azar_iguala_o_supera,
        )
    diario = pd.concat(diarios).sort_index()
    resumen = pd.concat(resultados)
    seleccion = cartera(diario)
    referencias = []
    for hora, fila in seleccion.iterrows():
        casos = ejemplos(panel, hora, fila.activo)
        reconstruido = casos.movimiento_normalizado.mean() * fila.riesgo
        if not np.isclose(reconstruido, fila.estimado, rtol=0, atol=1e-12):
            raise ValueError("Las experiencias recuperadas no reproducen la decisión")
        referencias.append(casos)
    por_dia = (
        seleccion.groupby("cierre_sesion")
        .neto_final.sum()
        .reindex(pd.Index(diario.cierre_sesion.unique()).sort_values(), fill_value=0.0)
    )
    por_dia.name = "neto_cartera"
    args.salidas.mkdir(parents=True, exist_ok=True)
    diario.to_csv(args.salidas / "episodios.csv")
    errores(diario).to_csv(args.salidas / "errores.csv", index=False)
    (args.salidas / "dictamen.json").write_text(
        json.dumps(revisiones, ensure_ascii=False, allow_nan=False, indent=2),
        encoding="utf-8",
    )
    print(revisiones)
    resumen.to_csv(args.salidas / "evaluacion.csv", index=False)
    seleccion.to_csv(args.salidas / "cartera.csv")
    historial = (
        pd.concat(referencias)
        if referencias
        else pd.DataFrame(
            columns=[
                "fecha_ejemplo",
                "activo_ejemplo",
                "escenario",
                "bruto",
                "riesgo",
                "distancia",
                "movimiento_normalizado",
                "decision",
                "activo",
            ]
        )
    )
    historial.to_csv(args.salidas / "ejemplos.csv", index=False)
    por_dia.to_csv(args.salidas / "saldo_diario.csv")
    pd.DataFrame(sensibilidad_lineal).to_csv(
        args.salidas / "sin_marzo.csv", index=False
    )
    print(resumen.loc[resumen.periodo.eq("total")].round(5).to_string(index=False))
    print(pd.DataFrame(sensibilidad_lineal).to_string(index=False))
    print(
        f"Cartera: {len(seleccion)} operaciones, {por_dia.mean() * 1e4:.5f} pb por sesión"
    )


if __name__ == "__main__":
    main()
