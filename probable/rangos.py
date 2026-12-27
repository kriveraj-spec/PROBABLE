"""Cuánto se puede mover cada activo en 1, 2 y 5 sesiones, para los 79 que PROBABLE mira (LAB-RG1).

Los 8 fondos con pronóstico propio (`probable.pronostico`) usan el VIX. Para el resto basta algo que sirva con cualquier
activo: su volatilidad de estos días, y cuántas veces esa volatilidad se movió antes, según sus propios errores pasados.
Es rango, no dirección. Funciones puras: entran cierres diarios (fechas × activos)."""

from __future__ import annotations

import numpy as np
import pandas as pd

PLAZOS = (1, 2, 5)
COLAS = (0.05, 0.95)
MEMORIA, MINIMO = 750, 250  # resultados ya cerrados con que se calibra
VERSIONES = {f"vida {v}, {q}": (v, q) for v in (10, 20, 40) for q in ("propio", "de todos", "mitad y mitad")}


def escala(c: pd.DataFrame, vida: int) -> pd.DataFrame:
    """Volatilidad diaria con lo último pesando más."""
    r = c.pct_change(fill_method=None)
    return np.sqrt((r**2).ewm(halflife=vida, min_periods=60).mean()).replace(0, np.nan)


def resultado(c: pd.DataFrame, h: int) -> pd.DataFrame:
    """Lo que pasó después: del cierre de hoy al de h sesiones más tarde."""
    return c.shift(-h) / c - 1


def bandas(c: pd.DataFrame, h: int, vida: int, modo: str) -> dict[float, pd.DataFrame]:
    """Límites de cada día con lo que ya se sabía a ese cierre: los errores usados terminaron ese día o antes."""
    s = escala(c, vida)
    z = (resultado(c, h) / s).shift(h)
    out = {}
    for q in COLAS:
        propio = z.rolling(MEMORIA, min_periods=MINIMO).quantile(q)
        todos = pd.DataFrame(np.repeat(propio.median(axis=1).to_numpy()[:, None], c.shape[1], axis=1), c.index, c.columns)
        k = {"propio": propio, "de todos": todos.where(propio.notna()), "mitad y mitad": (propio + todos) / 2}[modo]
        out[q] = k * s
    return out


def bandas_fijas(c: pd.DataFrame, h: int) -> dict[float, pd.DataFrame]:
    """Vara simple: lo que se movió antes, sin mirar si hoy está nervioso o tranquilo."""
    r = resultado(c, h).shift(h)
    return {q: r.rolling(MEMORIA, min_periods=MINIMO).quantile(q) for q in COLAS}


def perdida(r: pd.DataFrame, b: dict[float, pd.DataFrame]) -> pd.DataFrame:
    """Puntaje de los dos límites (menor es mejor): castiga fallar y también exagerar."""
    return sum(np.maximum(q * (r - b[q]), (q - 1) * (r - b[q])) for q in COLAS)


def cubre(r: pd.DataFrame, b: dict[float, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    hay = r.notna() & b[COLAS[0]].notna()
    bajo, alto = (r < b[COLAS[0]]).where(hay), (r > b[COLAS[1]]).where(hay)
    return {"bajo": bajo.astype(float), "alto": alto.astype(float), "dentro": (1 - bajo.astype(float) - alto.astype(float))}


def hoy(c: pd.DataFrame, version: str, sirven: dict[str, list[int]]) -> list[dict]:
    """Rango desde el último cierre de cada activo, solo en los plazos que pasaron su prueba."""
    out = []
    for h in PLAZOS:
        b = bandas(c, h, *VERSIONES[version])
        for a in c.columns:
            lo, hi = float(b[COLAS[0]][a].iloc[-1]), float(b[COLAS[1]][a].iloc[-1])
            if h in sirven.get(a, []) and np.isfinite([lo, hi, c[a].iloc[-1]]).all():
                out.append({"fecha": str(c.index[-1]), "activo": a, "h": h, "cierre": round(float(c[a].iloc[-1]), 4),
                            "p05": round(lo, 5), "p95": round(hi, 5), "version": version})
    return out


def calificar(filas: list[dict], c: pd.DataFrame) -> int:
    """Compara cada rango vencido con lo que pasó. `cierre` se vuelve a tomar de la misma serie: un dividendo o una
    división de acciones no cuenta como movimiento."""
    pos, n = {str(d): i for i, d in enumerate(c.index)}, 0
    for f in filas:
        i = pos.get(f["fecha"])
        if "r" in f or i is None or i + f["h"] >= len(c) or f["activo"] not in c:
            continue
        r = float(c[f["activo"]].iloc[i + f["h"]] / c[f["activo"]].iloc[i] - 1)
        if np.isfinite(r):
            f["r"], f["dentro"] = round(r, 5), int(f["p05"] <= r <= f["p95"])
            n += 1
    return n
