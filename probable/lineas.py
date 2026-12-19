"""«Hasta dónde toca» (LAB-73): figuras de gráfico con entrada, objetivo y stop, como se dibujan a mano.

Cada figura da una operación con dirección, objetivo y stop al cierre de la vela k (solo con máximos y mínimos locales
ya confirmados: q velas a cada lado cerradas); se entra en la apertura de k+1 y se sale al tocar el objetivo o el stop
(si los dos caen en la misma vela, cuenta el stop) o al llegar al límite de tiempo.

Figuras: línea de tendencia rota, ruptura de soporte/resistencia, rebote en canal, retroceso de Fibonacci 61,8 %,
doble suelo/techo, bandera y rebote en VWAP (solo intradía)."""

from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass

import numpy as np

Q = 3
SEPARACION = 5
VIGENCIA = 3
VENTANA = 60  # velas hacia atrás para buscar niveles y figuras
TOLERANCIA = 0.3  # en ATR: dos toques «iguales»
FIGURAS = ("linea_tendencia", "soporte_resistencia", "canal", "fibonacci", "doble_suelo_techo", "bandera", "vwap")


@dataclass
class Operacion:
    k: int
    dir: int
    objetivo: float
    stop: float
    figura: str


def pivotes(h: np.ndarray, lo: np.ndarray, q: int = Q) -> tuple[list[int], list[int]]:
    n = len(h)
    altos, bajos = [], []
    for i in range(q, n - q):
        # Estrictamente mayor que las q velas de la izquierda y mayor o igual que las q de la derecha (empates: el primero)
        if h[i] > h[i - q: i].max() and h[i] >= h[i + 1: i + q + 1].max():
            altos.append(i)
        if lo[i] < lo[i - q: i].min() and lo[i] <= lo[i + 1: i + q + 1].min():
            bajos.append(i)
    return altos, bajos


def atr(h: np.ndarray, lo: np.ndarray, c: np.ndarray, n: int = 14) -> np.ndarray:
    prev = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - lo, np.maximum(np.abs(h - prev), np.abs(lo - prev)))
    out = np.full(len(c), np.nan)
    cs = np.cumsum(tr)
    out[n - 1:] = (cs[n - 1:] - np.r_[0, cs[:-n]]) / n
    return out


def senales(o, h, lo, c, vwap=None, q: int = Q, desde: int = 20) -> list[Operacion]:
    """Todas las figuras sobre una serie (un día intradía o la historia diaria de un activo)."""
    h, lo, c = np.asarray(h, float), np.asarray(lo, float), np.asarray(c, float)
    a = atr(h, lo, c)
    pa, pb = pivotes(h, lo, q)
    if vwap is not None:
        sobre = np.r_[0, np.cumsum(c > vwap)]  # cuántas velas cerraron sobre el VWAP hasta k−1
    H, L, C = h.tolist(), lo.tolist(), c.tolist()
    ops: list[Operacion] = []
    usado: dict[str, object] = {}

    def nueva(fig: str, clave, k: int, d: int, obj: float, stop: float) -> None:
        if usado.get(fig) == clave:
            return
        if d > 0 and not (stop < C[k] < obj) or d < 0 and not (obj < C[k] < stop):
            return
        usado[fig] = clave
        ops.append(Operacion(k, d, obj, stop, fig))

    for k in range(max(desde, 1), len(C)):
        ak = a[k]
        if not ak > 0:
            continue
        altos = pa[: bisect_right(pa, k - q)]
        bajos = pb[: bisect_right(pb, k - q)]
        altos = [i for i in altos[-8:] if i >= k - VENTANA]
        bajos = [i for i in bajos[-8:] if i >= k - VENTANA]
        # 1) línea de tendencia rota (movimiento medido)
        if len(altos) >= 2:
            i1, i2 = altos[-2], altos[-1]
            if H[i2] < H[i1] and i2 - i1 >= SEPARACION and k - i2 <= VIGENCIA * (i2 - i1):
                m = (H[i2] - H[i1]) / (i2 - i1)
                if C[k] > H[i2] + m * (k - i2) and C[k - 1] <= H[i2] + m * (k - 1 - i2):
                    j = i1 + int(np.argmin(lo[i1: k + 1]))
                    altura = H[i1] + m * (j - i1) - L[j]
                    nueva("linea_tendencia", ("a", i2), k, 1, C[k] + altura, min(L[i2: k + 1]))
        if len(bajos) >= 2:
            i1, i2 = bajos[-2], bajos[-1]
            if L[i2] > L[i1] and i2 - i1 >= SEPARACION and k - i2 <= VIGENCIA * (i2 - i1):
                m = (L[i2] - L[i1]) / (i2 - i1)
                if C[k] < L[i2] + m * (k - i2) and C[k - 1] >= L[i2] + m * (k - 1 - i2):
                    j = i1 + int(np.argmax(h[i1: k + 1]))
                    altura = H[j] - (L[i1] + m * (j - i1))
                    nueva("linea_tendencia", ("b", i2), k, -1, C[k] - altura, max(H[i2: k + 1]))
                # 3) canal alcista: toca la línea de mínimos y cierra arriba → objetivo la paralela de máximos
                linea = L[i2] + m * (k - i2)
                if k - i2 <= VIGENCIA * (i2 - i1) and L[k] <= linea + 0.1 * ak and C[k] > linea and k > i2 + q:
                    j = i1 + int(np.argmax(h[i1: k + 1]))
                    ancho = H[j] - (L[i1] + m * (j - i1))
                    nueva("canal", ("a", i2), k, 1, linea + ancho, linea - 0.5 * ak)
        if len(altos) >= 2:
            i1, i2 = altos[-2], altos[-1]
            if H[i2] < H[i1] and i2 - i1 >= SEPARACION and k - i2 <= VIGENCIA * (i2 - i1) and k > i2 + q:
                m = (H[i2] - H[i1]) / (i2 - i1)
                linea = H[i2] + m * (k - i2)
                if H[k] >= linea - 0.1 * ak and C[k] < linea:
                    j = i1 + int(np.argmin(lo[i1: k + 1]))
                    ancho = H[i1] + m * (j - i1) - L[j]
                    nueva("canal", ("b", i2), k, -1, linea - ancho, linea + 0.5 * ak)
        # 2) ruptura de resistencia/soporte con al menos 2 toques
        for i in reversed(altos[:-1] if len(altos) > 1 else []):
            nivel = H[altos[-1]]
            if abs(H[i] - nivel) <= TOLERANCIA * ak:
                if C[k] > nivel and C[k - 1] <= nivel:
                    base = min(L[i: k + 1])
                    nueva("soporte_resistencia", ("a", altos[-1]), k, 1, nivel + (nivel - base), min(L[max(0, k - 5): k + 1]))
                break
        for i in reversed(bajos[:-1] if len(bajos) > 1 else []):
            nivel = L[bajos[-1]]
            if abs(L[i] - nivel) <= TOLERANCIA * ak:
                if C[k] < nivel and C[k - 1] >= nivel:
                    techo = max(H[i: k + 1])
                    nueva("soporte_resistencia", ("b", bajos[-1]), k, -1, nivel - (techo - nivel), max(H[max(0, k - 5): k + 1]))
                break
        # 4) Fibonacci: tras un impulso de ≥ 3 ATR, retrocede al 61,8 % y rebota → vuelve al extremo
        if altos and bajos:
            ih, il = altos[-1], bajos[-1]
            rango = H[ih] - L[il]
            if rango >= 3 * ak and k > max(ih, il) + q:
                if il < ih:  # impulso alcista
                    n618, n786 = H[ih] - 0.618 * rango, H[ih] - 0.786 * rango
                    if L[k] <= n618 and C[k] > n618 and min(L[ih: k + 1]) > n786:
                        nueva("fibonacci", ("a", ih), k, 1, H[ih], n786)
                else:  # impulso bajista
                    n618, n786 = L[il] + 0.618 * (H[ih] - L[il]), L[il] + 0.786 * (H[ih] - L[il])
                    if il > ih and H[k] >= n618 and C[k] < n618 and max(H[il: k + 1]) < n786:
                        nueva("fibonacci", ("b", il), k, -1, L[il], n786)
        # 5) doble suelo / doble techo: dos mínimos (máximos) parecidos, rompe el cuello
        if len(bajos) >= 2:
            i1, i2 = bajos[-2], bajos[-1]
            if i2 - i1 >= SEPARACION and abs(L[i1] - L[i2]) <= TOLERANCIA * ak:
                cuello = max(H[i1: i2 + 1])
                if C[k] > cuello and C[k - 1] <= cuello and k > i2:
                    piso = min(L[i1], L[i2])
                    nueva("doble_suelo_techo", ("a", i2), k, 1, cuello + (cuello - piso), piso)
        if len(altos) >= 2:
            i1, i2 = altos[-2], altos[-1]
            if i2 - i1 >= SEPARACION and abs(H[i1] - H[i2]) <= TOLERANCIA * ak:
                cuello = min(L[i1: i2 + 1])
                if C[k] < cuello and C[k - 1] >= cuello and k > i2:
                    techo = max(H[i1], H[i2])
                    nueva("doble_suelo_techo", ("b", i2), k, -1, cuello - (techo - cuello), techo)
        # 6) bandera: asta de ≥ 4 ATR en ≤ 10 velas hasta un máximo (mínimo); pausa estrecha; rompe la pausa
        if altos:
            ih = altos[-1]
            j0 = max(0, ih - 10)
            asta = H[ih] - min(L[j0: ih + 1])
            if asta >= 4 * ak and k > ih + q and k - ih <= 20:
                pausa_alto, pausa_bajo = max(H[ih: k]), min(L[ih: k])
                if pausa_alto - pausa_bajo <= 0.5 * asta and C[k] > pausa_alto and C[k - 1] <= pausa_alto:
                    nueva("bandera", ("a", ih), k, 1, C[k] + asta, pausa_bajo)
        if bajos:
            il = bajos[-1]
            j0 = max(0, il - 10)
            asta = max(H[j0: il + 1]) - L[il]
            if asta >= 4 * ak and k > il + q and k - il <= 20:
                pausa_alto, pausa_bajo = max(H[il: k]), min(L[il: k])
                if pausa_alto - pausa_bajo <= 0.5 * asta and C[k] < pausa_bajo and C[k - 1] >= pausa_bajo:
                    nueva("bandera", ("b", il), k, -1, C[k] - asta, pausa_alto)
        # 7) VWAP (intradía): día con tendencia, el precio vuelve al VWAP y rebota → máximo (mínimo) del día
        if vwap is not None and k >= 30:
            vw = vwap[k]
            arriba = int(sobre[k] - sobre[k - 30])
            if arriba >= 25 and L[k] <= vw and C[k] > vw:
                nueva("vwap", ("a", k // 30), k, 1, max(H[: k + 1]), vw - ak)
            elif arriba <= 5 and H[k] >= vw and C[k] < vw:
                nueva("vwap", ("b", k // 30), k, -1, min(L[: k + 1]), vw + ak)
    return ops


def ejecutar(o, h, lo, c, k: int, d: int, objetivo: float, stop: float, limite: int) -> tuple[float, str] | None:
    """Entra en la apertura de k+1; sale en el objetivo, en el stop o al cierre de la vela `limite`.
    Devuelve (rendimiento bruto, motivo) o None si no hay vela siguiente o el hueco ya pasó un extremo."""
    e = k + 1
    limite = min(limite, len(o) - 1)
    if e > limite:
        return None
    px = o[e]
    if (stop - px) * d >= 0 or (objetivo - px) * d <= 0:
        return None
    for t in range(e, limite + 1):
        if (lo[t] <= stop) if d > 0 else (h[t] >= stop):
            s = min(stop, o[t]) if d > 0 else max(stop, o[t])
            return d * (s / px - 1), "stop"
        if (h[t] >= objetivo) if d > 0 else (lo[t] <= objetivo):
            s = max(objetivo, o[t]) if d > 0 else min(objetivo, o[t])
            return d * (s / px - 1), "objetivo"
    return d * (c[limite] / px - 1), "tiempo"
