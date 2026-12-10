"""Aprendizaje incremental de los resultados netos de largo, corto y efectivo."""

import math

import numpy as np

CLASES = ("largo", "corto", "sin_margen")
EXPERTOS = ("global", "turno", "impulso", "riesgo")


def iniciar():
    return {
        "version": 1,
        "clases": list(CLASES),
        "expertos": list(EXPERTOS),
        "vencidos": 0,
        "pesos": [0.25] * 4,
        "conteos": {k: {} for k in EXPERTOS},
    }


def pronosticar(estado, *, tarde, impulso, riesgo):
    """Solo consulta el estado. La instantánea permite calificar lo que realmente se predijo."""
    if (
        tarde not in (0, 1)
        or not math.isfinite(impulso)
        or not math.isfinite(riesgo)
        or riesgo <= 0
    ):
        raise ValueError("Contexto no válido")
    claves = [
        "todos",
        "tarde" if tarde else "manana",
        "sube" if impulso > 0 else "baja" if impulso < 0 else "plano",
        "bajo" if riesgo < 0.002 else "medio" if riesgo < 0.005 else "alto",
    ]
    distribuciones = []
    for experto, clave in zip(EXPERTOS, claves, strict=True):
        conteo = np.asarray(estado["conteos"][experto].get(clave, [0, 0, 0])) + 1
        distribuciones.append((conteo / conteo.sum()).tolist())
    return {
        "claves": claves,
        "componentes": distribuciones,
        "prob": (np.array(estado["pesos"]) @ distribuciones).tolist(),
        "vencidos": estado["vencidos"],
    }


def aprender(estado, emitido, clase):
    """Recibe la clase observada al vencimiento; actualiza usando el pronóstico archivado."""
    k = CLASES.index(clase)
    pesos = np.asarray(estado["pesos"]) * np.asarray(emitido["componentes"])[:, k]
    estado["pesos"] = (0.99 * pesos / pesos.sum() + 0.01 / len(EXPERTOS)).tolist()
    for experto, clave in zip(EXPERTOS, emitido["claves"], strict=True):
        conteos = estado["conteos"][experto].setdefault(clave, [0, 0, 0])
        conteos[k] += 1
    estado["vencidos"] += 1
