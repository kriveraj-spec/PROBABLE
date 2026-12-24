"""Indicadores populares de TradingView traducidos con las fórmulas de `probable.pine`.

Cada indicador recibe las velas de un activo (open, high, low, close) y devuelve un DataFrame con:
- `aviso`: +1 compra, −1 venta, 0 nada, al cierre de esa vela.
- `linea`: precio de la línea que el indicador usa como stop, o NaN si no tiene (entonces se usa el extremo de 10 velas).

Son versiones propias escritas a partir de la fórmula publicada, con los ajustes de fábrica. Para traer otro indicador,
añade su función y su entrada en `INDICADORES`; la guía está en coordinacion/Indicadores_TradingView.md.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
import pandas as pd

from probable import pine


def giros(estado: pd.Series) -> pd.Series:
    """+1 o −1 en la vela en que el estado (+1/−1/0) pasa al lado contrario del último conocido. El primero no avisa."""
    e = estado.replace(0, np.nan).ffill()
    antes = e.shift()
    return e.where((e != antes) & antes.notna(), 0).fillna(0).astype(int)


def _salida(aviso: pd.Series, linea: pd.Series | None = None) -> pd.DataFrame:
    return pd.DataFrame({"aviso": aviso.astype(int), "linea": np.nan if linea is None else linea}, index=aviso.index)


def _cruces(sube: pd.Series, baja: pd.Series) -> pd.Series:
    return sube.astype(int) - baja.astype(int)


def supertrend(b: pd.DataFrame) -> pd.DataFrame:
    linea, d = pine.supertrend(b.high, b.low, b.close, 3.0, 10)
    return _salida(giros(-d), linea)


def ut_bot(b: pd.DataFrame, clave: float = 1.0, n: int = 10) -> pd.DataFrame:
    c, perdida = b.close.to_numpy(float), (clave * pine.atr(b.high, b.low, b.close, n)).to_numpy()
    s = np.full(len(c), np.nan)
    prev = 0.0
    for i in range(len(c)):
        if np.isnan(perdida[i]):
            continue
        antes = c[i - 1] if i else c[i]
        if c[i] > prev and antes > prev:
            prev = max(prev, c[i] - perdida[i])
        elif c[i] < prev and antes < prev:
            prev = min(prev, c[i] + perdida[i])
        else:
            prev = c[i] - perdida[i] if c[i] > prev else c[i] + perdida[i]
        s[i] = prev
    linea = pd.Series(s, index=b.index)
    return _salida(_cruces(pine.crossover(b.close, linea), pine.crossunder(b.close, linea)), linea)


def chandelier(b: pd.DataFrame, n: int = 22, mult: float = 3.0) -> pd.DataFrame:
    a = mult * pine.atr(b.high, b.low, b.close, n)
    largo, corto = (pine.highest(b.close, n) - a).to_numpy(), (pine.lowest(b.close, n) + a).to_numpy()
    c = b.close.to_numpy(float)
    d, linea = np.zeros(len(c), dtype=int), np.full(len(c), np.nan)
    lp = cp = np.nan
    for i in range(len(c)):
        if np.isnan(largo[i]):
            continue
        if np.isnan(lp):
            lp, cp, d[i] = largo[i], corto[i], 1
        else:
            nl = max(largo[i], lp) if c[i - 1] > lp else largo[i]
            nc = min(corto[i], cp) if c[i - 1] < cp else corto[i]
            d[i] = 1 if c[i] > cp else -1 if c[i] < lp else d[i - 1]  # contra los stops de la vela anterior
            lp, cp = nl, nc
        linea[i] = lp if d[i] == 1 else cp
    return _salida(giros(pd.Series(d, index=b.index)), pd.Series(linea, index=b.index))


def squeeze(b: pd.DataFrame, n: int = 20, mult_kc: float = 1.5) -> pd.DataFrame:
    """Compresión de volatilidad: avisa cuando las bandas de Bollinger salen del canal de Keltner, hacia el impulso.
    El script original usa el multiplicador del canal (1,5) también en las bandas; se conserva igual."""
    m, desv = pine.sma(b.close, n), mult_kc * pine.stdev(b.close, n)
    rango = mult_kc * pine.sma(pine.tr(b.high, b.low, b.close), n)
    comprimido = (m - desv > m - rango) & (m + desv < m + rango)
    medio = ((pine.highest(b.high, n) + pine.lowest(b.low, n)) / 2 + m) / 2
    impulso = pine.linreg(b.close - medio, n)
    suelta = comprimido.shift(fill_value=False) & ~comprimido & impulso.notna()
    return _salida(np.sign(impulso).where(suelta, 0).fillna(0))


def wavetrend(b: pd.DataFrame, canal: int = 10, media: int = 21, nivel: float = 53.0) -> pd.DataFrame:
    """Cruce de las dos ondas dentro de la zona de sobreventa (compra) o de sobrecompra (venta)."""
    ap = (b.high + b.low + b.close) / 3
    esa = pine.ema(ap, canal)
    d = pine.ema((ap - esa).abs(), canal)
    w1 = pine.ema((ap - esa) / (0.015 * d.where(d != 0)), media)
    w2 = pine.sma(w1, 4)
    return _salida(_cruces(pine.crossover(w1, w2) & (w2 < -nivel), pine.crossunder(w1, w2) & (w2 > nivel)))


def hull(b: pd.DataFrame, n: int = 55) -> pd.DataFrame:
    """Hull Suite: la media de Hull contra su valor de hace dos velas."""
    m = pine.hma(b.close, n)
    return _salida(giros(np.sign(m - m.shift(2)).fillna(0)))


@dataclass(frozen=True)
class Indicador:
    calcula: Callable[[pd.DataFrame], pd.DataFrame]
    que_hace: str
    origen: str


INDICADORES = {
    "supertrend": Indicador(supertrend, "compra cuando el cierre supera la banda de 3 ATR y vende cuando la pierde",
                            "ta.supertrend (3, 10), el ejemplo de la guía"),
    "ut_bot": Indicador(ut_bot, "stop móvil de 1 ATR pegado al cierre; avisa cuando el cierre lo cruza",
                        "UT Bot Alerts (QuantNomad), valores 1 y 10"),
    "chandelier": Indicador(chandelier, "stop móvil a 3 ATR del mejor cierre de 22 velas; avisa cuando se rompe",
                            "Chandelier Exit (everget), valores 22 y 3"),
    "squeeze": Indicador(squeeze, "espera a que el precio se comprima y sigue el impulso cuando se suelta",
                         "Squeeze Momentum (LazyBear), valores 20 y 1,5"),
    "wavetrend": Indicador(wavetrend, "compra el cruce al alza en sobreventa y vende el cruce a la baja en sobrecompra",
                           "WaveTrend (LazyBear), valores 10, 21 y ±53"),
    "hull": Indicador(hull, "sigue el giro de la media de Hull de 55 velas", "Hull Suite (InSilico), valor 55"),
}


def calcular(nombre: str, b: pd.DataFrame) -> pd.DataFrame:
    return INDICADORES[nombre].calcula(b)
