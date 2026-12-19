"""Gráficos a 1 minuto (LAB-72): rasgos de análisis técnico al cierre de cada vela de 1 minuto, reglas clásicas y
resultado a 1, 5 y 15 minutos entrando en la apertura de la vela siguiente.

Todo se calcula con velas ya cerradas (≤ k). La entrada es la apertura de k+1 y la salida el cierre de k+h."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from probable import intradia

MINUTOS = 390
HORIZONTES = (1, 5, 15)
MIRADA = 30  # velas mínimas del día antes de decidir
DIAS_VOLUMEN = 20


@dataclass
class Panel:
    simbolo: str
    fechas: np.ndarray
    o: np.ndarray
    h: np.ndarray
    lo: np.ndarray
    c: np.ndarray
    v: np.ndarray


def panel(barras: pd.DataFrame, simbolo: str) -> Panel:
    """Matrices días × 390 de la sesión regular (9:30–15:59 NY). Minutos sin operaciones: precio anterior, volumen 0."""
    b = barras.loc[barras.symbol == simbolo].copy()
    t = pd.to_datetime(b.timestamp, utc=True).dt.tz_convert(intradia.ZONA)
    b["fecha"] = t.dt.date
    b["k"] = (t.dt.hour * 60 + t.dt.minute) - (9 * 60 + 30)
    b = b.loc[(b.k >= 0) & (b.k < MINUTOS)]
    fechas = np.array(sorted(b.fecha.unique()))
    fi = {d: i for i, d in enumerate(fechas)}
    filas = b.fecha.map(fi).to_numpy()
    out = {}
    for col in ("open", "high", "low", "close", "volume"):
        m = np.full((len(fechas), MINUTOS), np.nan)
        m[filas, b.k.to_numpy()] = b[col].to_numpy(float)
        out[col] = m
    c = pd.DataFrame(out["close"]).ffill(axis=1).to_numpy()
    c = np.where(np.isnan(c), out["open"], c)
    falta = np.isnan(out["close"])
    o = np.where(falta, c, out["open"])
    h = np.where(falta, c, out["high"])
    lo = np.where(falta, c, out["low"])
    v = np.where(falta, 0.0, out["volume"])
    # Días con la primera vela vacía o muy incompletos (cierres anticipados) se dejan fuera
    ok = (~np.isnan(c).any(axis=1)) & (falta[:, :MINUTOS].mean(axis=1) < 0.5)
    return Panel(simbolo, fechas[ok], o[ok], h[ok], lo[ok], c[ok], v[ok])


def _rodante(x: np.ndarray, n: int, f: str) -> np.ndarray:
    """Media, máximo o mínimo de las n velas ANTERIORES a k (sin incluir k), por día."""
    s = pd.DataFrame(x.T)
    r = getattr(s.rolling(n, min_periods=n), f)().shift(1)
    return r.to_numpy().T


def _ema(x: np.ndarray, n: int) -> np.ndarray:
    a, e = 2 / (n + 1), np.empty_like(x)
    e[:, 0] = x[:, 0]
    for k in range(1, x.shape[1]):
        e[:, k] = a * x[:, k] + (1 - a) * e[:, k - 1]
    return e


def rasgos(p: Panel) -> dict[str, np.ndarray]:
    c, o, h, lo, v = p.c, p.o, p.h, p.lo, p.v
    r1 = np.full_like(c, np.nan)
    r1[:, 1:] = c[:, 1:] / c[:, :-1] - 1
    sig = np.sqrt(_rodante(r1**2, MIRADA, "mean"))  # volatilidad por minuto de la última media hora
    sig = np.where(sig > 0, sig, np.nan)

    def r(n):
        x = np.full_like(c, np.nan)
        x[:, n:] = c[:, n:] / c[:, :-n] - 1
        return x

    tp = (h + lo + c) / 3
    vwap = np.cumsum(tp * v, 1) / np.where(np.cumsum(v, 1) > 0, np.cumsum(v, 1), np.nan)
    dif = np.diff(c, axis=1, prepend=c[:, :1])
    gan, per = _rodante(np.maximum(dif, 0), 14, "mean"), _rodante(np.maximum(-dif, 0), 14, "mean")
    # RSI con la vela k incluida: se desplaza la ventana una posición
    gan = np.roll(gan, -1, 1)
    per = np.roll(per, -1, 1)
    gan[:, -1] = per[:, -1] = np.nan
    rsi = 100 - 100 / (1 + gan / np.where(per > 0, per, np.nan))
    m20 = np.roll(_rodante(c, 20, "mean"), -1, 1)
    s20 = np.roll(_rodante(c, 20, "std"), -1, 1)
    m20[:, -1] = s20[:, -1] = np.nan
    e9, e21 = _ema(c, 9), _ema(c, 21)
    # Volumen relativo: frente al promedio de los 20 días anteriores en el mismo minuto
    vm = pd.DataFrame(v).rolling(DIAS_VOLUMEN, min_periods=10).mean().shift(1).to_numpy()
    vrel = np.log((v + 1) / (np.where(vm > 0, vm, np.nan) + 1))
    rango = np.where(h - lo > 0, h - lo, np.nan)
    cuerpo = (c - o) / rango
    mecha_inf = (np.minimum(o, c) - lo) / rango
    mecha_sup = (h - np.maximum(o, c)) / rango
    max30, min30 = _rodante(h, MIRADA, "max"), _rodante(lo, MIRADA, "min")
    maxd = np.maximum.accumulate(h, 1)
    mind = np.minimum.accumulate(lo, 1)
    minuto = np.broadcast_to(np.arange(MINUTOS) / MINUTOS, c.shape)
    return {
        "z1": r1 / sig, "z5": r(5) / (sig * np.sqrt(5)), "z15": r(15) / (sig * np.sqrt(15)),
        "z30": r(30) / (sig * np.sqrt(30)),
        "vwap": (c / vwap - 1) / sig,
        "ruptura": (c > max30).astype(float) - (c < min30).astype(float),
        "rsi": rsi - 50, "boll": (c - m20) / np.where(s20 > 0, s20, np.nan),
        "ema": (e9 - e21) / c / sig,
        "vrel": vrel, "flujo": (2 * (c - lo) / rango - 1) * np.exp(vrel),
        "cuerpo": cuerpo, "mecha_inf": mecha_inf, "mecha_sup": mecha_sup,
        "apertura": (c / o[:, :1] - 1) / sig, "pos_dia": (c - mind) / np.where(maxd - mind > 0, maxd - mind, np.nan),
        "minuto": np.array(minuto), "sig": sig,
    }


RASGOS = ("z1", "z5", "z15", "z30", "vwap", "ruptura", "rsi", "boll", "ema", "vrel", "flujo", "cuerpo", "mecha_inf",
          "mecha_sup", "apertura", "pos_dia", "minuto")


def cruce(x: np.ndarray) -> np.ndarray:
    """+1 si x pasa de ≤0 a >0 en k, −1 si pasa de ≥0 a <0."""
    prev = np.full_like(x, np.nan)
    prev[:, 1:] = x[:, :-1]
    return ((prev <= 0) & (x > 0)).astype(float) - ((prev >= 0) & (x < 0)).astype(float)


def reglas(f: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    """10 reglas clásicas, fijadas antes de mirar resultados: +1 compra, −1 vende, 0 nada."""
    s = np.sign
    env_prev = np.full_like(f["cuerpo"], np.nan)
    env_prev[:, 1:] = f["cuerpo"][:, :-1]
    return {
        "ruptura_30m_sigue": f["ruptura"],
        "cruce_vwap_sigue": cruce(f["vwap"]),
        "impulso_5m_sigue": s(f["z5"]) * (np.abs(f["z5"]) > 2),
        "vela_extrema_revierte": -s(f["z1"]) * (np.abs(f["z1"]) > 3),
        "rsi_extremo_revierte": -s(f["rsi"]) * (np.abs(f["rsi"]) > 30),
        "bollinger_fuera_revierte": -s(f["boll"]) * (np.abs(f["boll"]) > 2),
        "cruce_ema_9_21_sigue": cruce(f["ema"]),
        "volumen_alto_sigue": s(f["cuerpo"]) * ((f["vrel"] > np.log(3)) & (np.abs(f["cuerpo"]) > 0.6)),
        "envolvente_sigue": s(f["cuerpo"]) * ((s(f["cuerpo"]) == -s(env_prev)) & (np.abs(f["cuerpo"]) > 0.6)
                                               & (f["vrel"] > np.log(1.5))),
        "martillo_estrella": (((f["mecha_inf"] > 0.6) & (f["pos_dia"] < 0.1)).astype(float)
                              - ((f["mecha_sup"] > 0.6) & (f["pos_dia"] > 0.9)).astype(float)),
    }


def futuro(p: Panel, h: int) -> np.ndarray:
    """Rendimiento de entrar en la apertura de k+1 y salir al cierre de k+h (NaN si no cabe en la sesión)."""
    y = np.full_like(p.c, np.nan)
    y[:, : MINUTOS - h] = p.c[:, h:] / p.o[:, 1: MINUTOS - h + 1] - 1
    return y


def costo(p: Panel, simbolo: str) -> np.ndarray:
    """Ida y vuelta por vela: ETF con medio spread medido; acciones, medio tick ($0,005) sobre el precio, mínimo 0,3 pb;
    más 1 pb de deslizamiento por lado."""
    if simbolo in intradia.MEDIO_SPREAD:
        medio = np.full_like(p.c, intradia.MEDIO_SPREAD[simbolo])
    else:
        medio = np.maximum(0.005 / p.c, 0.3e-4)
    return 2 * (medio + intradia.DESLIZAMIENTO)


def valido() -> np.ndarray:
    m = np.zeros(MINUTOS, bool)
    m[MIRADA:] = True
    return m
