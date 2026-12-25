"""Gráfico footprint: cuánto se compró y cuánto se vendió «con apuro» en cada precio de cada vela.

Una operación es compra agresiva si quien tenía apuro fue el comprador (pagó el precio que pedían) y venta agresiva si
fue el vendedor. Binance lo publica en cada operación; en acciones hay que estimarlo (`regla_tick`, `lee_ready`).

`construir` arma la huella desde operaciones sueltas, `lecturas` la analiza vela por vela y `frases` lo cuenta en
palabras. Todo usa solo operaciones de la vela o anteriores. Medido en investigacion/LAB_FP1.md: describe quién
empujó, y no debe presentarse como señal de compra o venta salvo que ese estudio lo diga."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import pandas as pd

RAZON = 3.0  # un lado triplica al otro en diagonal: desequilibrio
APILADOS = 3  # niveles seguidos con desequilibrio hacia el mismo lado: zona
AREA = 0.70  # parte del volumen que forma el área de valor
NIVELES = 14  # filas que se buscan en una vela típica
CORTA, LARGA = 4, 16  # velas del delta acumulado y de los extremos recientes


@dataclass
class Huella:
    """Velas × niveles de precio. `piso[j]` es el borde inferior del nivel j; `paso`, su alto."""
    inicio: np.ndarray  # datetime64[ns] UTC de cada vela
    piso: np.ndarray
    paso: float
    compra: np.ndarray  # [vela, nivel]
    venta: np.ndarray
    ohlc: np.ndarray  # [vela, 4]
    n: np.ndarray  # operaciones por vela
    delta_max: np.ndarray  # mayor y menor delta acumulado dentro de la vela
    delta_min: np.ndarray
    grandes: np.ndarray  # [vela, 2]: compra y venta en operaciones grandes


# ---------------------------------------------------------------- quién tenía apuro
def regla_tick(precio: np.ndarray) -> np.ndarray:
    """+1 compra, −1 venta: el signo del último cambio de precio. 0 mientras no haya habido ninguno."""
    d = np.sign(np.diff(np.asarray(precio, float), prepend=np.nan))
    d[~np.isfinite(d)] = 0
    ult = np.maximum.accumulate(np.where(d != 0, np.arange(len(d)), 0))
    return d[ult].astype(np.int8)


def lee_ready(precio: np.ndarray, compra: np.ndarray, venta: np.ndarray) -> np.ndarray:
    """Lee y Ready (1991): contra el punto medio de la mejor oferta vigente; en el medio, la regla del tick.

    `compra` y `venta` son las mejores cotizaciones (bid y ask) vigentes justo antes de cada operación."""
    precio = np.asarray(precio, float)
    medio = (np.asarray(compra, float) + np.asarray(venta, float)) / 2
    s = np.sign(np.round(precio - medio, 9))
    return np.where(np.isfinite(s) & (s != 0), s, regla_tick(precio)).astype(np.int8)


# ---------------------------------------------------------------- construir
def paso_redondo(rango: float, niveles: int = NIVELES, minimo: float = 0.0) -> float:
    """Alto de nivel 1, 2 o 5 × 10^k para que una vela de ese rango ocupe unas `niveles` filas."""
    x = max(rango / niveles, minimo, 1e-12)
    b = 10.0 ** math.floor(math.log10(x) + 1e-12)
    return max(next(m * b for m in (1, 2, 5, 10) if m * b >= x * (1 - 1e-9)), minimo)


def construir(t: np.ndarray, precio: np.ndarray, cantidad: np.ndarray, lado: np.ndarray, paso: float,
              inicio: np.datetime64, velas: int, minutos: int = 15, grande: float = math.inf) -> Huella:
    """Huella de `velas` velas desde `inicio`. `t` en datetime64 y ordenado; `lado` +1 compra, −1 venta, 0 sin saber
    (se reparte a medias). `grande`: valor (precio × cantidad) desde el que una operación cuenta como grande."""
    precio, cantidad, lado = np.asarray(precio, float), np.asarray(cantidad, float), np.asarray(lado)
    inicio = np.datetime64(inicio, "ns")
    ini = inicio + np.arange(velas) * np.timedelta64(minutos * 60 * 10**9, "ns")
    ns = np.asarray(t, "datetime64[ns]").astype(np.int64) - inicio.astype(np.int64)
    if len(ns) > 1 and (np.diff(ns) < 0).any():
        raise ValueError("las operaciones deben venir ordenadas por hora")
    v = ns // (minutos * 60 * 10**9)
    ok = (ns >= 0) & (v < velas)
    v, precio, cantidad, lado = v[ok], precio[ok], cantidad[ok], lado[ok]
    if not len(v):
        z = np.zeros((velas, 1))
        return Huella(ini, np.array([0.0]), paso, z, z.copy(), np.full((velas, 4), np.nan), np.zeros(velas, int),
                      np.zeros(velas), np.zeros(velas), np.zeros((velas, 2)))
    niv = np.floor(precio / paso + 1e-6).astype(np.int64)
    n0, m = int(niv.min()), int(niv.max() - niv.min() + 1)
    llave = v * m + (niv - n0)
    c = cantidad * (1 + lado) / 2
    s = cantidad - c

    def celdas(w: np.ndarray) -> np.ndarray:
        return np.bincount(llave, weights=w, minlength=velas * m).reshape(velas, m)

    n = np.bincount(v, minlength=velas)
    con = np.flatnonzero(n)
    a = np.searchsorted(v, con)
    z = np.append(a[1:], len(v)) - 1
    ohlc = np.full((velas, 4), np.nan)
    ohlc[con] = np.column_stack([precio[a], np.maximum.reduceat(precio, a), np.minimum.reduceat(precio, a), precio[z]])
    ac = np.cumsum(c - s)
    base = np.append(0.0, ac)[a]
    dmax, dmin = np.zeros(velas), np.zeros(velas)
    dmax[con] = np.maximum(np.maximum.reduceat(ac, a) - base, 0)
    dmin[con] = np.minimum(np.minimum.reduceat(ac, a) - base, 0)
    g = precio * cantidad >= grande
    gr = np.column_stack([np.bincount(v[g], weights=x[g], minlength=velas) for x in (c, s)])
    return Huella(ini, (n0 + np.arange(m)) * paso, paso, celdas(c), celdas(s), ohlc, n, dmax, dmin, gr)


# ---------------------------------------------------------------- analizar
def desequilibrios(h: Huella, razon: float = RAZON) -> tuple[np.ndarray, np.ndarray]:
    """Celdas con desequilibrio de compra y de venta, en diagonal: quien compra al precio de arriba se compara con
    quien vende en el nivel de abajo. Solo cuentan niveles con al menos la mitad del volumen medio de un nivel."""
    tot = h.compra + h.venta
    con = (tot > 0).sum(1)
    minimo = (tot.sum(1) / np.maximum(con, 1) / 2)[:, None]
    dc, dv = np.zeros(tot.shape, bool), np.zeros(tot.shape, bool)
    # El nivel vecino tiene que estar dentro del recorrido de la vela.
    vecinos = (tot[:, 1:] > 0) & (tot[:, :-1] > 0)
    arriba, abajo = h.compra[:, 1:], h.venta[:, :-1]
    dc[:, 1:] = vecinos & (arriba >= razon * abajo) & (arriba >= minimo) & (arriba > 0)
    dv[:, :-1] = vecinos & (abajo >= razon * arriba) & (abajo >= minimo) & (abajo > 0)
    return dc, dv


def _racha(d: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Por vela: niveles seguidos más largos y el nivel donde termina esa racha."""
    act, mejor, fin = np.zeros(len(d), int), np.zeros(len(d), int), np.zeros(len(d), int)
    for j in range(d.shape[1]):
        act = np.where(d[:, j], act + 1, 0)
        fin = np.where(act > mejor, j, fin)
        mejor = np.maximum(mejor, act)
    return mejor, fin


def area_valor(vol: np.ndarray, parte: float = AREA) -> tuple[int, int, int]:
    """Índices (bajo, punto de control, alto) del área de valor de un perfil de volumen."""
    poc = int(np.argmax(vol))
    a = b = poc
    suma, meta = vol[poc], parte * vol.sum()
    while suma < meta and (a > 0 or b < len(vol) - 1):
        izq = vol[a - 1] if a > 0 else -1.0
        der = vol[b + 1] if b < len(vol) - 1 else -1.0
        if der >= izq:
            b += 1
            suma += der
        else:
            a -= 1
            suma += izq
    return a, poc, b


def _suma(x: np.ndarray, n: int) -> np.ndarray:
    return pd.Series(x).rolling(n, min_periods=1).sum().to_numpy()


def lecturas(h: Huella) -> pd.DataFrame:
    """Una fila por vela. Cada lectura va de vendedores (−) a compradores (+), salvo las que miden cantidad."""
    tot = h.compra + h.venta
    vol = tot.sum(1)
    con = vol > 0
    v1 = np.where(con, vol, np.nan)
    o, hi, lo, c = h.ohlc.T
    rango = np.where(hi > lo, hi - lo, np.nan)
    delta = h.compra.sum(1) - h.venta.sum(1)
    medio = h.piso + h.paso / 2
    cierre = np.nan_to_num((c - lo) / rango, nan=0.5)
    # Absorción: mucho apuro por vender en el cuarto de abajo y el precio igual cierra arriba (y al revés).
    piso25, techo25 = (lo + 0.25 * (hi - lo))[:, None], (hi - 0.25 * (hi - lo))[:, None]
    v_abajo = np.where(medio[None] <= piso25, h.venta, 0).sum(1) / v1
    c_abajo = np.where(medio[None] <= piso25, h.compra, 0).sum(1) / v1
    c_arriba = np.where(medio[None] >= techo25, h.compra, 0).sum(1) / v1
    v_arriba = np.where(medio[None] >= techo25, h.venta, 0).sum(1) / v1
    dc, dv = desequilibrios(h)
    rc, fc = _racha(dc)
    rv, fv = _racha(dv)
    # Extremos: ¿en el nivel más alto y más bajo todavía había de los dos lados? (subasta sin terminar)
    fila = np.arange(len(vol))
    alto = tot.shape[1] - 1 - np.argmax(tot[:, ::-1] > 0, axis=1)
    bajo = np.argmax(tot > 0, axis=1)

    def abierta(j: np.ndarray) -> np.ndarray:
        x, y = h.compra[fila, j], h.venta[fila, j]
        return np.nan_to_num(np.minimum(x, y) / np.where(x + y > 0, (x + y) / 2, np.nan))
    poc = np.argmax(tot, axis=1)
    d = {
        "delta": delta, "volumen": vol, "n": h.n,
        "delta_rel": delta / v1,
        # + si el delta terminó lejos de su peor momento; − si se dio la vuelta desde el mejor (compradores atrapados).
        "vuelta": ((delta - h.delta_min) - (h.delta_max - delta)) / v1 - delta / v1,
        "absorcion": v_abajo * cierre - c_arriba * (1 - cierre),
        "absorbe_ventas": (v_abajo >= 0.25) & (v_abajo > c_abajo) & (cierre >= 0.5),
        "absorbe_compras": (c_arriba >= 0.25) & (c_arriba > v_arriba) & (cierre <= 0.5),
        "deseq": (dc.sum(1) - dv.sum(1)) / np.maximum((tot > 0).sum(1), 1),
        "racha_compra": rc, "racha_venta": rv,
        "apilados": (rc >= APILADOS).astype(int) - (rv >= APILADOS).astype(int),
        "zona_compra": np.where(rc >= APILADOS, h.piso[np.where(rc > 0, fc - rc + 1, 0)], np.nan),
        "zona_venta": np.where(rv >= APILADOS, h.piso[fv] + h.paso, np.nan),
        "poc": np.where(con, medio[poc], np.nan),
        "poc_pos": np.nan_to_num((medio[poc] - (hi + lo) / 2) / rango),
        "concentra": tot.max(1) / v1,
        "sin_terminar": abierta(alto) - abierta(bajo),
        "grandes": (h.grandes[:, 0] - h.grandes[:, 1]) / v1,
        "parte_grandes": h.grandes.sum(1) / v1,
        "cierre_pos": cierre, "open": o, "high": hi, "low": lo, "close": c,
    }
    return ventanas(pd.DataFrame(d, index=pd.DatetimeIndex(h.inicio, tz="UTC")))


def ventanas(l: pd.DataFrame) -> pd.DataFrame:
    """Lecturas que miran varias velas. Se vuelven a calcular al unir días para que la ventana no se corte."""
    delta, vol = l.delta.to_numpy(), l.volumen.to_numpy()
    maxp = l.high.shift().rolling(LARGA, min_periods=LARGA).max()
    minp = l.low.shift().rolling(LARGA, min_periods=LARGA).min()
    return l.assign(
        cvd=np.cumsum(delta),
        cvd_corta=_suma(delta, CORTA) / np.maximum(_suma(vol, CORTA), 1e-12),
        cvd_larga=_suma(delta, LARGA) / np.maximum(_suma(vol, LARGA), 1e-12),
        divergencia=((l.low < minp) & (l.delta > 0)).astype(int) - ((l.high > maxp) & (l.delta < 0)).astype(int))


def perfil(h: Huella) -> dict:
    """Perfil de volumen de todo lo que se ve: punto de control, área de valor y delta total."""
    vol = (h.compra + h.venta).sum(0)
    a, p, b = area_valor(vol)
    return {"poc": float(h.piso[p] + h.paso / 2), "valor_bajo": float(h.piso[a]), "valor_alto": float(h.piso[b] + h.paso),
            "volumen": float(vol.sum()), "delta": float(h.compra.sum() - h.venta.sum())}


# ---------------------------------------------------------------- contarlo
def numero(x: float) -> str:
    """Número corto con punto de miles, como el resto de informes."""
    a = abs(x)
    if a >= 1e6:
        return f"{x / 1e6:.1f} M"
    if a >= 1e4:
        return f"{x / 1e3:.0f} mil"
    if a >= 100:
        return f"{x:,.0f}".replace(",", " ")
    return f"{x:.2f}" if a < 10 else f"{x:.1f}"


def frases(l: pd.DataFrame, precio=lambda x: f"{x:,.2f}") -> list[str]:
    """Qué dice la última vela, de lo más llamativo a lo más general."""
    u = l.iloc[-1]
    if not u.volumen > 0:
        return ["No hubo operaciones en esta vela."]
    sube = u.close > u.open
    out = []
    if u.absorbe_ventas:
        out.append(f"Vendieron con apuro cerca del mínimo ({precio(u.low)}), pero alguien absorbió esas ventas: el precio cerró arriba.")
    if u.absorbe_compras:
        out.append(f"Compraron con apuro cerca del máximo ({precio(u.high)}), pero alguien absorbió esas compras: el precio cerró abajo.")
    if u.divergencia > 0:
        out.append("Hizo un mínimo nuevo con más compras que ventas: los vendedores perdieron fuerza en ese tramo.")
    if u.divergencia < 0:
        out.append("Hizo un máximo nuevo con más ventas que compras: los compradores perdieron fuerza en ese tramo.")
    if np.isfinite(u.zona_compra):
        out.append(f"Hay {int(u.racha_compra)} niveles seguidos donde las compras triplican a las ventas, desde {precio(u.zona_compra)}.")
    if np.isfinite(u.zona_venta):
        out.append(f"Hay {int(u.racha_venta)} niveles seguidos donde las ventas triplican a las compras, hasta {precio(u.zona_venta)}.")
    quien = "compradores" if u.delta > 0 else "vendedores"
    fuerza = "casi parejo" if abs(u.delta_rel) < 0.05 else f"mandaron los {quien}"
    cuerpo = f"En la vela {fuerza}: delta {numero(u.delta)} de {numero(u.volumen)} ({100 * u.delta_rel:+.0f} %)"
    if abs(u.delta_rel) >= 0.05 and sube != (u.delta > 0) and u.close != u.open:
        cuerpo += f", y aun así el precio {'subió' if sube else 'bajó'}"
    out.append(cuerpo + ".")
    out.append(f"El precio con más volumen fue {precio(u.poc)}.")
    if len(l) >= 4 and abs(u.cvd_larga) >= 0.03:
        out.append(f"En las últimas {min(LARGA, len(l))} velas dominan los {'compradores' if u.cvd_larga > 0 else 'vendedores'} ({100 * u.cvd_larga:+.0f} % del volumen).")
    return out
