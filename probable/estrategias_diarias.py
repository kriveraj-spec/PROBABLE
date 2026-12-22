"""Estrategias de análisis de gráficos en velas DIARIAS, todas con la misma regla: cada una mira solo hasta el cierre
de hoy y dice +1 (imagina que sube), −1 (imagina que baja) o 0 (no ve nada claro).

Sirve a dos cosas (pedido de Rivera, 22-dic-2026: «que sea por días, el análisis de gráfico, que compare todas las
estrategias y todos los índices, que imagine y cheque si estuvo bien»):
- `herramientas.graficos_diario`: cada cierre anota lo que imagina cada estrategia en cada activo y al día
  siguiente (y a 5 días) lo califica. Solo análisis en sombra: no manda órdenes.
- `herramientas.graficos_historia`: la misma tabla sobre 2016–2024 como referencia descriptiva.

Funciones puras: entra un DataFrame de un activo con columnas open, high, low, close, volume ordenado por fecha.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

# Nombre → explicación simple (aparece en el informe).
ESTRATEGIAS = {
    "medias_50_200": "media de 50 días sobre la de 200 (cruce dorado) → sube; debajo → baja",
    "precio_media_200": "precio sobre su media de 200 días → sube; debajo → baja",
    "medias_10_30": "media de 10 días sobre la de 30 → sube; debajo → baja",
    "macd": "MACD (12, 26, 9) sobre su señal → sube; debajo → baja",
    "rsi_reversion": "RSI 14 bajo 30 (sobrevendido) → rebota; sobre 70 (sobrecomprado) → cae",
    "rsi_tendencia": "RSI 14 sobre 55 → sigue subiendo; bajo 45 → sigue bajando",
    "bollinger_reversion": "cierre bajo la banda inferior de Bollinger (20, 2) → rebota; sobre la superior → cae",
    "bollinger_ruptura": "cierre sobre la banda superior → sigue; bajo la inferior → sigue cayendo",
    "donchian_20": "cierre más alto de 20 días (ruptura de canal) → sube; en mínimo → baja",
    "ichimoku_nube": "precio sobre la nube de Ichimoku → sube; debajo → baja; dentro → nada",
    "ichimoku_tenkan_kijun": "línea Tenkan sobre Kijun (Ichimoku) → sube; debajo → baja",
    "heikin_ashi": "dos velas Heikin-Ashi verdes seguidas → sube; dos rojas → baja",
    "supertrend": "Supertrend (10, 3) alcista → sube; bajista → baja",
    "adx_dmi": "ADX > 25 con +DI sobre −DI → sube; con −DI arriba → baja; ADX bajo → nada",
    "estocastico": "estocástico (14, 3) bajo 20 → rebota; sobre 80 → cae",
    "soporte_resistencia": "cierre a menos de 1 % del soporte de 20 días → rebota; de la resistencia → cae",
    "fibonacci": "con tendencia al alza, retroceso al 50–61,8 % del rango de 60 días → sube (y al revés)",
    "gann_cuadrado9": "cuadrado de 9 de Gann: cruza hacia arriba un nivel de 45° → sube; hacia abajo → baja",
    "velas_envolvente": "vela envolvente alcista → sube; envolvente bajista → baja",
    "hueco": "hueco al alza de más de 0,5 % que se sostiene al cierre → sigue; a la baja → sigue",
    "impulso_20": "subió en los últimos 20 días → sigue subiendo; bajó → sigue bajando",
    "reversion_5": "cayó en los últimos 5 días → rebota; subió → corrige",
    "volumen_ruptura": "sube con volumen > 1,5 veces su media de 20 días → sigue; baja con volumen → sigue",
    "sar_parabolico": "SAR parabólico debajo del precio → sube; encima → baja",
}
REFERENCIAS = {"siempre_sube": "dice «sube» todos los días (lo que hace el índice a la larga)"}
PLAZOS = (1, 5)


def _ema(x: pd.Series, n: int) -> pd.Series:
    return x.ewm(span=n, adjust=False, min_periods=n).mean()


def _signo(cond_sube: pd.Series, cond_baja: pd.Series) -> pd.Series:
    s = pd.Series(0, index=cond_sube.index, dtype=int)
    s[cond_sube.fillna(False).astype(bool)] = 1
    s[cond_baja.fillna(False).astype(bool)] = -1
    return s


def _atr(h: pd.Series, lo: pd.Series, c: pd.Series, n: int) -> pd.Series:
    tr = pd.concat([h - lo, (h - c.shift()).abs(), (lo - c.shift()).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()


def _supertrend(h: pd.Series, lo: pd.Series, c: pd.Series, n: int = 10, k: float = 3.0) -> pd.Series:
    atr = _atr(h, lo, c, n).to_numpy()
    mid = ((h + lo) / 2).to_numpy()
    cc = c.to_numpy()
    arriba, abajo = mid + k * atr, mid - k * atr
    dir_ = np.zeros(len(cc), dtype=int)
    fa, fb = np.nan, np.nan
    for i in range(len(cc)):
        if np.isnan(atr[i]):
            continue
        fa = arriba[i] if np.isnan(fa) or arriba[i] < fa or cc[i - 1] > fa else fa
        fb = abajo[i] if np.isnan(fb) or abajo[i] > fb or cc[i - 1] < fb else fb
        prev = dir_[i - 1] if i else 0
        if cc[i] > fa:
            dir_[i] = 1
        elif cc[i] < fb:
            dir_[i] = -1
        else:
            dir_[i] = prev if prev else (1 if cc[i] >= mid[i] else -1)
    return pd.Series(dir_, index=c.index)


def _sar(h: pd.Series, lo: pd.Series, paso: float = 0.02, tope: float = 0.2) -> pd.Series:
    hh, ll = h.to_numpy(), lo.to_numpy()
    n = len(hh)
    dir_ = np.zeros(n, dtype=int)
    if n < 3:
        return pd.Series(dir_, index=h.index)
    alza, sar, ep, af = True, ll[0], hh[0], paso
    for i in range(1, n):
        sar = sar + af * (ep - sar)
        if alza:
            sar = min(sar, ll[i - 1], ll[i - 2] if i > 1 else ll[i - 1])
            if ll[i] < sar:
                alza, sar, ep, af = False, ep, ll[i], paso
            elif hh[i] > ep:
                ep, af = hh[i], min(af + paso, tope)
        else:
            sar = max(sar, hh[i - 1], hh[i - 2] if i > 1 else hh[i - 1])
            if hh[i] > sar:
                alza, sar, ep, af = True, ep, hh[i], paso
            elif ll[i] < ep:
                ep, af = ll[i], min(af + paso, tope)
        dir_[i] = 1 if alza else -1
    dir_[:20] = 0  # arranque
    return pd.Series(dir_, index=h.index)


def _gann(c: pd.Series) -> pd.Series:
    """Cuadrado de 9: niveles en (√precio + k/4)² (cada 45° de giro). Señal el día que el cierre cruza un nivel."""
    r = np.sqrt(c.clip(lower=1e-9))
    nivel_hoy = np.floor(r * 4)
    nivel_ayer = nivel_hoy.shift()
    return _signo(nivel_hoy > nivel_ayer, nivel_hoy < nivel_ayer)


def senales(b: pd.DataFrame) -> pd.DataFrame:
    """Una columna por estrategia con +1/−1/0 al cierre de cada día (sin mirar adelante)."""
    o, h, lo, c, v = (b[k].astype(float) for k in ("open", "high", "low", "close", "volume"))
    s: dict[str, pd.Series] = {}
    m10, m30, m50, m200 = (c.rolling(n, min_periods=n).mean() for n in (10, 30, 50, 200))
    s["medias_50_200"] = _signo(m50 > m200, m50 < m200)
    s["precio_media_200"] = _signo(c > m200, c < m200)
    s["medias_10_30"] = _signo(m10 > m30, m10 < m30)
    macd = _ema(c, 12) - _ema(c, 26)
    sen = _ema(macd, 9)
    s["macd"] = _signo(macd > sen, macd < sen)
    d = c.diff()
    rs = d.clip(lower=0).ewm(alpha=1 / 14, adjust=False, min_periods=14).mean() / \
        (-d.clip(upper=0)).ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    rsi = 100 - 100 / (1 + rs)
    s["rsi_reversion"] = _signo(rsi < 30, rsi > 70)
    s["rsi_tendencia"] = _signo(rsi > 55, rsi < 45)
    m20, sd20 = c.rolling(20, min_periods=20).mean(), c.rolling(20, min_periods=20).std()
    s["bollinger_reversion"] = _signo(c < m20 - 2 * sd20, c > m20 + 2 * sd20)
    s["bollinger_ruptura"] = _signo(c > m20 + 2 * sd20, c < m20 - 2 * sd20)
    s["donchian_20"] = _signo(c >= c.rolling(20, min_periods=20).max(), c <= c.rolling(20, min_periods=20).min())
    tenkan = (h.rolling(9, min_periods=9).max() + lo.rolling(9, min_periods=9).min()) / 2
    kijun = (h.rolling(26, min_periods=26).max() + lo.rolling(26, min_periods=26).min()) / 2
    span_a = ((tenkan + kijun) / 2).shift(26)  # la nube que se ve hoy fue proyectada hace 26 sesiones
    span_b = ((h.rolling(52, min_periods=52).max() + lo.rolling(52, min_periods=52).min()) / 2).shift(26)
    techo, piso = np.fmax(span_a, span_b), np.fmin(span_a, span_b)
    s["ichimoku_nube"] = _signo(c > techo, c < piso)
    s["ichimoku_tenkan_kijun"] = _signo(tenkan > kijun, tenkan < kijun)
    ha_c = (o + h + lo + c) / 4
    hc = ha_c.to_numpy(copy=True)
    ho = hc.copy()
    ho[0] = (o.iloc[0] + c.iloc[0]) / 2
    for i in range(1, len(ho)):
        ho[i] = (ho[i - 1] + hc[i - 1]) / 2
    verde = pd.Series(hc > ho, index=c.index)
    s["heikin_ashi"] = _signo(verde & verde.shift(fill_value=False),
                              ~verde & ~verde.shift(fill_value=True))
    s["supertrend"] = _supertrend(h, lo, c)
    up, dn = h.diff(), -lo.diff()
    pdm = pd.Series(np.where((up > dn) & (up > 0), up, 0.0), index=c.index)
    mdm = pd.Series(np.where((dn > up) & (dn > 0), dn, 0.0), index=c.index)
    atr14 = _atr(h, lo, c, 14)
    pdi = 100 * pdm.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean() / atr14
    mdi = 100 * mdm.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean() / atr14
    adx = (100 * (pdi - mdi).abs() / (pdi + mdi)).ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    s["adx_dmi"] = _signo((adx > 25) & (pdi > mdi), (adx > 25) & (mdi > pdi))
    k = 100 * (c - lo.rolling(14, min_periods=14).min()) / (h.rolling(14, min_periods=14).max()
                                                            - lo.rolling(14, min_periods=14).min())
    k3 = k.rolling(3, min_periods=3).mean()
    s["estocastico"] = _signo(k3 < 20, k3 > 80)
    sop, res = lo.rolling(20, min_periods=20).min().shift(), h.rolling(20, min_periods=20).max().shift()
    s["soporte_resistencia"] = _signo((c - sop).abs() / c < 0.01, (res - c).abs() / c < 0.01)
    mx, mn = h.rolling(60, min_periods=60).max(), lo.rolling(60, min_periods=60).min()
    ret = (mx - c) / (mx - mn)  # 0 = en el máximo, 1 = en el mínimo
    s["fibonacci"] = _signo((c > m200) & ret.between(0.5, 0.618), (c < m200) & ret.between(0.382, 0.5))
    s["gann_cuadrado9"] = _gann(c)
    cuerpo_ayer = c.shift() - o.shift()
    s["velas_envolvente"] = _signo((cuerpo_ayer < 0) & (c > o) & (o <= c.shift()) & (c >= o.shift()),
                                   (cuerpo_ayer > 0) & (c < o) & (o >= c.shift()) & (c <= o.shift()))
    gap = o / c.shift() - 1
    s["hueco"] = _signo((gap > 0.005) & (c > o), (gap < -0.005) & (c < o))
    s["impulso_20"] = _signo(c > c.shift(20), c < c.shift(20))
    s["reversion_5"] = _signo(c < c.shift(5), c > c.shift(5))
    vol_alto = v > 1.5 * v.rolling(20, min_periods=20).mean().shift()
    s["volumen_ruptura"] = _signo(vol_alto & (c > c.shift()), vol_alto & (c < c.shift()))
    s["sar_parabolico"] = _sar(h, lo)
    out = pd.DataFrame(s, index=b.index)
    out.iloc[:200] = 0  # hasta tener 200 sesiones (media de 200) nadie opina: misma muestra para todas
    out["siempre_sube"] = 1
    return out


def consenso(fila: pd.Series) -> int:
    """Mayoría simple de las estrategias que opinan (sin las referencias)."""
    x = fila[[k for k in ESTRATEGIAS if k in fila.index]]
    t = int((x > 0).sum() - (x < 0).sum())
    return int(np.sign(t))


def tabla_historica(barras: dict[str, pd.DataFrame], cortes: dict[str, tuple[str, str]]) -> pd.DataFrame:
    """Acierto y pb medios por estrategia, plazo y tramo, sumando todos los activos. Rendimiento cierre→cierre."""
    filas = []
    for activo, b in barras.items():
        b = b.sort_index()
        sig = senales(b)
        sig["consenso"] = np.sign(sig[list(ESTRATEGIAS)].gt(0).sum(axis=1) - sig[list(ESTRATEGIAS)].lt(0).sum(axis=1))
        c = b["close"].astype(float)
        for h in PLAZOS:
            r = c.shift(-h) / c - 1
            for tramo, (ini, fin) in cortes.items():
                m = (b.index >= pd.Timestamp(ini)) & (b.index <= pd.Timestamp(fin)) & r.notna().to_numpy()
                for est in sig.columns:
                    x = sig.loc[m, est]
                    x = x[x != 0]
                    if x.empty:
                        continue
                    rr = r.loc[x.index]
                    filas.append({"activo": activo, "estrategia": est, "plazo": h, "tramo": tramo, "n": len(x),
                                  "aciertos": int((np.sign(rr) == x).sum()), "suma_pb": float(1e4 * (x * rr).sum()),
                                  "deriva_pb": float(1e4 * rr.sum())})
    return pd.DataFrame(filas)


def resumir(t: pd.DataFrame) -> pd.DataFrame:
    g = t.groupby(["estrategia", "plazo", "tramo"])[["n", "aciertos", "suma_pb", "deriva_pb"]].sum().reset_index()
    g["acierto_%"] = 100 * g.aciertos / g.n
    g["pb_por_senal"] = g.suma_pb / g.n
    g["deriva_pb"] = g.deriva_pb / g.n  # lo que daba el activo en esos mismos días, sin elegir dirección
    return g
