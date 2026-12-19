"""Impulso intradía con «zona de ruido» (LAB-67), según Zarattini, Aziz y Barbon (2024, «Beat the Market: An
Effective Intraday Momentum Strategy for S&P500 ETF (SPY)»), adaptado a barras de 15 minutos.

Cada día, la zona de ruido de cada hora es la apertura ± el movimiento absoluto medio desde la apertura hasta esa
misma hora en las 14 sesiones anteriores (el borde superior parte del mayor entre apertura y cierre previo; el
inferior, del menor). Cada media hora (10:00 … 15:30) se mira el cierre de la vela:
- sin posición: si cierra por encima del borde superior, compra; por debajo del inferior, vende en corto;
- con posición: stop móvil = el más exigente entre el borde y el VWAP del día; si el cierre lo cruza, sale.
Toda orden se ejecuta en la apertura de la vela siguiente (nada con la vela abierta). A las 16:00 se cierra todo:
nunca duerme con posición.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from probable import intradia

VELAS = 26  # 9:30–16:00 en velas de 15 minutos
MIRAR = tuple(range(1, VELAS - 2, 2))  # velas que cierran a :00 y :30, de 10:00 a 15:30
DIAS = 14


def matrices(barras: pd.DataFrame) -> dict[str, np.ndarray | pd.Index]:
    """Velas de 15 min de un activo → matrices día × vela (open, close, vwap acumulado del día) de días completos."""
    t = pd.to_datetime(barras["timestamp"], utc=True).dt.tz_convert(intradia.ZONA)
    minutos = t.dt.hour * 60 + t.dt.minute - (9 * 60 + 30)
    d = barras.assign(fecha=t.dt.normalize().dt.tz_localize(None), vela=minutos // 15)
    d = d.loc[(minutos >= 0) & (minutos < 390) & (minutos % 15 == 0)]
    tabla = {c: d.pivot_table(index="fecha", columns="vela", values=c).reindex(columns=range(VELAS))
             for c in ("open", "close", "vwap", "volume")}
    completos = tabla["close"].notna().all(axis=1) & tabla["open"][0].notna()
    o, c = tabla["open"].loc[completos].to_numpy(), tabla["close"].loc[completos].to_numpy()
    pv = (tabla["vwap"] * tabla["volume"]).loc[completos].fillna(0).to_numpy().cumsum(axis=1)
    v = tabla["volume"].loc[completos].fillna(0).to_numpy().cumsum(axis=1)
    vwap = np.where(v > 0, pv / np.where(v > 0, v, 1), c)
    return {"fechas": tabla["close"].index[completos], "o": o, "c": c, "vwap": vwap}


def bordes(m: dict, dias: int = DIAS, mult: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    """Bordes superior e inferior por día × vela con lo sabido antes de abrir (las `dias` sesiones previas)."""
    o0 = m["o"][:, :1]
    mov = np.abs(m["c"] / o0 - 1)
    sigma = pd.DataFrame(mov).rolling(dias, min_periods=dias - 4).mean().shift(1).to_numpy()
    previo = np.r_[np.nan, m["c"][:-1, -1]][:, None]
    arriba = np.fmax(o0, previo) * (1 + mult * sigma)
    abajo = np.fmin(o0, previo) * (1 - mult * sigma)
    return arriba, abajo


def operar(m: dict, costo: float, mult: float = 1.0, vwap: bool = True) -> tuple[pd.Series, int]:
    """Retorno neto por día (posición unitaria, costo por ida y vuelta) y número de operaciones."""
    o, c, vw = m["o"], m["c"], m["vwap"]
    arriba, abajo = bordes(m, mult=mult)
    neto = np.zeros(len(c))
    n_ops = 0
    for d in range(len(c)):
        if not np.isfinite(arriba[d, 1]):
            neto[d] = np.nan
            continue
        pos, ent = 0, 0.0
        for k in MIRAR:
            if pos == 0:
                senal = 1 if c[d, k] > arriba[d, k] else -1 if c[d, k] < abajo[d, k] else 0
                if senal:
                    pos, ent = senal, o[d, k + 1]
                    n_ops += 1
            else:
                borde = arriba[d, k] if pos > 0 else abajo[d, k]
                stop = (max(borde, vw[d, k]) if pos > 0 else min(borde, vw[d, k])) if vwap else borde
                if (pos > 0 and c[d, k] < stop) or (pos < 0 and c[d, k] > stop):
                    neto[d] += pos * (o[d, k + 1] / ent - 1) - costo
                    pos = 0
        if pos:
            neto[d] += pos * (c[d, -1] / ent - 1) - costo
    return pd.Series(neto, index=m["fechas"]).dropna(), n_ops
