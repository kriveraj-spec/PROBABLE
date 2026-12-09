"""Vigilancia en vivo (simulada) de LAB-14: mercado de EE. UU. + tendencia lenta, con ETF como
sustitutos de los 65 mercados. Uso: uv run python -m herramientas.vigilar_lab14

Solo usa barras diarias desde el 2026-12-09: el bloque 2025-01-02 … 2026-12-08 sigue sellado,
así que las reglas (250 días) necesitan un calentamiento de ≈ 1 año de datos nuevos antes de la
primera señal. No opera. Resumen versionable: coordinacion/Vigilancia_LAB14.md (solo agregados)."""

import sys

import numpy as np
import pandas as pd

from herramientas import vigilar_tom
from herramientas.lab4 import RAIZ
from herramientas.lab14 import REGLAS, combinacion
from probable import fabrica, lab11, monitor

MERCADO = "SPY"
ETF = {  # sustitutos líquidos de las clases de LAB-13
    "acciones": ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "EFA", "EWJ", "EWG", "EWU", "EWC", "EWA"],
    "divisas": ["FXE", "FXY", "FXB", "FXA", "FXC", "FXF"],
    "materias": ["USO"],
    "bonos": ["IEF", "SHY", "TLT"],
}
CALENTAMIENTO = 252 + 60  # la regla más lenta (250 días) y la volatilidad de 60 días
RESUMEN = RAIZ / "coordinacion" / "Vigilancia_LAB14.md"


def evaluar(cierres: pd.DataFrame) -> dict:
    if not cierres.empty and cierres.index.min().date() < monitor.INICIO_VIGILANCIA:
        raise ValueError("cierre en el periodo sellado")
    sesiones = len(cierres)
    if sesiones < CALENTAMIENTO + 20:
        return {"estado": "calentando", "sesiones": sesiones, "faltan": CALENTAMIENTO + 20 - sesiones}
    r = cierres.pct_change().iloc[1:]
    otros = [c for c in r.columns if c != MERCADO]
    clase = {a: k for k, v in ETF.items() for a in v}
    costo = dict.fromkeys(otros, 0.0003)
    ro = r[otros]
    p = fabrica.precios(ro)
    w = sum(fabrica.pesos(ro, p, clase, g) for g in REGLAS) / len(REGLAS)
    tend = lab11.rendimiento(w, ro, costo, 20)["neto"]
    comb = combinacion(tend, r[MERCADO]).iloc[CALENTAMIENTO:].dropna()
    m = r[MERCADO].reindex(comb.index)
    x = comb * m.std() / comb.std() - m
    return {"estado": "vigilando", "sesiones": sesiones, "dias evaluados": len(x),
            "exceso anual %": 25200 * float(x.mean()), "t": float(x.mean() / x.std() * np.sqrt(len(x)))}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    # Misma descarga segura, sin modificar la lista global de vigilar_tom (los pasos siguientes la usan)
    cierres = vigilar_tom.descargar([MERCADO, *[a for v in ETF.values() for a in v]])
    res = evaluar(cierres)
    texto = ["# Vigilancia en vivo (simulada) de LAB-14", "",
             "Generado por `herramientas/vigilar_lab14.py`. Datos solo desde el 2026-12-09; no se opera.", "",
             f"- Estado: **{res['estado']}** ({res['sesiones']} sesiones nuevas)."]
    if res["estado"] == "calentando":
        texto.append(f"- Faltan ≈ {res['faltan']} sesiones para la primera evaluación (las reglas usan 250 días).")
    else:
        texto.append(f"- Días evaluados: {res['dias evaluados']}; exceso a igual riesgo: {res['exceso anual %']:+.2f} % anual; t = {res['t']:.2f}.")
    RESUMEN.write_text("\n".join(texto) + "\n", encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
