"""Fórmulas de Pine Script (TradingView) en Python, para traer un indicador a PROBABLE y que dé los mismos avisos.

Un indicador con el mismo nombre no siempre se calcula igual en cada programa. Aquí se sigue lo que hace Pine:
- `ema` y `rma` arrancan con la media simple de los primeros n valores; `rma` es el suavizado de Wilder (alfa 1/n) y es
  el que usan `atr` y `rsi`.
- `stdev` divide entre n (no entre n − 1).
- `crossover` exige estar por encima ahora y en o por debajo en la vela anterior.
- En `supertrend` la dirección NEGATIVA es alcista, como en Pine.

Funciones puras sobre series de pandas ordenadas en el tiempo. Ninguna mira velas posteriores.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def _recursiva(x: pd.Series, n: int, alfa: float) -> pd.Series:
    """Media recursiva que arranca con la media simple de los primeros n valores válidos."""
    v = x.to_numpy(float)
    validos = np.flatnonzero(np.isfinite(v))
    out = pd.Series(np.nan, index=x.index)
    if len(validos) < n:
        return out
    inicio = validos[n - 1]
    y = v[inicio:].copy()
    y[0] = v[validos[:n]].mean()
    out.iloc[inicio:] = pd.Series(y).ewm(alpha=alfa, adjust=False, ignore_na=True).mean().to_numpy()
    return out


def sma(x: pd.Series, n: int) -> pd.Series:
    return x.rolling(n, min_periods=n).mean()


def ema(x: pd.Series, n: int) -> pd.Series:
    return _recursiva(x, n, 2 / (n + 1))


def rma(x: pd.Series, n: int) -> pd.Series:
    return _recursiva(x, n, 1 / n)


def wma(x: pd.Series, n: int) -> pd.Series:
    """Media ponderada: la vela más reciente pesa n y la más antigua 1."""
    v, pesos = x.to_numpy(float), np.arange(1, n + 1, dtype=float)
    out = np.full(len(v), np.nan)
    if len(v) >= n:
        out[n - 1:] = np.lib.stride_tricks.sliding_window_view(v, n) @ pesos / pesos.sum()
    return pd.Series(out, index=x.index)


def hma(x: pd.Series, n: int) -> pd.Series:
    """Media de Hull."""
    return wma(2 * wma(x, n // 2) - wma(x, n), round(np.sqrt(n)))


def stdev(x: pd.Series, n: int) -> pd.Series:
    return x.rolling(n, min_periods=n).std(ddof=0)


def highest(x: pd.Series, n: int) -> pd.Series:
    return x.rolling(n, min_periods=n).max()


def lowest(x: pd.Series, n: int) -> pd.Series:
    return x.rolling(n, min_periods=n).min()


def linreg(x: pd.Series, n: int) -> pd.Series:
    """Valor de hoy en la recta de mínimos cuadrados de los últimos n valores (`ta.linreg` con desplazamiento 0)."""
    # La recta evaluada en su último punto es una combinación fija de medias: 3·WMA − 2·SMA.
    return 3 * wma(x, n) - 2 * sma(x, n)


def tr(h: pd.Series, lo: pd.Series, c: pd.Series) -> pd.Series:
    """Rango verdadero; en la primera vela es máximo − mínimo."""
    return pd.concat([h - lo, (h - c.shift()).abs(), (lo - c.shift()).abs()], axis=1).max(axis=1)


def atr(h: pd.Series, lo: pd.Series, c: pd.Series, n: int) -> pd.Series:
    return rma(tr(h, lo, c), n)


def rsi(x: pd.Series, n: int = 14) -> pd.Series:
    d = x.diff()
    sube, baja = rma(d.clip(lower=0), n), rma(-d.clip(upper=0), n)
    return (100 - 100 / (1 + sube / baja.where(baja != 0))).where(baja != 0, 100.0).where(sube.notna())


def macd(x: pd.Series, rapida: int = 12, lenta: int = 26, senal: int = 9) -> tuple[pd.Series, pd.Series, pd.Series]:
    linea = ema(x, rapida) - ema(x, lenta)
    s = ema(linea, senal)
    return linea, s, linea - s


def crossover(a: pd.Series, b: pd.Series | float) -> pd.Series:
    b = b if isinstance(b, pd.Series) else pd.Series(b, index=a.index)
    return (a > b) & (a.shift() <= b.shift())


def crossunder(a: pd.Series, b: pd.Series | float) -> pd.Series:
    b = b if isinstance(b, pd.Series) else pd.Series(b, index=a.index)
    return (a < b) & (a.shift() >= b.shift())


def supertrend(h: pd.Series, lo: pd.Series, c: pd.Series, factor: float = 3.0, n: int = 10) -> tuple[pd.Series, pd.Series]:
    """(línea, dirección) como `ta.supertrend`: dirección −1 = alcista, +1 = bajista."""
    a, mid, cc = atr(h, lo, c, n).to_numpy(), ((h + lo) / 2).to_numpy(float), c.to_numpy(float)
    m = len(cc)
    linea, direc = np.full(m, np.nan), np.zeros(m, dtype=int)
    sup_prev = inf_prev = np.nan
    for i in range(m):
        if np.isnan(a[i]):
            continue
        sup, inf = mid[i] + factor * a[i], mid[i] - factor * a[i]
        if np.isnan(sup_prev):  # primera vela con ATR: Pine empieza en bajista
            direc[i] = 1
        else:
            inf = inf if inf > inf_prev or cc[i - 1] < inf_prev else inf_prev
            sup = sup if sup < sup_prev or cc[i - 1] > sup_prev else sup_prev
            if direc[i - 1] == 1:
                direc[i] = -1 if cc[i] > sup else 1
            else:
                direc[i] = 1 if cc[i] < inf else -1
        linea[i] = inf if direc[i] == -1 else sup
        sup_prev, inf_prev = sup, inf
    return pd.Series(linea, index=c.index), pd.Series(direc, index=c.index)
