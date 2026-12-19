"""Ruptura del rango de apertura (LAB-68), según Zarattini y Aziz (2023, «Can Day Trading Really Be Profitable?»,
ORB de 5 min en QQQ) y Zarattini, Barbon y Aziz (2024, «A Profitable Day Trading Strategy for the U.S. Equity
Market», ORB en «acciones en juego» con volumen relativo alto), adaptado a velas de 15 minutos.

- La primera vela (9:30–9:45) marca la dirección: si cierra por encima de su apertura, compra; por debajo, vende
  en corto (sin cuerpo, no opera). Entra en la apertura de la vela de 9:45.
- Stop en el extremo opuesto de la primera vela; si una vela abre más allá del stop, sale a esa apertura.
- Objetivo a 10 veces el riesgo (10R); si no se toca, sale al cierre de las 16:00. Nunca duerme con posición.
- Volumen relativo (RVOL): volumen de la primera vela frente al promedio de las primeras velas de las 14 sesiones
  anteriores. «En juego» = RVOL alto.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from probable import intradia

VELAS = 26
DIAS = 14
OBJETIVO_R = 10.0


def matrices(barras: pd.DataFrame) -> dict:
    t = pd.to_datetime(barras["timestamp"], utc=True).dt.tz_convert(intradia.ZONA)
    minutos = t.dt.hour * 60 + t.dt.minute - (9 * 60 + 30)
    d = barras.assign(fecha=t.dt.normalize().dt.tz_localize(None), vela=minutos // 15)
    d = d.loc[(minutos >= 0) & (minutos < 390) & (minutos % 15 == 0)]
    tabla = {c: d.pivot_table(index="fecha", columns="vela", values=c).reindex(columns=range(VELAS))
             for c in ("open", "high", "low", "close", "volume")}
    completos = tabla["close"].notna().all(axis=1) & tabla["open"].notna().all(axis=1)
    m = {c: v.loc[completos].to_numpy() for c, v in tabla.items()}
    m["fechas"] = tabla["close"].index[completos]
    return m


def rvol(m: dict, dias: int = DIAS) -> np.ndarray:
    """Volumen de la primera vela frente al promedio de las `dias` sesiones previas (sabido a las 9:45)."""
    v = pd.Series(m["volume"][:, 0])
    return (v / v.rolling(dias, min_periods=dias - 4).mean().shift(1)).to_numpy()


def operar(m: dict, costo: float, objetivo: float = OBJETIVO_R) -> pd.DataFrame:
    """Una fila por día: dir (0 si no opera), neto (unidad de posición) y r (resultado en múltiplos del riesgo)."""
    o, h, lo, c = m["open"], m["high"], m["low"], m["close"]
    filas = []
    for d in range(len(c)):
        signo = int(np.sign(c[d, 0] - o[d, 0]))
        if signo == 0:
            filas.append((0, 0.0, 0.0))
            continue
        ent = o[d, 1]
        stop = lo[d, 0] if signo > 0 else h[d, 0]
        riesgo = signo * (ent - stop)
        if riesgo <= 0:  # abrió ya más allá del stop: no entra
            filas.append((0, 0.0, 0.0))
            continue
        meta = ent + signo * objetivo * riesgo
        salida = c[d, -1]
        for k in range(1, VELAS):
            if signo * (o[d, k] - stop) <= 0:
                salida = o[d, k]
                break
            if (signo > 0 and lo[d, k] <= stop) or (signo < 0 and h[d, k] >= stop):
                salida = stop
                break
            if signo * (o[d, k] - meta) >= 0:
                salida = o[d, k]
                break
            if (signo > 0 and h[d, k] >= meta) or (signo < 0 and lo[d, k] <= meta):
                salida = meta
                break
        filas.append((signo, signo * (salida / ent - 1) - costo, signo * (salida - ent) / riesgo))
    return pd.DataFrame(filas, columns=["dir", "neto", "r"], index=m["fechas"])
