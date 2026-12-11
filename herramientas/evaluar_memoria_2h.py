"""Compara el rango fijo y el ajustado por errores vencidos en la misma muestra SIP."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab24 import winkler
from herramientas.lab25 import realizada
from probable import intradia


def mezclar(prueba, lo, hi):
    """Cada sesión tiene un solo voto. Los pesos se fijan antes de la primera vela."""
    perdidas = pd.DataFrame(index=prueba.index)
    for nombre, escala in [("base", prueba.s), ("memoria", prueba.s * prueba.ajuste)]:
        perdidas[nombre] = winkler(lo * escala, hi * escala, prueba.r)
    pesos = {}
    peso = 0.5
    for fecha, base, memoria in perdidas.groupby(prueba.fecha).mean().itertuples():
        pesos[fecha] = peso
        if base != memoria:
            razon = np.exp((base - memoria) / (base + memoria))
            posterior = peso * razon / (1 - peso + peso * razon)
            peso = 0.99 * posterior + 0.005
    return prueba.fecha.map(pesos)


def intervalo(diferencias):
    """Remuestreo pareado por bloques circulares de veinte sesiones."""
    valores = diferencias.to_numpy()
    n = len(valores)
    if n < 20:
        return np.nan, np.nan
    rng = np.random.default_rng(106)
    inicios = rng.integers(n, size=(4000, (n + 19) // 20, 1))
    indices = (inicios + np.arange(20)).reshape(4000, -1)[:, :n] % n
    return np.quantile(valores[indices].mean(axis=1), [0.025, 0.975])


def evaluar(barras: pd.DataFrame) -> pd.DataFrame:
    s = intradia.sesion(barras).sort_values("inicio")
    if s.inicio.duplicated().any() or not np.isfinite(s.close).all() or (s.close <= 0).any():
        raise ValueError("Hay barras duplicadas o precios inválidos")
    s = s.loc[(s.fecha >= "2016-01-01") & (s.fecha < "2022-01-01")]
    entrenamiento = s.loc[s.fecha < "2018-01-01"]
    if entrenamiento.empty:
        raise ValueError("Faltan sesiones de calibración")
    perfil = intradia.perfil(entrenamiento)
    sigma = realizada(s)[1] / 100
    t = intradia.tabla(s, sigma, perfil)
    z = t.loc[t.fecha < "2018-01-01", "z"].to_numpy()
    prueba = t.loc[t.fecha >= "2018-01-01"].copy()
    if not len(z) or prueba.empty or not np.isfinite(t.z).all():
        raise ValueError("Se necesita calibración y evaluación con escalas válidas")

    memoria = intradia.MemoriaEscala(z)
    ajustes = []
    for fila in prueba.itertuples():
        ajustes.append(memoria.ajuste(fila.inicio))
        memoria.registrar(fila.inicio, fila.r, fila.s)
    prueba["ajuste"] = ajustes
    lo, hi = np.quantile(z, [0.05, 0.95])
    prueba["peso"] = mezclar(prueba, lo, hi)
    prueba["mezcla"] = 1 + prueba.peso * (prueba.ajuste - 1)
    referencia = np.sort(z)
    filas = []
    for periodo, grupo in [("total", prueba), *prueba.groupby(prueba.fecha.dt.year)]:
        escalas = {
            "base": grupo.s,
            "memoria": grupo.s * grupo.ajuste,
            "mezcla": grupo.s * grupo.mezcla,
        }
        diarias = {}
        for modelo, escala in escalas.items():
            inferior, superior = lo * escala, hi * escala
            prob = referencia.searchsorted(intradia.CAIDA / escala) / len(z)
            perdida = winkler(inferior, superior, grupo.r) * 1e4
            diarias[modelo] = perdida.groupby(grupo.fecha).mean()
            filas.append(
                {
                    "periodo": periodo,
                    "modelo": modelo,
                    "calibracion": len(z),
                    "ventanas": len(grupo),
                    "sesiones": grupo.fecha.nunique(),
                    "cobertura": grupo.r.between(inferior, superior).mean(),
                    "ancho_pb": (superior - inferior).mean() * 1e4,
                    "winkler_sesion_pb": diarias[modelo].mean(),
                    "brier_caida": ((prob - (grupo.r < intradia.CAIDA).astype(float)) ** 2).mean(),
                }
            )
        for modelo in ("base", "memoria"):
            diferencia = diarias["mezcla"] - diarias[modelo]
            bajo, alto = intervalo(diferencia)
            filas.append(
                {
                    "periodo": periodo,
                    "modelo": f"mezcla-{modelo}",
                    "winkler_sesion_pb": diferencia.mean(),
                    "ic025": bajo,
                    "ic975": alto,
                }
            )
    return pd.DataFrame(filas)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archivos", type=Path, nargs="+")
    args = parser.parse_args()
    for archivo in args.archivos:
        barras = pd.read_parquet(
            archivo,
            columns=["symbol", "timestamp", "close"],
            filters=[
                ("timestamp", ">=", pd.Timestamp("2016-01-01", tz="UTC")),
                ("timestamp", "<", pd.Timestamp("2022-01-01", tz="UTC")),
            ],
        )
        if barras.empty:
            raise ValueError(f"Sin datos de diseño en {archivo}")
        for activo, grupo in barras.groupby("symbol"):
            print(evaluar(grupo).assign(activo=activo).round(6).to_string(index=False))


if __name__ == "__main__":
    main()
