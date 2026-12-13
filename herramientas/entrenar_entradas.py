"""Entrenamiento histórico y reproducción de decisiones, sin conexión al bróker."""

import argparse
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from probable.entradas_dos_horas import entrenar, muestras, puntuar, seleccionar

INICIO = pd.Timestamp("2016-01-01", tz="UTC")
FIN = pd.Timestamp("2022-01-01", tz="UTC")


def leer_bloques(archivos, columnas_extra=()):
    rutas = []
    for archivo in archivos:
        if archivo.is_dir():
            encontrados = sorted(archivo.glob("*_15m_sip_20160101_20250101.parquet"))
            if not encontrados:
                raise ValueError(f"Sin archivos SIP de 15 minutos en {archivo}")
            rutas.extend(encontrados)
        else:
            rutas.append(archivo)

    def grupos(fuente):
        b = pd.read_parquet(
            fuente,
            columns=[
                "symbol",
                "timestamp",
                "open",
                "high",
                "low",
                "close",
                "volume",
                *columnas_extra,
            ],
            filters=[
                ("timestamp", ">=", INICIO.to_pydatetime()),
                ("timestamp", "<", FIN.to_pydatetime()),
            ],
        )
        yield from b.groupby("symbol")

    for ruta in rutas:
        if ruta.suffix.lower() == ".zip":
            with ZipFile(ruta) as archivo:
                nombres = [
                    n
                    for n in archivo.namelist()
                    if n.lower().endswith(".parquet") and not Path(n).name.startswith("._")
                ]
                if not nombres:
                    raise ValueError(f"ZIP sin archivos parquet: {ruta}")
                for nombre in sorted(nombres):
                    with archivo.open(nombre) as fuente:
                        yield from grupos(fuente)
        else:
            yield from grupos(ruta)


def cargar(archivos):
    tablas = [muestras(bloque).assign(activo=ticker) for ticker, bloque in leer_bloques(archivos)]
    if not tablas:
        raise ValueError("Sin observaciones de diseño")
    panel = pd.concat(tablas).sort_index()
    if panel.reset_index().duplicated(["decision", "activo"]).any():
        raise ValueError("Activo repetido en dos archivos")
    return panel


def evaluar(panel):
    decisiones = []
    for anio in range(2018, 2022):
        inicio = pd.Timestamp(f"{anio}-01-01", tz="UTC")
        modelos = entrenar(panel.loc[panel.salida < inicio])
        candidatas = puntuar(panel.loc[panel.index.year == anio], modelos)
        if candidatas.empty:
            raise ValueError(f"Sin oportunidades evaluables en {anio}")
        # Fallar explícitamente antes de calcular comparadores con distinta disponibilidad.
        if candidatas.neto.isna().any():
            raise ValueError(f"Falta el precio exacto de ejecución de un candidato en {anio}")
        filas = seleccionar(candidatas)
        filas["cesta"] = candidatas.groupby(level=0).neto.mean()
        filas["candidatos"] = candidatas.groupby(level=0).size()
        filas["cesta_mismas_entradas"] = filas.cesta.where(filas.accion == "abrir_simulado", 0)
        filas["cartera"] = filas.neto.where(filas.accion == "abrir_simulado", 0)
        # Efectivo o cesta aleatoria con la misma frecuencia por turno y año.
        cuota = filas.accion.eq("abrir_simulado").groupby(filas.tarde).transform("mean")
        filas["control"] = cuota * filas.cesta
        decisiones.append(filas)
    return pd.concat(decisiones)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parquet", type=Path, nargs="+")
    parser.add_argument("--salidas", type=Path, default=Path("salidas/entradas_2h"))
    args = parser.parse_args()
    panel = cargar(args.parquet)
    d = evaluar(panel)
    args.salidas.mkdir(parents=True, exist_ok=True)
    d.to_csv(args.salidas / "decisiones.csv")
    estado = {
        "estado": "solo_investigacion",
        "protocolo": "entradas-2h-v1",
        "corte_exclusivo": FIN.isoformat(),
        "modelos": entrenar(panel.loc[panel.salida < FIN]),
    }
    (args.salidas / "modelo.json").write_text(json.dumps(estado, indent=2), encoding="utf-8")
    for anio, f in d.groupby(d.index.year):
        tomadas = f.loc[f.accion == "abrir_simulado"]
        print(
            anio,
            len(f),
            len(tomadas),
            "neto/control/cesta pb por turno",
            np.round(f[["cartera", "control", "cesta"]].mean().to_numpy() * 1e4, 3),
        )
    print(
        "Fracción positiva en operaciones:",
        d.loc[d.accion == "abrir_simulado", "neto"].gt(0).mean(),
    )
    print(
        "Cobertura por activo y turno:",
        panel.groupby(["activo", "tarde"]).size().to_dict(),
    )


if __name__ == "__main__":
    main()
