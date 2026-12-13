"""Ensayo aislado de recuperación con pausas de duración variable."""

import argparse
import json
from pathlib import Path

import numpy as np

from herramientas.auditar_lab1 import RAIZ, guardar, sha
from probable.diario_experimentos import registrar
from probable.recuperacion import alertas, comparar


def confirmar(y):
    base, _ = alertas(y)
    nueva = base.copy()
    if y.shape[1] > 20:
        previas = np.lib.stride_tricks.sliding_window_view(y[:, :-1], 12, axis=1)
        nueva[:, 20:] &= previas[:, 8:].mean(axis=-1) >= 0.125
    return base, nueva


def contraste(a, b, mask):
    # Cada trayectoria pesa igual, incluso con menos días de estrés.
    if mask.ndim == 1:
        return comparar(a, b, mask)
    n = mask.sum(axis=1)
    if not (n > 0).all():
        raise ValueError("Falta exposición al estrés")
    x = (a & mask).sum(axis=1) / n
    y = (b & mask).sum(axis=1) / n
    d = x - y
    margen = 3 * d.std(ddof=1) / np.sqrt(len(d))
    return {
        "f1": x.mean(),
        "f3": y.mean(),
        "reduccion": d.mean(),
        "superior": d.mean() + margen,
        "inferior": d.mean() - margen,
    }


def simular():
    rng = np.random.default_rng(345712)
    resultado = {}
    for escenario, tasa in [
        ("estable", 0.1),
        ("moderado", 0.25),
        ("fuerte", 0.4),
        ("recaida", 0.4),
    ]:
        tasas = np.full((3000, 120), 0.1)
        tasas[:, 60:90] = tasa
        if escenario == "recaida":
            pausa = rng.integers(2, 13, size=(3000, 1))
            tasas[:, 70:82] = np.where(np.arange(12) < pausa, 0.1, tasa)
        q = rng.beta(tasas * 5, (1 - tasas) * 5)
        a, b = confirmar(rng.binomial(18, q) / 18)
        if escenario == "estable":
            resultado[escenario] = {
                "f1": a[:, 60:].mean(),
                "f3": b[:, 60:].mean(),
                "pasa": bool((b <= a).all()),
            }
            continue
        riesgo = contraste(a, b, tasas > 0.1)
        rec = contraste(a, b, np.arange(120) >= 90)
        rec["f3"] = rec.pop("f2")
        resultado[escenario] = {
            "deteccion": riesgo,
            "recuperacion": rec,
            "pasa": bool(riesgo["superior"] <= 0.03 and rec["inferior"] > 0.05),
        }
    return {
        "escenarios": resultado,
        "conclusion": "requiere réplica"
        if all(x["pasa"] for x in resultado.values())
        else "descartar F3",
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--salida", type=Path)
    args = p.parse_args()
    with registrar(RAIZ / "salidas/auditoria.sqlite", {"id": "F3"}) as intento:
        protocolo = {
            "id": "F3",
            "semilla": 345712,
            "numpy": np.__version__,
            "fuentes": {
                s: sha(RAIZ / s)
                for s in [
                    "investigacion/Recuperacion_F3.md",
                    "herramientas/confirmacion_f3.py",
                    "probable/recuperacion.py",
                ]
            },
        }
        intento.fijar(protocolo)
        r = simular()
        print(intento.terminar(r), json.dumps(r, ensure_ascii=False))
        if args.salida:
            guardar(args.salida, {"protocolo": protocolo, "resultado": r})
