"""Predicción a dos horas en sombra. Aprende de señales archivadas y sesiones vencidas, sin mandar órdenes."""

from __future__ import annotations

import math

import numpy as np

VERSION = "tendencia-comparada-v1"
PESOS = {"neutral": 1.0, "base": 1.0, "grafico": 1.0, "v1": 1/3, "v2": 1/3, "v3": 1/3}
RASGOS = ("pendiente", "media50", "ap", "dvwap", "d_impulso5", "flujo")
MIN_SESIONES = 40


def regimen(rasgos: dict) -> int:
    """Una sola señal conjunta de precio y gráfico. Flujo e impulso diario pueden vetarla."""
    x = np.array([rasgos.get(k, np.nan) for k in RASGOS], float)
    if not np.isfinite(x).all():
        return 0
    if (x[:4] > 0).all() and (x[4:] >= 0).all():
        return 1
    if (x[:4] < 0).all() and (x[4:] <= 0).all():
        return -1
    return 0


def _diarias(filas: list[dict], valores: np.ndarray) -> np.ndarray:
    """Promedio dentro de cada sesión. Los activos y las franjas no multiplican la evidencia."""
    _, idx, n = np.unique([f["fecha"] for f in filas], return_inverse=True, return_counts=True)
    totales = np.zeros((len(n), valores.shape[1]))
    np.add.at(totales, idx, valores)
    return totales / n[:, None]


def _errores(historia: list[dict]) -> dict[str, float]:
    if not historia:
        return {}
    ps = np.array([[*[f["modelos"][k] for k in PESOS], f["sin_grafico"], f["p"]] for f in historia])
    y = np.array([f["r"] > 0 for f in historia])
    brier = _diarias(historia, (ps - y[:, None]) ** 2)
    return dict(zip([*PESOS, "sin_grafico", "integrada"], map(float, brier.mean(0)), strict=True))


def _mezcla(modelos: dict, errores: dict, sesiones: int, grafico: bool) -> tuple[float, dict]:
    claves = [k for k in PESOS if grafico or k != "grafico"]
    # Restar el máximo mantiene el mismo cociente aunque el historial sea largo.
    logw = np.array([math.log(PESOS[k]) - 2 * sesiones * errores.get(k, 0) for k in claves])
    w = np.exp(logw - logw.max())
    w /= w.sum()
    p = float(w @ [modelos[k] for k in claves])
    return min(1.0, max(0.0, p)), dict(zip(claves, map(float, w), strict=True))


def _tasa(filas: list[dict], previa: float, n: int) -> float:
    if not filas:
        return previa
    dias = _diarias(filas, np.array([[float(f["r"] > 0)] for f in filas]))
    return float((dias.sum() + n * previa) / (len(dias) + n))


def predecir(rasgos: dict, cerebros: dict, historia: list[dict], costo: float,
             riesgo: bool, vetos: list[str]) -> dict:
    """El llamador limita historia al activo y sesiones anteriores. La predicción sobrevive a los vetos."""
    if not math.isfinite(costo) or not 0 <= costo < 1:
        raise ValueError("Costo inválido")
    if any(not 0 <= cerebros.get(k, math.nan) <= 1 for k in ("v1", "v2", "v3")):
        raise ValueError("Faltan probabilidades comparables")
    signo = regimen(rasgos)
    pares = [f for f in historia if f["regimen"] == signo]
    base = _tasa(historia, 0.5, 2)
    grafico = _tasa(pares, base, 10)
    modelos = {"neutral": 0.5, "base": base, "grafico": grafico,
               **{k: float(cerebros[k]) for k in ("v1", "v2", "v3")}}
    sesiones = len({f["fecha"] for f in historia})
    errores = _errores(historia)
    p, pesos = _mezcla(modelos, errores, sesiones, True)
    sin, _ = _mezcla(modelos, errores, sesiones, False)
    frenos = list(vetos)
    if not riesgo:
        frenos.append("Sin rango vigente de la misma vela")
    if not signo:
        frenos.append("Tendencia mixta o incompleta")
    elif (p - 0.5) * signo <= 0:
        frenos.append("Probabilidad y gráfico discrepan")
    if not errores or any(errores["integrada"] >= errores[k] for k in ("neutral", "base", "sin_grafico")):
        frenos.append("El Brier previo no supera los tres controles")
    ejec = [f for f in pares if f["ejecutable"] is not None and math.isfinite(f["ejecutable"])]
    neto, limite = None, None
    n = 0
    if ejec and signo:
        dias = _diarias(ejec, np.array([[signo * f["ejecutable"]] for f in ejec]))[:, 0]
        n = len(dias)
        neto = float(dias.mean() - costo)
        if n >= MIN_SESIONES:
            limite = float(neto - 2 * dias.std(ddof=1) / np.sqrt(n))
    if limite is None:
        frenos.append(f"Historia ejecutable insuficiente ({n}/{MIN_SESIONES} sesiones)")
    elif limite <= 0:
        frenos.append("Margen insuficiente tras demora, incertidumbre y costo")
    return {"version": VERSION, "p": p, "sin_grafico": sin, "base": base, "grafico": grafico,
            "modelos": modelos, "pesos": pesos, "regimen": signo, "dir": 0 if frenos else signo,
            "sesiones": sesiones, "sesiones_regimen": n, "frenos": frenos, "brier_previo": errores,
            "neto_pb": None if neto is None else neto * 1e4,
            "limite_pb": None if limite is None else limite * 1e4}


def resumen(historia: list[dict]) -> dict:
    """Mismas filas para todos los pronósticos y mismo subconjunto ejecutable para todas las políticas."""
    if not historia:
        return {}
    e = [f for f in historia if f["ejecutable"] is not None and math.isfinite(f["ejecutable"])]
    informe = {"maduras": len(historia), "sesiones": len({f["fecha"] for f in historia}),
               "brier": _errores(historia), "ejecutables": len(e)}
    if not e:
        return informe
    r = np.array([f["ejecutable"] for f in e])
    c = np.array([f["costo"] for f in e])
    d = np.array([f["dir"] for f in e])
    g = np.array([f["regimen"] for f in e])
    bruta = g * r - abs(g) * c
    politicas = {"esperar": np.zeros(len(e)), "sube": r - c, "grafico": bruta,
                 "integrada": d * r - abs(d) * c, "doble": d * r - 2 * abs(d) * c}
    promedios = _diarias(e, np.column_stack(list(politicas.values()))).mean(0) * 1e4
    informe.update(neto_pb=dict(zip(politicas, map(float, promedios), strict=True)),
                   entradas=int((d != 0).sum()), perdidas_evitadas=int(((d == 0) & (bruta < 0)).sum()),
                   ganancias_omitidas=int(((d == 0) & (bruta > 0)).sum()))
    return informe
