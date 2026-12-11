"""Reproduce el aprendizaje de cada señal del selector y mide errores y oportunidades omitidas."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import memoria_probabilistica, valor_esperado_2h
from herramientas.buscar_reglas_2h import REGLAS, buscar
from herramientas.direccion_dos_horas import preparar
from herramientas.entrenar_entradas import leer_bloques
from probable.entradas_dos_horas import muestras
from probable.memoria_senales import abrir, instante, proponer, resolver


def reproducir(d, db):
    """En este histórico la etiqueta llega al vencer. Primero se liquidan las vencidas."""
    eventos = []
    registros = []
    if d.empty or d.activo.nunique() != 1 or not d.index.is_unique:
        raise ValueError("Se requiere un diario no vacío y un turno único por activo")
    senales = d.loc[d.lado != 0]
    guardadas = db.execute(
        "SELECT hora FROM propuestas_v1 WHERE activo=? AND hora BETWEEN ? AND ?",
        (d.activo.iloc[0], instante(d.index.min()), instante(d.index.max())),
    )
    fechas = {instante(t) for t in senales.index}
    if any(r["hora"] not in fechas for r in guardadas):
        raise ValueError("La serie revisada omitió una propuesta ya registrada")
    for t, f in senales.iterrows():
        eventos.extend([(t, 1, t, f), (f.salida, 0, t, f)])
    for cuando, tipo, t, f in sorted(eventos, key=lambda e: (e[0], e[1], e[2])):
        if tipo == 0:
            resolver(db, f.activo, t, cuando, float(f.bruto), float(f.neto))
        else:
            r = proponer(
                db, f.activo, t, f.salida, int(f.lado), REGLAS[int(f.regla)][0], int(f.regla)
            )
            registros.append(r)
    m = d.copy()
    m["accion_memoria"] = "sin_senal"
    m["p_ganar"] = np.nan
    m["experiencias"] = 0
    for r in registros:
        t = pd.Timestamp(r["hora"])
        m.loc[t, ["accion_memoria", "p_ganar", "experiencias"]] = [
            r["accion"],
            r["prob_ganar"],
            r["n"],
        ]
    m["neto_memoria"] = m.neto.where(m.accion_memoria.eq("simular"), 0.0)
    return m


def resumen(m):
    s = m.loc[m.lado != 0].copy()
    opera = s.accion_memoria.eq("simular")
    # Esperanza del control aleatorio que acepta la misma cantidad por año y sentido.
    cuota = opera.groupby([s.index.year, s.lado]).transform("mean")
    return {
        "turnos": len(m),
        "propuestas": len(s),
        "ejecutadas": int(opera.sum()),
        "perdidas_evitadas": int((~opera & s.neto.lt(0)).sum()),
        "ganancias_omitidas": int((~opera & s.neto.gt(0)).sum()),
        "original_pb_turno": m.neto.mean() * 1e4,
        "memoria_pb_turno": m.neto_memoria.mean() * 1e4,
        "control_pb_turno": (cuota * s.neto).sum() * 1e4 / len(m),
        "brier_memoria": ((s.p_ganar - s.neto.gt(0).astype(float)) ** 2).mean(),
        "brier_50": 0.25 if len(s) else np.nan,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parquet", type=Path, nargs="+")
    parser.add_argument("--salidas", type=Path, default=Path("salidas/memoria_senales"))
    args = parser.parse_args()
    args.salidas.mkdir(parents=True, exist_ok=True)
    tablas, totales, pronosticos, puntajes = [], [], [], []
    decisiones_valor, resumen_valor = [], []
    estados = {}
    with abrir(args.salidas / "experiencias.sqlite") as db:
        vistos = set()
        for simbolo, b in leer_bloques(args.parquet):
            if simbolo in vistos:
                raise ValueError(f"Histórico duplicado para {simbolo}")
            vistos.add(simbolo)
            panel = preparar(muestras(b).assign(activo=simbolo))
            d, _ = buscar(panel)
            pron, estados[simbolo] = memoria_probabilistica.reproducir(panel, db)
            valor = valor_esperado_2h.evaluar(panel, pron)
            decisiones_valor.append(valor)
            resumen_valor.append(valor_esperado_2h.resumir(valor))
            pronosticos.append(pron)
            puntajes.append(memoria_probabilistica.puntajes(pron).assign(activo=simbolo))
            m = reproducir(d, db)
            tablas.append(m)
            totales.append({"activo": simbolo, **resumen(m)})
    if not tablas:
        raise ValueError("Sin barras de diseño")
    pd.concat(decisiones_valor).to_csv(args.salidas / "decisiones_valor.csv")
    pd.DataFrame(resumen_valor).to_csv(args.salidas / "resumen_valor.csv", index=False)
    pd.concat(tablas).to_csv(args.salidas / "decisiones.csv")
    pd.concat(pronosticos).to_csv(args.salidas / "probabilidades.csv")
    metricas = pd.concat(puntajes)
    metricas.to_csv(args.salidas / "evaluacion_probabilidades.csv", index=False)
    (args.salidas / "estado_probabilidades.json").write_text(
        json.dumps(estados, indent=2), encoding="utf-8"
    )
    print(metricas[metricas.periodo == "total"].round(5).to_string(index=False))
    tabla = pd.DataFrame(totales)
    tabla.to_csv(args.salidas / "resumen.csv", index=False)
    print(tabla.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
