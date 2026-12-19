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


def matrices(barras: pd.DataFrame, parciales: bool = False) -> dict[str, np.ndarray | pd.Index]:
    """Velas de 15 min de un activo → matrices día × vela (open, close, vwap acumulado del día) de días completos.
    Con `parciales`, también los días a medias (en vivo: hoy), con NaN en las velas que aún no llegan."""
    t = pd.to_datetime(barras["timestamp"], utc=True).dt.tz_convert(intradia.ZONA)
    minutos = t.dt.hour * 60 + t.dt.minute - (9 * 60 + 30)
    d = barras.assign(fecha=t.dt.normalize().dt.tz_localize(None), vela=minutos // 15)
    d = d.loc[(minutos >= 0) & (minutos < 390) & (minutos % 15 == 0)]
    tabla = {c: d.pivot_table(index="fecha", columns="vela", values=c).reindex(columns=range(VELAS))
             for c in ("open", "close", "vwap", "volume")}
    completos = tabla["close"].notna().all(axis=1) & tabla["open"][0].notna()
    if parciales:
        completos = tabla["open"][0].notna() & tabla["close"][0].notna()
    o, c = tabla["open"].loc[completos].to_numpy(), tabla["close"].loc[completos].to_numpy()
    pv = (tabla["vwap"] * tabla["volume"]).loc[completos].fillna(0).to_numpy().cumsum(axis=1)
    v = tabla["volume"].loc[completos].fillna(0).to_numpy().cumsum(axis=1)
    vwap = np.where(v > 0, pv / np.where(v > 0, v, 1), c)
    return {"fechas": tabla["close"].index[completos], "o": o, "c": c, "vwap": vwap,
            "completo": tabla["close"].notna().all(axis=1).loc[completos].to_numpy()}


def bordes(m: dict, dias: int = DIAS, mult: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    """Bordes superior e inferior por día × vela con lo sabido antes de abrir (las `dias` sesiones previas)."""
    o0 = m["o"][:, :1]
    mov = np.where(m.get("completo", True), np.abs(m["c"] / o0 - 1).T, np.nan).T
    sigma = pd.DataFrame(mov).rolling(dias, min_periods=dias - 4).mean().shift(1).to_numpy()
    previo = np.r_[np.nan, m["c"][:-1, -1]][:, None]
    arriba = np.fmax(o0, previo) * (1 + mult * sigma)
    abajo = np.fmin(o0, previo) * (1 - mult * sigma)
    return arriba, abajo


def eventos(m: dict, d: int, arriba: np.ndarray, abajo: np.ndarray, vwap: bool = True) -> list[tuple[int, str, int]]:
    """Decisiones del día `d` al cierre de cada vela que se mira: (vela, "entra" | "sale", dirección). Solo usa velas
    ya cerradas; en un día a medias se detiene en la última vela disponible."""
    c, vw = m["c"], m["vwap"]
    pos, ev = 0, []
    for k in MIRAR:
        if not np.isfinite(c[d, k]):
            break
        if pos == 0:
            senal = 1 if c[d, k] > arriba[d, k] else -1 if c[d, k] < abajo[d, k] else 0
            if senal:
                pos = senal
                ev.append((k, "entra", senal))
        else:
            borde = arriba[d, k] if pos > 0 else abajo[d, k]
            stop = (max(borde, vw[d, k]) if pos > 0 else min(borde, vw[d, k])) if vwap else borde
            if (pos > 0 and c[d, k] < stop) or (pos < 0 and c[d, k] > stop):
                ev.append((k, "sale", pos))
                pos = 0
    return ev


def resultado(o: np.ndarray, c_fin: float, ev: list[tuple], costo: float, precio=None) -> tuple[float, int]:
    """Neto del día de una lista de eventos. `precio(k)` da el precio de ejecución de la decisión de la vela k
    (por omisión la apertura de la vela siguiente); None = no se pudo ejecutar."""
    precio = precio or (lambda k: o[k + 1])
    neto, n, pos, ent = 0.0, 0, 0, 0.0
    for k, tipo, signo in ev:
        p = precio(k)
        if p is None or not np.isfinite(p):
            continue
        if tipo == "entra" and pos == 0:
            pos, ent, n = signo, p, n + 1
        elif tipo == "sale" and pos != 0:
            neto += pos * (p / ent - 1) - costo
            pos = 0
    if pos:
        neto += pos * (c_fin / ent - 1) - costo
    return neto, n


def operar(m: dict, costo: float, mult: float = 1.0, vwap: bool = True) -> tuple[pd.Series, int]:
    """Retorno neto por día (posición unitaria, costo por ida y vuelta) y número de operaciones."""
    arriba, abajo = bordes(m, mult=mult)
    neto = np.full(len(m["c"]), np.nan)
    n_ops = 0
    for d in range(len(m["c"])):
        if np.isfinite(arriba[d, 1]):
            neto[d], n = resultado(m["o"][d], m["c"][d, -1], eventos(m, d, arriba, abajo, vwap), costo)
            n_ops += n
    return pd.Series(neto, index=m["fechas"]).dropna(), n_ops
