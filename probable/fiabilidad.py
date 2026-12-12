"""Fiabilidad F1. Cada elemento es la fracción de fallos de una sesión ya cerrada."""

import numpy as np
import pandas as pd


def pronosticar(historial):
    y = np.asarray(historial, dtype=float)
    if y.ndim != 1 or not np.isfinite(y).all() or ((y < 0) | (y > 1)).any():
        raise ValueError("Fracciones inválidas")
    n = len(y)
    reciente = (2 + y[-20:].sum()) / (20 + min(n, 20))
    return {
        "nominal": 0.1,
        "acumulada": (2 + y.sum()) / (20 + n),
        "reciente": reciente,
        "cautela": bool(n >= 20 and reciente >= 0.15),
    }


def retrospectiva(y):
    if y.empty or y.index.has_duplicates or not y.index.is_monotonic_increasing or y.isna().any():
        raise ValueError("Hace falta una observación por sesión en orden")
    valores = y.to_numpy(dtype=float)
    pronosticar(valores)
    panel = pd.DataFrame([pronosticar(valores[:i]) for i in range(len(y))], index=y.index)
    panel["fallos"] = y
    for modelo in ("nominal", "acumulada", "reciente"):
        p = panel[modelo]
        panel["brier_" + modelo] = y * (1 - p) ** 2 + (1 - y) * p**2
    return panel


def contrastes(panel):
    if len(panel) < 20:
        raise ValueError("Menos de un bloque")
    controles = ("nominal", "acumulada")
    d = np.column_stack([panel.brier_reciente - panel["brier_" + c] for c in controles])
    n = len(d)
    rng = np.random.default_rng(106)
    conteo = np.zeros(2)
    for _ in range(40):
        inicio = rng.integers(n, size=(100, (n + 19) // 20, 1))
        indices = (inicio + np.arange(20)).reshape(100, -1)[:, :n] % n
        conteo += ((d[indices].mean(axis=1) - d.mean(axis=0)) <= d.mean(axis=0)).sum(axis=0)
    p = (conteo + 1) / 4001
    orden = np.argsort(p)
    holm = np.empty_like(p)
    holm[orden] = np.maximum.accumulate(np.minimum(1, p[orden] * [2, 1]))
    return {
        c: {"delta": d[:, i].mean(), "p": p[i], "holm": holm[i]} for i, c in enumerate(controles)
    }


def estres():
    """500 trayectorias por escenario, con 18 ventanas correlacionadas dentro del día."""
    rng = np.random.default_rng(20261212)
    salida = {}
    for nombre, elevado in [("estable", False), ("cambio", True)]:
        tasas = np.full((500, 120), 0.1)
        if elevado:
            tasas[:, 60:90] = 0.4
        latente = rng.beta(tasas * 5, (1 - tasas) * 5)
        observados = rng.binomial(18, latente) / 18
        alertas = np.array(
            [[pronosticar(fila[:i])["cautela"] for i in range(60, 120)] for fila in observados]
        )
        salida[nombre] = {
            "trayectorias": len(alertas),
            "alertas_dias_61_90": alertas[:, :30].mean(),
            "alertas_dias_91_120": alertas[:, 30:].mean(),
        }
    return salida
