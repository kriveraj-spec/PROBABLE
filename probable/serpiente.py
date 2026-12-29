"""Mirar el gráfico de lo grande a lo chico, como lo hace Rivera (LAB-DB2, protocolo en investigacion/LAB_DB2.md):
1. La serpiente: la tendencia en días con sus altos y bajos (giros confirmados, sin mirar el futuro).
2. A qué tramo anterior del mismo gráfico se parece lo de ahora, dentro de una tendencia igual, y qué vino después.
3. Lo corto: si las velas de 15 minutos van con lo grande o en contra (`probable.dibujante`).

Todo se mide en movimientos normales del activo y solo usa sesiones ya cerradas."""

from __future__ import annotations

from itertools import pairwise

import numpy as np
import pandas as pd

from probable import dibujante as db
from probable import ojos

GIRO = 3.0  # cuántos movimientos diarios normales hacen falta para dar por girada la serpiente
TRAMOS = 5  # últimos tramos entre giros que se miran
FIGURA = (1, 2, 3, 5, 7, 10, 15, 20, 25, 30, 40, 50, 60)  # días atrás que dibujan la figura actual
VECINOS, HUECO, MINIMO, SUAVE = 15, 10, 250, 30.0  # tramos parecidos, sesiones entre ellos, historia mínima y freno
JUNTOS, PREVIA = 5, 0.05  # activos que se mueven como uno, y empuje que se espera de un rasgo antes de ver datos
SERPIENTE = ["sentido", "tramo", "edad", *(f"t{j}" for j in range(1, TRAMOS)), *(f"e{j}" for j in range(1, TRAMOS)), "altos", "bajos", "escalera",
             "al_alto", "al_bajo", "canal", "pendiente", "figura_limpia"]
CORTO = ["acuerdo_hoy", "acuerdo_ayer", "acuerdo_semana"]


def serpiente(c: np.ndarray, s: np.ndarray, guardar: list[tuple[int, float]] | None = None) -> np.ndarray:
    """Por sesión, el estado de la serpiente con lo visto hasta ese cierre. `c`: cierres en logaritmo; `s`: movimiento
    diario normal. Un giro solo cuenta cuando el precio ya se alejó `GIRO` movimientos de ese extremo. En `guardar`, si se da, quedan los giros confirmados."""
    n = len(c)
    out = np.full((n, len(SERPIENTE) - 3), np.nan)
    giros: list[tuple[int, float]] = []  # (sesión, precio) de los extremos confirmados
    lado, ext = 0, (0, np.nan)
    alto = bajo = None
    for t in range(n):
        x, u = c[t], s[t]
        if not (np.isfinite(x) and np.isfinite(u) and u > 0):
            continue
        if lado == 0:
            alto = (t, x) if alto is None or x > alto[1] else alto
            bajo = (t, x) if bajo is None or x < bajo[1] else bajo
            if x - bajo[1] >= GIRO * u:
                lado, ext = 1, (t, x)
                giros.append(bajo)
            elif alto[1] - x >= GIRO * u:
                lado, ext = -1, (t, x)
                giros.append(alto)
            else:
                continue
        elif lado * (x - ext[1]) > 0:
            ext = (t, x)
        elif lado * (ext[1] - x) >= GIRO * u:
            giros.append(ext)
            lado, ext = -lado, (t, x)
        g = giros[-TRAMOS - 1:]
        puntos = [*g, (t, x)]
        tam = [(b[1] - a[1]) / u for a, b in pairwise(puntos)][::-1]
        dur = [np.log1p(b[0] - a[0]) for a, b in pairwise(puntos)][::-1]
        tam, dur = (z[:TRAMOS] + [0.0] * (TRAMOS - len(z)) for z in (tam, dur))
        # Los extremos se alternan: comparar uno con el de dos antes dice si la serpiente sube o baja sus altos y bajos.
        ultimos = [(b[1] - a[1]) / u for a, b in zip(g[:-2], g[2:])]
        del_otro, del_uno = (ultimos[-1] if ultimos else 0.0), (ultimos[-2] if len(ultimos) > 1 else 0.0)
        # El último giro confirmado es un bajo si ahora sube y un alto si ahora baja.
        altos, bajos = (del_uno, del_otro) if lado > 0 else (del_otro, del_uno)
        niveles = [y for _, y in g] + [x]
        out[t] = [lado, tam[0], dur[0], *tam[1:], *dur[1:], altos, bajos, np.sign(altos) + np.sign(bajos), (max(niveles) - x) / u, (x - min(niveles)) / u]
    if guardar is not None:
        guardar.extend(giros)
    return out


def ver(p: ojos.Panel, prf: np.ndarray) -> pd.DataFrame:
    """Serpiente, canal y figura al cierre de cada sesión (una fila por sesión del panel)."""
    n = len(p.fechas)
    s_dia, _, _ = ojos.escalas(p, prf)
    fin = np.where(p.completa, np.log(p.c)[np.arange(n), p.velas_dia - 1], np.nan)
    c = pd.Series(fin).ffill().to_numpy()
    s = pd.Series(s_dia[np.arange(n), p.velas_dia - 1]).ffill().rolling(20, min_periods=5).median().to_numpy()
    f = dict(zip(SERPIENTE[:-3], serpiente(c, s).T, strict=True))
    # El canal: recta por los últimos 60 cierres. Pendiente, qué tan limpia es y dónde está el precio respecto a ella.
    m = 60
    x = np.arange(m) - (m - 1) / 2
    pend, limpio, canal = (np.full(n, np.nan) for _ in range(3))
    if n >= m:
        w = np.lib.stride_tricks.sliding_window_view(c, m)
        b = ((w - w.mean(axis=1, keepdims=True)) @ x) / (x @ x)
        res = w - w.mean(axis=1, keepdims=True) - b[:, None] * x
        sd = np.maximum(res.std(axis=1), 1e-9)
        pend[m - 1:], canal[m - 1:] = b * m / (s[m - 1:] * np.sqrt(m)), res[:, -1] / sd
        limpio[m - 1:] = 1 - res.var(axis=1) / np.maximum(w.var(axis=1), 1e-12)
    f |= {"canal": canal, "pendiente": pend, "figura_limpia": limpio}
    for j in FIGURA:
        f[f"g{j}"] = np.r_[np.full(min(j, n), np.nan), c[j:] - c[:max(n - j, 0)]] / (s * np.sqrt(20))
    return pd.DataFrame({"activo": p.activo, "i": np.arange(n), **f})


COLUMNAS_FIGURA = [f"g{j}" for j in FIGURA]


def tabla(t: pd.DataFrame, paneles: list[ojos.Panel], prf: np.ndarray) -> pd.DataFrame:
    """Añade lo grande a la tabla del dibujante (solo las miradas al cierre) y si lo corto lo confirma."""
    t = t.loc[t.k == ojos.VELAS - 1].merge(pd.concat([ver(p, prf) for p in paneles], ignore_index=True), on=["activo", "i"], how="left")
    t["sin_figura"] = ~np.isfinite(t[COLUMNAS_FIGURA].to_numpy(float)).all(axis=1)
    cols = [*SERPIENTE, *COLUMNAS_FIGURA]
    t[cols] = np.clip(np.nan_to_num(t[cols].to_numpy(np.float32), nan=0.0), -10, 10)
    rumbo = np.sign(t.pendiente)
    t["acuerdo_hoy"], t["acuerdo_ayer"], t["acuerdo_semana"] = rumbo * t.ap, rumbo * t.v26, rumbo * t.d5
    return t


def _direcciones(voc: np.ndarray) -> np.ndarray:
    """Las dos maneras de empujar un dibujo: rumbo (arriba o abajo) y tamaño (grande o chico)."""
    d = np.stack([voc.mean(axis=1), np.sqrt((voc**2).mean(axis=1))])
    return (d - d.mean(axis=1, keepdims=True)) / d.std(axis=1, keepdims=True)


def empujes(x: np.ndarray, y: np.ndarray, base: np.ndarray, voc: np.ndarray, lejos: int) -> dict:
    """Aprende cuánto empuja cada rasgo del gráfico el rumbo y el tamaño, sobre lo que ya decía `base` (logaritmos).
    Los recorridos de días seguidos se solapan y los activos se mueven juntos: por eso cuentan como muchos menos casos."""
    from scipy.optimize import minimize
    mu, sd = x.mean(axis=0), np.maximum(x.std(axis=0), 1e-3)
    w, d, uno = (x - mu) / sd, _direcciones(voc), np.eye(db.DIBUJOS)[y]
    casos = len(x) / (lejos * JUNTOS)

    def error(b: np.ndarray) -> tuple[float, np.ndarray]:
        b = b.reshape(-1, 2)
        p = db._blando(base + w @ b @ d)
        e = -np.log(np.maximum(p[np.arange(len(y)), y], 1e-12)).mean()
        return casos * e + (b**2).sum() / (2 * PREVIA**2), (casos * w.T @ ((p - uno) @ d.T) / len(x) + b / PREVIA**2).ravel()
    r = minimize(error, np.zeros(2 * x.shape[1]), jac=True, method="L-BFGS-B", options={"maxiter": 60})
    return {"mu": mu, "sd": sd, "b": r.x.reshape(-1, 2)}


def empujar(m: dict, x: np.ndarray, voc: np.ndarray) -> np.ndarray:
    return (((x - m["mu"]) / m["sd"]) @ m["b"] @ _direcciones(voc)).astype(np.float32)


def mismo_grafico(t: pd.DataFrame, y: np.ndarray, dia: np.ndarray, fin: np.ndarray, donde: np.ndarray) -> np.ndarray:
    """Para las filas `donde`: qué dibujo siguió a los tramos del MISMO activo más parecidos al de ahora, con la
    tendencia para el mismo lado y ya terminados antes de hoy. Los tramos elegidos están separados: dos días seguidos
    son casi el mismo gráfico y no cuentan dos veces. Devuelve el empuje (logaritmo) de cada dibujo: cuánto más salió
    tras esos tramos que tras todos los del activo. Cero si aún no hay historia."""
    out = np.zeros((len(t), db.DIBUJOS), np.float32)
    x, uno = t[COLUMNAS_FIGURA].to_numpy(np.float32), np.eye(db.DIBUJOS)
    sentido, sirve = np.sign(t.pendiente.to_numpy()), ~t.sin_figura.to_numpy()
    for i in t.groupby("activo").indices.values():
        i = i[sirve[i]]
        i = i[np.argsort(dia[i], kind="stable")]
        cuenta = np.cumsum(uno[y[i]], axis=0)
        for q in i[donde[i]]:
            n = int(np.searchsorted(fin[i], dia[q]))  # `fin` crece con el día: estos ya se conocían enteros
            if n < MINIMO:
                continue
            igual = i[:n][sentido[i[:n]] == sentido[q]]
            orden = igual[np.argsort(((x[igual] - x[q]) ** 2).sum(axis=1), kind="stable")]
            elegidos: list[int] = []
            for j in orden:
                if all(abs(int(dia[j]) - int(dia[e])) >= HUECO for e in elegidos):
                    elegidos.append(j)
                    if len(elegidos) == VECINOS:
                        break
            todos = (cuenta[n - 1] + 1) / (n + db.DIBUJOS)
            out[q] = np.log((uno[y[elegidos]].sum(axis=0) + SUAVE * todos) / (len(elegidos) + SUAVE) / todos)
    return out
