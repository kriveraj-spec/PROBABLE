"""F2 experimental. Las columnas son sesiones y las filas son trayectorias."""

import numpy as np


def alertas(y):
    y = np.asarray(y, dtype=float)
    if y.ndim != 2 or not y.size or not np.isfinite(y).all() or ((y < 0) | (y > 1)).any():
        raise ValueError("Se necesitan trayectorias completas de fracciones")
    base = np.zeros_like(y, dtype=bool)
    nueva = base.copy()
    if y.shape[1] > 20:
        previas = np.lib.stride_tricks.sliding_window_view(y[:, :-1], 20, axis=1)
        base[:, 20:] = (2 + previas.sum(axis=-1)) / 40 >= 0.15
        nueva[:, 20:] = base[:, 20:] & (previas[:, :, -7:].mean(axis=-1) >= 0.15)
    return base, nueva


def comparar(base, nueva, mascara):
    delta = (base[:, mascara].astype(float) - nueva[:, mascara]).mean(axis=1)
    margen = 3 * delta.std(ddof=1) / np.sqrt(len(delta))
    return {
        "f1": base[:, mascara].mean(),
        "f2": nueva[:, mascara].mean(),
        "reduccion": delta.mean(),
        "inferior": delta.mean() - margen,
        "superior": delta.mean() + margen,
    }


def estres():
    rng = np.random.default_rng(122026)
    resultado = {}
    for nombre, tasa in [("estable", 0.1), ("moderado", 0.25), ("fuerte", 0.4), ("recaida", 0.4)]:
        tasas = np.full(120, 0.1)
        tasas[60:90] = tasa
        if nombre == "recaida":
            tasas[72:79] = 0.1
        latente = rng.beta(tasas * 5, (1 - tasas) * 5, size=(2000, 120))
        a, b = alertas(rng.binomial(18, latente) / 18)
        if nombre == "estable":
            resultado[nombre] = {
                "control": comparar(a, b, slice(60, None)),
                "pasa": bool(b.sum() <= a.sum()),
            }
            continue
        riesgo = comparar(a, b, tasas > 0.1)
        recuperacion = comparar(a, b, slice(90, None))
        resultado[nombre] = {
            "deteccion": riesgo,
            "recuperacion": recuperacion,
            "pasa": bool(riesgo["superior"] <= 0.03 and recuperacion["inferior"] > 0.05),
        }
    return resultado
