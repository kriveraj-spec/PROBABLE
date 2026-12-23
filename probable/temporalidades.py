"""Revisión de todas las temporalidades antes de comprar o vender (LAB-CM2, pedido de Rivera del 23-dic-2026).

De lo grande a lo chico: mes, semana, día, 4 h, 1 h, 15 min y 5 min. En cada una: tendencia (solo con velas cerradas),
máximo y mínimo recientes y dónde está el precio entre los dos. Además, el máximo y el mínimo de hoy.

Funciones puras y reutilizables: `calcular` da las matrices, `revisar` responde si conviene comprar (1) o vender (−1) y
por qué, `ficha` lo cuenta para un activo. No manda órdenes."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from probable.intradia import ZONA

# nombre: (velas de 5 min que la forman, velas que definen el máximo y mínimo recientes)
CORTAS = {"4 h": (48, 10), "1 h": (12, 7), "15 min": (3, 26), "5 min": (1, 24)}
LARGAS = {"mes": 12, "semana": 20, "día": 20}
NOMBRES = (*LARGAS, *CORTAS)
MEDIA = 10  # tendencia: el cierre y su media de 10 velas van para el mismo lado
A_FAVOR = 4  # de 7: mayoría
BORDE, PEGADAS = 0.10, 3  # «pegado»: a menos de 10 % del recorrido, sin romperlo, en 3 o más de las 8 miradas


@dataclass
class Temporalidades:
    """Matrices por temporalidad (+ «hoy»), tiempo × activo. La fila t solo usa velas ya cerradas en t."""

    tendencia: dict[str, np.ndarray]
    maximo: dict[str, np.ndarray]
    minimo: dict[str, np.ndarray]
    cierre: np.ndarray
    rompe: np.ndarray  # +1 si la última vela cerró sobre el máximo previo de hoy; −1 bajo el mínimo


def _tendencia(c: pd.DataFrame) -> np.ndarray:
    m = c.rolling(MEDIA).mean()
    s = np.where((c > m) & (m > m.shift(1)), 1.0, np.where((c < m) & (m < m.shift(1)), -1.0, 0.0))
    return np.where(m.shift(1).notna(), s, np.nan)


def _hasta(filas: np.ndarray, i: np.ndarray) -> np.ndarray:
    """filas[i] donde i ≥ 0; NaN donde aún no hay vela cerrada."""
    return np.where((i >= 0)[:, None], filas[np.maximum(i, 0)], np.nan)


def calcular(cierres: pd.DatetimeIndex, dia: np.ndarray, k: np.ndarray, faltan: np.ndarray, h: np.ndarray, lo: np.ndarray,
             c: np.ndarray, diarias: pd.DataFrame, activos: tuple[str, ...]) -> Temporalidades:
    """h, lo, c: velas de 5 min (tiempo × activo). diarias: symbol, fecha (date), high, low, close; de cada sesión solo se
    usan las barras de fechas anteriores."""
    T, A = c.shape
    ten, mx, mn = {}, {}, {}
    hoy_h, hoy_l = np.empty((T, A)), np.empty((T, A))
    rompe = np.zeros((T, A))
    for d in np.unique(dia):
        f = np.flatnonzero(dia == d)
        hoy_h[f], hoy_l[f] = np.fmax.accumulate(h[f], axis=0), np.fmin.accumulate(lo[f], axis=0)
        rompe[f[1:]] = np.where(c[f[1:]] > hoy_h[f[:-1]], 1.0, np.where(c[f[1:]] < hoy_l[f[:-1]], -1.0, 0.0))
    # --- cortas: grupos de velas de 5 min dentro de cada sesión
    for n, (m, ventana) in CORTAS.items():
        cierra = ((k + 1) % m == 0) | (faltan == 0)
        g = np.cumsum(np.r_[0, cierra[:-1]])  # número de la vela grande a la que pertenece cada vela de 5 min
        gr = pd.Series(g)
        gh, gl = pd.DataFrame(h).groupby(gr).max(), pd.DataFrame(lo).groupby(gr).min()
        gc = pd.DataFrame(c).groupby(gr).last()
        ult = g - (~cierra)  # última vela grande cerrada en t
        ten[n] = _hasta(_tendencia(gc), ult)
        # extremos: las `ventana` velas cerradas más lo que va de la que está en curso
        parcial_h, parcial_l = pd.DataFrame(h).groupby(gr).cummax().to_numpy(), pd.DataFrame(lo).groupby(gr).cummin().to_numpy()
        mx[n] = np.fmax(_hasta(gh.rolling(ventana).max().to_numpy(), ult), parcial_h)
        mn[n] = np.fmin(_hasta(gl.rolling(ventana).min().to_numpy(), ult), parcial_l)
        falta = ~np.isfinite(_hasta(gh.rolling(ventana).max().to_numpy(), ult))
        mx[n][falta] = mn[n][falta] = np.nan
    # --- largas: con barras diarias de sesiones anteriores
    x = diarias.assign(fecha=pd.to_datetime(diarias.fecha))
    H, L, C = (x.pivot(index="fecha", columns="symbol", values=v).reindex(columns=activos).sort_index() for v in ("high", "low", "close"))
    fechas = pd.DatetimeIndex([cierres[np.flatnonzero(dia == d)[0]].tz_convert(ZONA).tz_localize(None).normalize() for d in np.unique(dia)])
    for n, ventana in LARGAS.items():
        if n == "día":
            clave, propia = H.index, fechas
        else:
            p = "W" if n == "semana" else "M"
            clave, propia = H.index.to_period(p), fechas.to_period(p)
        gh, gl, gc = H.groupby(clave).max(), L.groupby(clave).min(), C.groupby(clave).last()
        i = np.asarray(gh.index.searchsorted(propia, side="left")) - 1  # último periodo terminado antes del de esta sesión
        dt = _hasta(_tendencia(gc), i)
        dh, dl = _hasta(gh.rolling(ventana).max().to_numpy(), i), _hasta(gl.rolling(ventana).min().to_numpy(), i)
        if n != "día":  # lo que va de la semana o del mes, hasta ayer
            for j, (f, q) in enumerate(zip(fechas, propia, strict=True)):
                en_curso = (clave == q) & (H.index < f)
                if en_curso.any():
                    dh[j] = np.where(np.isfinite(dh[j]), np.fmax(dh[j], H[en_curso].max().to_numpy()), np.nan)
                    dl[j] = np.where(np.isfinite(dl[j]), np.fmin(dl[j], L[en_curso].min().to_numpy()), np.nan)
        orden = np.searchsorted(np.unique(dia), dia)
        ten[n] = dt[orden]
        mx[n], mn[n] = np.maximum(dh[orden], hoy_h), np.minimum(dl[orden], hoy_l)
    mx["hoy"], mn["hoy"] = hoy_h, hoy_l
    return Temporalidades(ten, mx, mn, c, rompe)


def posicion(tf: Temporalidades, n: str, t: int, a: int) -> float:
    """0 = en el mínimo reciente de esa temporalidad, 1 = en el máximo."""
    hi, lo = tf.maximo[n][t, a], tf.minimo[n][t, a]
    return float((tf.cierre[t, a] - lo) / (hi - lo)) if hi > lo else float("nan")


def revisar(tf: Temporalidades | None, t: int, a: int, d: int) -> dict:
    """¿Las temporalidades aprueban comprar (d=1) o vender en corto (d=−1)? Regla fija: mayoría a favor (4 de 7) y no
    perseguir el precio pegado a un extremo que no ha roto."""
    if tf is None or not all(np.isfinite(tf.tendencia[n][t, a]) and np.isfinite(tf.maximo[n][t, a]) for n in NOMBRES):
        return {"aprueba": False, "a_favor": None, "texto": "sin historia suficiente para revisar todas las temporalidades"}
    favor = [n for n in NOMBRES if tf.tendencia[n][t, a] == d]
    contra = [n for n in NOMBRES if tf.tendencia[n][t, a] == -d]
    pegado = []
    if tf.rompe[t, a] != d:
        for n in (*NOMBRES, "hoy"):
            q = posicion(tf, n, t, a)
            if (q >= 1 - BORDE) if d > 0 else (q <= BORDE):
                pegado.append(n)
    hoy, extremo = posicion(tf, "hoy", t, a), "máximo" if d > 0 else "mínimo"
    texto = f"{len(favor)} de 7 temporalidades a favor ({', '.join(favor) or 'ninguna'})"
    if contra:
        texto += f", en contra {', '.join(contra)}"
    if np.isfinite(hoy):
        texto += f"; está al {100 * hoy:.0f} % entre el mínimo {tf.minimo['hoy'][t, a]:.2f} y el máximo {tf.maximo['hoy'][t, a]:.2f} de hoy"
    if len(pegado) >= PEGADAS:
        texto += f"; ojo: {'compra' if d > 0 else 'vende'} pegado al {extremo} de {', '.join(pegado)} sin romperlo"
    return {"aprueba": len(favor) >= A_FAVOR and len(pegado) < PEGADAS, "a_favor": len(favor), "en_contra": len(contra),
            "pegado": pegado, "texto": texto}


def ficha(tf: Temporalidades, t: int, a: int) -> dict:
    """Todo lo que se ve de un activo, para contarlo o para que otro programa lo use."""
    p = {1.0: "sube", -1.0: "baja", 0.0: "lateral"}

    def num(v: float, n: int = 2) -> float | None:
        return round(float(v), n) if np.isfinite(v) else None
    return {"precio": num(tf.cierre[t, a]),
            "temporalidades": {n: {"tendencia": p.get(float(tf.tendencia[n][t, a]), "sin datos") if n != "hoy" else None,
                                   "maximo": num(tf.maximo[n][t, a]), "minimo": num(tf.minimo[n][t, a]),
                                   "posicion": num(posicion(tf, n, t, a))} for n in (*NOMBRES, "hoy")},
            "comprar": revisar(tf, t, a, 1), "vender": revisar(tf, t, a, -1)}


def analizar(diarias: pd.DataFrame, momento: pd.Timestamp, sentido: int | None = None, velas: pd.DataFrame | None = None) -> dict:
    """La misma revisión para UN activo y un momento, a partir de sus tablas.

    diarias: fecha, high, low, close. velas (opcional): timestamp (inicio), open, high, low, close de 5 min de la sesión
    regular, con al menos 10 sesiones. Solo se usa lo cerrado en `momento`: una barra diaria cuenta desde las 16:00 de
    Nueva York de su fecha y la semana o el mes, cuando terminan (sus máximos y mínimos en curso sí se miran).

    Devuelve {precio, plazos: {plazo: {tendencia, maximo, minimo, posicion, a_maximo_pct, a_minimo_pct}}, y si se da
    `sentido` (1 compra, −1 venta): resumen («a favor», «en contra» o «mixto»), a_favor, en_contra, sin_datos}."""
    t = pd.Timestamp(momento).tz_convert(ZONA)
    x = diarias.assign(fecha=pd.to_datetime(diarias.fecha)).sort_values("fecha").set_index("fecha")
    hoy = t.tz_localize(None).normalize()
    x = x.loc[(x.index < hoy) | ((x.index == hoy) & (t.hour >= 16))]
    v = None
    if velas is not None and len(velas):
        v = velas.assign(ini=pd.to_datetime(velas.timestamp, utc=True).dt.tz_convert(ZONA)).sort_values("ini")
        v = v.loc[v.ini + pd.Timedelta(minutes=5) <= t]
        v = v.assign(dia=v.ini.dt.normalize().dt.tz_localize(None), k=(v.ini.dt.hour * 60 + v.ini.dt.minute - 570) // 5)
        v = v.loc[(v.k >= 0) & (v.k < 78)]
    de_hoy = v.loc[v.dia == hoy] if v is not None else pd.DataFrame(columns=["high", "low"])
    if not len(x) and (v is None or not len(v)):
        raise ValueError("no hay velas cerradas en ese momento")
    precio = float(v.close.iloc[-1] if v is not None and len(v) and v.dia.iloc[-1] >= x.index.max() and len(de_hoy) else x.close.iloc[-1])
    plazos = {}

    def anota(n: str, cerradas: pd.DataFrame, curso: list[pd.DataFrame], ventana: int) -> None:
        d = _tendencia(cerradas[["close"]])[-1, 0] if len(cerradas) else np.nan
        partes = [q for q in (cerradas.iloc[-ventana:], *curso) if len(q)]
        hi, lo = (max(q.high.max() for q in partes), min(q.low.min() for q in partes)) if len(cerradas) >= ventana else (np.nan, np.nan)
        plazos[n] = {"tendencia": None if np.isnan(d) else int(d), "maximo": float(hi), "minimo": float(lo),
                     "posicion": float((precio - lo) / (hi - lo)) if hi > lo else float("nan"),
                     "a_maximo_pct": float(100 * (hi / precio - 1)), "a_minimo_pct": float(100 * (lo / precio - 1))}
    for n, ventana in LARGAS.items():
        if n == "día":
            anota(n, x, [de_hoy], ventana)
            continue
        p = "W" if n == "semana" else "M"
        q, actual = x.index.to_period(p), hoy.to_period(p)
        g = x.groupby(q).agg(high=("high", "max"), low=("low", "min"), close=("close", "last"))
        anota(n, g.loc[g.index < actual], [x.loc[q == actual], de_hoy], ventana)
    if v is not None and len(v):
        for n, (m, ventana) in CORTAS.items():
            g = v.groupby(["dia", v.k // m]).agg(high=("high", "max"), low=("low", "min"), close=("close", "last"))
            u_dia, u_k = v.dia.iloc[-1], int(v.k.iloc[-1])
            abierta = (u_k + 1) % m != 0 and u_k != 77 and u_dia == hoy
            anota(n, g.iloc[:-1] if abierta else g, [g.iloc[-1:]] if abierta else [], ventana)
        if len(de_hoy):
            hi, lo = float(de_hoy.high.max()), float(de_hoy.low.min())
            plazos["hoy"] = {"tendencia": None, "maximo": hi, "minimo": lo, "posicion": (precio - lo) / (hi - lo) if hi > lo else float("nan"),
                             "a_maximo_pct": 100 * (hi / precio - 1), "a_minimo_pct": 100 * (lo / precio - 1)}
    out: dict = {"precio": precio, "plazos": plazos}
    if sentido:
        con = [n for n in plazos if n != "hoy"]
        favor = [n for n in con if plazos[n]["tendencia"] == sentido]
        contra = [n for n in con if plazos[n]["tendencia"] == -sentido]
        out |= {"a_favor": favor, "en_contra": contra, "sin_datos": [n for n in con if plazos[n]["tendencia"] is None],
                "resumen": "a favor" if len(favor) > len(con) / 2 else "en contra" if len(contra) > len(con) / 2 else "mixto"}
    return out
