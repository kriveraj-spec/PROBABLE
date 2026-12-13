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
    if len(panel) < 40:
        raise ValueError("Se requieren al menos dos bloques de 20 sesiones")
    if panel.index.has_duplicates or not panel.index.is_monotonic_increasing:
        raise ValueError("Hace falta una observación por sesión en orden")
    controles = ("nominal", "acumulada")
    columnas = ["brier_" + c for c in ("reciente", *controles)]
    if panel.columns.has_duplicates or not set(columnas).issubset(panel):
        raise ValueError("Se requiere un Brier por modelo")
    brier = panel[columnas].to_numpy(dtype=float, na_value=np.nan)
    if not np.isfinite(brier).all() or ((brier < 0) | (brier > 1)).any():
        raise ValueError("Brier inválido")
    # Conservar el orden de suma del cálculo original (filas contiguas).
    d = np.ascontiguousarray(brier[:, :1] - brier[:, 1:])
    # Si desplazar 20 días deja una serie igual, todos sus bloques circulares
    # suman lo mismo y el remuestreo no puede estimar la incertidumbre.
    if (np.abs(d - np.roll(d, 20, axis=0)) <= np.finfo(float).eps).all(axis=0).any():
        raise ValueError("Contraste degenerado por bloques de 20 sesiones")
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
