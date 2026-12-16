"""Análisis técnico de gráficos convertido en números (LAB-56, protocolo en investigacion/LAB56.md).

Lo que un chartista dibuja a mano sobre el gráfico, aquí se calcula igual para todas las velas y sin mirar el futuro.
Cubre soportes y resistencias, líneas de tendencia, figuras (doble techo o suelo, hombro-cabeza-hombro, triángulo,
bandera), Fibonacci, el cuadrado de 9 de Gann, RSI, MACD, Bollinger, medias y el pivote del día anterior.

Un **pivote** (máximo o mínimo local) es una vela cuyo máximo (o mínimo) supera a las 2 velas de cada lado. Solo se
conoce 2 velas después, así que en la decisión k solo cuentan los pivotes hasta k − 2. Las distancias se miden en
«escalas» del activo: la desviación de 15 min de las sesiones previas (la misma de `probable.velas`).

Elliott no entra: no tiene una definición mecánica única (dos analistas cuentan las ondas distinto).

`rasgos(barras, activo)` devuelve una fila por decisión (mismas franjas que `probable.velas`), lista para unir por
(activo, inicio). `REGLAS` traduce cada figura a la dirección que le da el manual: +1 sube, −1 baja, 0 nada."""

from __future__ import annotations

import numpy as np
import pandas as pd

from probable import velas

L = 78  # velas que mira el chartista: 3 sesiones de 15 min
FIB = (0.382, 0.5, 0.618)
TOPE = velas.TOPE

RASGOS = ["res", "sop", "res_fuerza", "sop_fuerza", "ruptura", "pendiente", "ajuste", "linea_sop", "linea_res",
          "triangulo", "compresion", "doble", "hch", "bandera", "fib_ret", "fib_dorada", "gann_dist", "gann_cruce",
          "rsi", "macd", "bollinger", "media50", "pivote_dia", "r1s1"]
NOMBRES = {
    "res": "distancia a la resistencia de arriba", "sop": "distancia al soporte de abajo",
    "res_fuerza": "veces que tocó esa resistencia", "sop_fuerza": "veces que tocó ese soporte",
    "ruptura": "rompió el máximo (+) o el mínimo (−) de 3 sesiones", "pendiente": "inclinación de la tendencia (1 sesión)",
    "ajuste": "qué tan recta es la tendencia (R²)", "linea_sop": "distancia a la línea de tendencia de mínimos",
    "linea_res": "distancia a la línea de tendencia de máximos", "triangulo": "triángulo (máximos bajan y mínimos suben)",
    "compresion": "el rango se está cerrando", "doble": "doble suelo (+) o doble techo (−) confirmado",
    "hch": "hombro-cabeza-hombro (−) o invertido (+)", "bandera": "bandera tras un impulso (sentido del impulso)",
    "fib_ret": "retroceso de Fibonacci del último tramo", "fib_dorada": "en la zona dorada de Fibonacci (50–61,8 %)",
    "gann_dist": "distancia al nivel de Gann (cuadrado de 9) más cercano", "gann_cruce": "cruzó un nivel de Gann",
    "rsi": "RSI de 14 velas", "macd": "histograma del MACD", "bollinger": "posición en las bandas de Bollinger",
    "media50": "distancia a la media de 50 velas", "pivote_dia": "distancia al pivote del día anterior",
    "r1s1": "por encima de R1 (+) o por debajo de S1 (−)",
}


def _pivotes(h: np.ndarray, lo: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    n = len(h)
    ph, pl = np.zeros(n, bool), np.zeros(n, bool)
    for i in range(2, n - 2):
        ph[i] = h[i] > max(h[i - 2], h[i - 1]) and h[i] >= max(h[i + 1], h[i + 2])
        pl[i] = lo[i] < min(lo[i - 2], lo[i - 1]) and lo[i] <= min(lo[i + 1], lo[i + 2])
    return ph, pl


def _ema(x: pd.Series, n: int) -> pd.Series:
    return x.ewm(span=n, adjust=False).mean()


def rasgos(barras: pd.DataFrame, activo: str) -> pd.DataFrame:
    d = velas._sesion(barras)
    if d.empty:
        return pd.DataFrame(columns=["activo", "inicio"] + RASGOS)
    g = d.groupby("fecha")
    ret = np.log(d.close / g["close"].shift(1).fillna(d.open))
    ss, nn = (ret ** 2).groupby(d.fecha).sum(), ret.groupby(d.fecha).count()
    esc = np.sqrt(ss.shift(1).rolling(velas.PREVIAS, min_periods=velas.MIN_PREVIAS).sum()
                  / nn.shift(1).rolling(velas.PREVIAS, min_periods=velas.MIN_PREVIAS).sum())
    d["esc"] = d.fecha.map(esc)
    dia = g.agg(H=("high", "max"), Lo=("low", "min"), C=("close", "last")).shift(1)
    d = d.join(dia, on="fecha")
    c, o, h, lo = (d[k].to_numpy(float) for k in ("close", "open", "high", "low"))
    e = d.esc.to_numpy(float)
    # Indicadores clásicos (serie continua de velas regulares).
    cs = d.close
    delta = cs.diff()
    sube, baja = delta.clip(lower=0).rolling(14).mean(), (-delta.clip(upper=0)).rolling(14).mean()
    rsi = 100 - 100 / (1 + sube / baja.replace(0, np.nan))
    macd_l = _ema(cs, 12) - _ema(cs, 26)
    hist = (macd_l - _ema(macd_l, 9)).to_numpy()
    m20, s20 = cs.rolling(20).mean(), cs.rolling(20).std()
    m50 = cs.rolling(50).mean().to_numpy()
    boll = ((cs - m20) / (2 * s20.replace(0, np.nan))).to_numpy()
    rsi = rsi.to_numpy()
    ph, pl = _pivotes(h, lo)
    pos = np.flatnonzero(d.franja.isin(velas.FRANJAS).to_numpy() & np.isfinite(e) & (e > 0))
    filas = []
    for k in pos:
        ek, ck = e[k], c[k]
        a = max(0, k - L + 1)
        ih = [i for i in np.flatnonzero(ph[a:k - 1]) + a]  # pivotes confirmados (i ≤ k − 2)
        il = [i for i in np.flatnonzero(pl[a:k - 1]) + a]
        def dist(p: float, ck: float = ck, ek: float = ek) -> float:
            return (p - ck) / (ck * ek)

        arriba = [h[i] for i in ih if h[i] > ck]
        abajo = [lo[i] for i in il if lo[i] < ck]
        niveles = np.array([h[i] for i in ih] + [lo[i] for i in il])
        f = dict.fromkeys(RASGOS, 0.0)
        if arriba:
            r = min(arriba)
            f["res"] = min(dist(r), TOPE)
            f["res_fuerza"] = float(np.sum(np.abs(niveles - r) / (ck * ek) < 0.5))
        else:
            f["res"] = TOPE
        if abajo:
            s = max(abajo)
            f["sop"] = min(-dist(s), TOPE)
            f["sop_fuerza"] = float(np.sum(np.abs(niveles - s) / (ck * ek) < 0.5))
        else:
            f["sop"] = TOPE
        if k - a >= 10:
            f["ruptura"] = 1.0 if ck > h[a:k].max() else (-1.0 if ck < lo[a:k].min() else 0.0)
        y = np.log(c[max(0, k - 25):k + 1])
        if len(y) >= 10:
            t = np.arange(len(y))
            b, a0 = np.polyfit(t, y, 1)
            res_ = y - (a0 + b * t)
            f["pendiente"] = b * len(y) / (ek * np.sqrt(len(y)))
            f["ajuste"] = 1 - res_.var() / max(y.var(), 1e-18)
        if len(il) >= 2:
            i1, i2 = il[-2], il[-1]
            if lo[i2] > lo[i1]:  # línea alcista de mínimos
                f["linea_sop"] = -dist(lo[i2] + (lo[i2] - lo[i1]) / (i2 - i1) * (k - i2))
        if len(ih) >= 2:
            i1, i2 = ih[-2], ih[-1]
            if h[i2] < h[i1]:  # línea bajista de máximos
                f["linea_res"] = dist(h[i2] + (h[i2] - h[i1]) / (i2 - i1) * (k - i2))
        if len(ih) >= 2 and len(il) >= 2:
            f["triangulo"] = float(h[ih[-1]] < h[ih[-2]] and lo[il[-1]] > lo[il[-2]])
        if k >= 39:
            r13 = h[k - 12:k + 1].max() - lo[k - 12:k + 1].min()
            r26 = h[k - 38:k - 12].max() - lo[k - 38:k - 12].min()
            if r13 > 0 and r26 > 0:
                f["compresion"] = np.log(r13 / r26)
                polo = np.log(c[k - 13] / c[k - 26]) / (ek * np.sqrt(13))
                if abs(polo) > 2 and r13 / r26 < 0.5:
                    f["bandera"] = float(np.sign(polo))
        if len(ih) >= 2:
            i1, i2 = ih[-2], ih[-1]
            if abs(h[i2] - h[i1]) / (ck * ek) < 0.5 and ck < lo[i1:i2 + 1].min():
                f["doble"] = -1.0
        if len(il) >= 2:
            i1, i2 = il[-2], il[-1]
            if abs(lo[i2] - lo[i1]) / (ck * ek) < 0.5 and ck > h[i1:i2 + 1].max():
                f["doble"] = 1.0
        if len(ih) >= 3:
            i1, i2, i3 = ih[-3:]
            if h[i2] > max(h[i1], h[i3]) and abs(h[i3] - h[i1]) / (ck * ek) < 1 and ck < lo[i1:i3 + 1].min():
                f["hch"] = -1.0
        if len(il) >= 3:
            i1, i2, i3 = il[-3:]
            if lo[i2] < min(lo[i1], lo[i3]) and abs(lo[i3] - lo[i1]) / (ck * ek) < 1 and ck > h[i1:i3 + 1].max():
                f["hch"] = 1.0
        if ih and il:
            jh, jl = ih[-1], il[-1]
            tramo = h[jh] - lo[jl]
            if tramo > 0:
                subida = jh > jl  # el último tramo fue de un mínimo a un máximo
                r = (h[jh] - ck) / tramo if subida else (ck - lo[jl]) / tramo
                signo = 1.0 if subida else -1.0
                f["fib_ret"] = signo * float(np.clip(r, -1, 2))
                if 0.5 <= r <= 0.618:
                    f["fib_dorada"] = signo
        cprev = d.C.iloc[k]
        if np.isfinite(cprev) and cprev > 0:
            raiz = np.sqrt(cprev)
            lv = (raiz + np.arange(-16, 17) * 0.125) ** 2  # cuadrado de 9: un nivel cada 45°
            j = int(np.argmin(np.abs(lv - ck)))
            f["gann_dist"] = (ck - lv[j]) / (ck * ek)
            cruces = [np.sign(ck - x) for x in lv if (o[k] - x) * (ck - x) < 0]
            f["gann_cruce"] = float(cruces[0]) if cruces else 0.0
            hp, lp = d.H.iloc[k], d.Lo.iloc[k]
            pv = (hp + lp + cprev) / 3
            f["pivote_dia"] = (ck - pv) / (ck * ek * np.sqrt(26))
            f["r1s1"] = 1.0 if ck > 2 * pv - lp else (-1.0 if ck < 2 * pv - hp else 0.0)
        if np.isfinite(rsi[k]):
            f["rsi"] = (rsi[k] - 50) / 50
        if np.isfinite(hist[k]) and k >= 35:
            f["macd"] = hist[k] / (ck * ek)
        if np.isfinite(boll[k]):
            f["bollinger"] = boll[k]
        if np.isfinite(m50[k]):
            f["media50"] = np.log(ck / m50[k]) / (ek * np.sqrt(50))
        filas.append({"activo": activo, "inicio": d.inicio.iloc[k],
                      **{kk: float(np.clip(v, -TOPE, TOPE)) if np.isfinite(v) else 0.0 for kk, v in f.items()}})
    return pd.DataFrame(filas, columns=["activo", "inicio"] + RASGOS)


def _cerca(x: pd.Series, umbral: float) -> pd.Series:
    """Cerca de una línea que existe (0 exacto = no hay línea trazada)."""
    return (x.abs() < umbral) & (x != 0)


# Dirección que da el manual a cada figura o señal (+1 sube, −1 baja, 0 no hay señal). Fijadas antes de ver datos.
REGLAS = {
    "hombro-cabeza-hombro": lambda x: x.hch,
    "doble techo / doble suelo": lambda x: x.doble,
    "ruptura de 3 sesiones (sigue)": lambda x: x.ruptura,
    "bandera (sigue el impulso)": lambda x: x.bandera,
    "triángulo + ruptura": lambda x: x.ruptura * x.triangulo,
    "zona dorada de Fibonacci (rebota)": lambda x: x.fib_dorada,
    "rebote en soporte fuerte": lambda x: ((x.sop < 0.5) & (x.sop_fuerza >= 2)).astype(float),
    "rechazo en resistencia fuerte": lambda x: -((x.res < 0.5) & (x.res_fuerza >= 2)).astype(float),
    "RSI extremo (revierte)": lambda x: np.where(x.rsi < -0.4, 1.0, np.where(x.rsi > 0.4, -1.0, 0.0)),
    "Bollinger fuera de banda (revierte)": lambda x: np.where(x.bollinger < -1, 1.0, np.where(x.bollinger > 1, -1.0, 0.0)),
    "cruce de nivel de Gann (sigue)": lambda x: x.gann_cruce,
    "rebote en línea de tendencia": lambda x: (_cerca(x.linea_sop, 0.5)).astype(float) - (_cerca(x.linea_res, 0.5)).astype(float),
}


def chartista(x: pd.DataFrame) -> pd.Series:
    """Competidor `chartista-v1`: vota la primera figura que aparezca, en el orden de REGLAS; si no hay ninguna, pasa."""
    out = pd.Series(0.0, index=x.index)
    for f in REGLAS.values():
        v = pd.Series(np.asarray(f(x), float), index=x.index)
        out = out.where(out != 0, v)
    return np.sign(out)
