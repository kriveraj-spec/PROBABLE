"""LAB-VL2: la vía larga, solo con canastas y con ideas y años nuevos (investigacion/LAB_VL2.md)

Uso: uv run python -m herramientas.labvl2 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

from herramientas import labpo1, labvl1
from probable import experimentador as ex
from probable import memoria_larga as ml

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "calibraciones" / "labvl2.json"
INFORME = RAIZ / "investigacion" / "LAB_VL2_resultados.md"
SEMILLA = 20261229
TRAMOS = {"2016–24": (labvl1.ANTES, labvl1.AHORA), "2004–12": ((date(2010, 1, 1), date(2013, 1, 1)), (date(2004, 1, 1), date(2013, 1, 1)))}


def estudio(m: ex.Mercado, ideas: int = labpo1.IDEAS, corridas: int = labpo1.CORRIDAS) -> dict:
    antes = labpo1.SEMILLA
    labpo1.SEMILLA = SEMILLA
    try:
        r = {k: {"antes": labvl1.medir(m, a, ideas, 1), "ahora": labvl1.medir(m, b, ideas, corridas)} for k, (a, b) in TRAMOS.items()}
    finally:
        labpo1.SEMILLA = antes
    for x in r.values():
        x["razon"] = round(x["ahora"]["error_canasta_pb"] / x["antes"]["error_canasta_pb"], 3)
        x["bien"] = bool(x["ahora"]["honrada"] and x["razon"] <= labvl1.MENOS_RUIDO)
    return {"tramos": r, "adopta": all(x["bien"] for x in r.values())}


def texto(r: dict) -> str:
    L = ["# LAB-VL2 · resultados", "", "Generado por `herramientas/labvl2.py`. Solo canastas. No mira qué idea gana.", "",
         "| Años | Error con 3 años (pb) | Error con 9 años (pb) | Razón | Detecta 40 pb: antes y ahora | Falsas alarmas bajo 0,01 y 0,001 | ¿Cumple? |",
         "|---|---:|---:|---:|---:|---:|---|"]
    for k, x in r["tramos"].items():
        a, b = x["antes"], x["ahora"]
        L.append(f"| {k} | {a['error_canasta_pb']} | {b['error_canasta_pb']} | {x['razon']} | {100 * a['detecta']['40']['canasta']:.0f} % y "
                 f"{100 * b['detecta']['40']['canasta']:.0f} % | {100 * b['falsas']['0.01']:.2f} % y {100 * b['falsas']['0.001']:.3f} % "
                 f"({b['pruebas_al_azar']} pruebas) | {'sí' if x['bien'] else 'no'} |")
    return "\n".join([*L, "", f"**{'Se adopta' if r['adopta'] else 'No se adopta'}.**", ""])


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    r = estudio(ml.mercado(Path(carpeta) / "memoria_larga"))
    SALIDA.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    INFORME.write_text(texto(r), encoding="utf-8")
    print(texto(r))


if __name__ == "__main__":
    main(sys.argv[1])
