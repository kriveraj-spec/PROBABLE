"""Estrés sintético de la predicción a 2 h. Imprime JSON sin consultar precios ni guardar estado.

Uso: python -m herramientas.estres_tendencia_comparada
"""

from __future__ import annotations

import json
from random import Random
from statistics import fmean

import pandas as pd

from probable.tendencia_comparada import predecir

SEMILLA = 197
SESIONES = 160
COSTO = 0.00025
CASOS = ("persistencia", "inversion", "ruido", "cola")
RASGOS = ("pendiente", "media50", "ap", "dvwap", "d_impulso5", "flujo")


def serie(caso: str):
    """Reutiliza los sorteos de contexto entre escenarios. Las fechas son etiquetas ficticias."""
    if caso not in CASOS:
        raise ValueError(f"Escenario desconocido: {caso}")
    rng = Random(SEMILLA)
    cola = set(rng.sample(range(SESIONES), SESIONES // 10))
    for i, dia in enumerate(pd.bdate_range("2023-01-03", periods=SESIONES)):
        signo = rng.choice((-1, 1))
        sigue = rng.random() < 0.80
        ruido = rng.choice((-1, 1))
        r = signo * (0.005 if sigue else -0.005)
        if caso == "inversion" and i >= SESIONES // 2:
            r = -r
        elif caso == "ruido":
            r = ruido * 0.005
        elif caso == "cola":
            r = signo * (-0.030 if i in cola else 0.002)
        yield dia.date().isoformat(), signo, r


def recorrer(caso: str) -> list[dict]:
    """Una decisión por sesión. El retorno se revela tras predecir y antes del próximo día."""
    historia = []
    for fecha, signo, r in serie(caso):
        rasgos = dict.fromkeys(RASGOS, float(signo))
        cerebros = {"v1": 0.5 + 0.15 * signo, "v2": 0.5, "v3": 0.5}
        voto = predecir(rasgos, cerebros, historia, COSTO, True, [])
        historia.append(voto | {"fecha": fecha, "r": r, "ejecutable": r, "costo": COSTO})
    return historia


def resumen(filas: list[dict]) -> dict:
    """El Brier incluye esperas. Las dos tarifas se aplican a las mismas entradas guardadas."""
    entradas = [f for f in filas if f["dir"]]
    inclinadas = [f for f in filas if f["p"] != 0.5]
    n = len(filas)

    def neto(multiplo: int) -> float:
        suma = sum(f["dir"] * f["ejecutable"] - multiplo * f["costo"] for f in entradas)
        return round(1e4 * suma / n, 6)

    def brier(clave: str) -> float:
        return round(fmean((f[clave] - int(f["r"] > 0)) ** 2 for f in filas), 8)

    return {
        "oportunidades": n,
        "brier": brier("p"),
        "brier_base": brier("base"),
        "brier_sin_grafico": brier("sin_grafico"),
        "brier_grafico": brier("grafico"),
        "brier_neutral": 0.25,
        "inclinaciones": len(inclinadas),
        "acierto_inclinacion": (
            fmean(int((f["p"] - 0.5) * f["r"] > 0) for f in inclinadas) if inclinadas else None
        ),
        "entradas": len(entradas),
        "cobertura": len(entradas) / n,
        "acierto_entradas": fmean(int(f["dir"] * f["r"] > 0) for f in entradas) if entradas else None,
        "neto_pb_por_oportunidad": neto(1),
        "neto_doble_costo_pb_por_oportunidad": neto(2),
    }


def simular() -> dict:
    """Cuatro historias independientes, sin reutilizar aprendizaje de un escenario en otro."""
    casos = {}
    for caso in CASOS:
        filas = recorrer(caso)
        casos[caso] = resumen(filas)
        seguir = [signo * r for _, signo, r in serie(caso)]
        casos[caso]["seguir_siempre"] = {
            "acierto": fmean(int(x > 0) for x in seguir),
            "neto_pb_por_oportunidad": round((fmean(seguir) - COSTO) * 1e4, 6),
        }
        if caso == "inversion":
            casos[caso]["antes"] = resumen(filas[:SESIONES // 2])
            casos[caso]["despues"] = resumen(filas[SESIONES // 2:])
    return {"sintetico": True, "semilla": SEMILLA, "costo_pb": COSTO * 1e4, "casos": casos}


if __name__ == "__main__":
    print(json.dumps(simular(), indent=2, allow_nan=False))
