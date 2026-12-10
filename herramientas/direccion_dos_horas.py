"""Simula largo, corto o efectivo en las mismas ventanas de dos horas del PR 84."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.entrenar_entradas import FIN, cargar
from probable.entradas_dos_horas import COSTO_POR_LADO, entrenar, puntuar, seleccionar

PRESTAMO = 0.0002  # Fricción supuesta por operación corta, por unidad de nominal inicial.


def preparar(panel):
    p = panel.sort_index().copy()
    grupos = p.groupby(["activo", "tarde"])
    anterior = grupos.salida.shift()
    if (anterior > p.index).any():
        raise ValueError("Una ventana anterior sigue abierta al estimar el riesgo")
    p["riesgo"] = grupos.bruto.transform(lambda r: r.shift().rolling(20).std())
    p = p.loc[p.riesgo.gt(0) & np.isfinite(p.riesgo)].copy()
    p["objetivo"] = p.bruto / p.riesgo
    return p


def flujos(bruto, costo=COSTO_POR_LADO, prestamo=PRESTAMO):
    """Beneficio por unidad de nominal de entrada, pagando el costo sobre cada ejecución."""
    cambio = 1 + bruto
    largo = cambio * (1 - costo) - (1 + costo)
    corto = (1 - costo) - cambio * (1 + costo) - prestamo
    return largo, corto


def elegir(puntuadas, permitir_corto):
    p = puntuadas.copy()
    p["bruto_estimado"] = p.estimado * p.riesgo
    largo, corto = flujos(p.bruto_estimado)
    bajista = (corto > largo) & permitir_corto
    p["lado"] = np.where(bajista, "corto", "largo")
    p["estimado"] = largo.where(~bajista, corto) / p.riesgo
    mejor = seleccionar(p)
    mejor.loc[mejor.accion == "esperar", "lado"] = "esperar"
    return mejor


def liquidar(e):
    largo, corto = flujos(e.bruto)
    tomado = e.lado != "esperar"
    e = e.copy()
    e["neto_ejecutado"] = largo.where(e.lado == "largo", corto).where(tomado, 0)
    e["control_lado_azar"] = ((largo + corto) / 2).where(tomado, 0)
    e["signo_acertado"] = (
        ((e.bruto > 0) & e.lado.eq("largo") | (e.bruto < 0) & e.lado.eq("corto"))
        .astype("boolean")
        .where(tomado)
    )
    return e


def evaluar(p):
    decisiones = []
    for anio in range(2018, 2022):
        inicio = pd.Timestamp(f"{anio}-01-01", tz="UTC")
        modelos = entrenar(p.loc[p.salida < inicio], objetivo="objetivo")
        q = puntuar(p.loc[p.index.year == anio], modelos)
        if q.empty or not np.isfinite(q.bruto).all():
            raise ValueError(f"Sin cobertura completa de resultados para las candidatas en {anio}")
        ambos = liquidar(elegir(q, permitir_corto=True))
        largos = liquidar(elegir(q, permitir_corto=False))
        ambos["solo_largo"] = largos.neto_ejecutado
        ambos["accion_solo_largo"] = largos.lado
        ambos["activo_solo_largo"] = largos.activo
        decisiones.append(ambos)
    return pd.concat(decisiones)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parquet", type=Path, nargs="+")
    parser.add_argument("--salidas", type=Path, default=Path("salidas/direccion_2h"))
    args = parser.parse_args()
    p = preparar(cargar(args.parquet))
    d = evaluar(p)
    args.salidas.mkdir(parents=True, exist_ok=True)
    d.to_csv(args.salidas / "decisiones.csv")
    estado = {
        "protocolo": "direccion-2h-v1",
        "estado": "investigacion",
        "corte_exclusivo": FIN.isoformat(),
        "modelos": entrenar(p.loc[p.salida < FIN], objetivo="objetivo"),
    }
    (args.salidas / "modelo.json").write_text(json.dumps(estado, indent=2), encoding="utf-8")
    print(d.groupby("lado").neto_ejecutado.agg(["size", "mean"]))
    print("Puntos básicos por turno")
    print((d[["neto_ejecutado", "solo_largo", "control_lado_azar"]].mean() * 10000).round(3))


if __name__ == "__main__":
    main()
