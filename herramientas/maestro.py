"""El maestro lee la liga en vivo, explica los errores de cada competidor y califica sus propias predicciones. No opera ni vota.

Uso: uv run python -m herramientas.maestro [CARPETA]   (CARPETA tiene los diarios de `estado-paper` y `apuestas-direccion`; por defecto salidas)
Escribe coordinacion/Maestro.md y salidas/maestro.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

from herramientas import liga_direccion as liga
from herramientas.autoaprendiz_vivo import AUTORES
from probable import maestro

RAIZ = Path(__file__).resolve().parents[1]
INFORME, SALIDA = RAIZ / "coordinacion" / "Maestro.md", RAIZ / "salidas" / "maestro.json"
DESDE = "2026-12-28"  # las predicciones del maestro solo se califican con sesiones que nadie había visto al escribirlas
PREGUNTAS = {"mercado": "Más del 60 % de los errores y también más del 60 % de los aciertos van con el resto del mercado",
             "sin_habilidad": "Ningún alumno supera al azar con sus mismos «sube» por más de dos errores",
             "baja": "Decir «baja» acierta como mucho 2 puntos más que la frecuencia con que de verdad baja"}


def diagnosticar(t: pd.DataFrame, auto: list[dict], claude: list[dict]) -> dict[str, dict]:
    v = maestro.ventanas(t)
    votos = {a: liga._votos(v, auto, a, automatico=True)[0] for a in AUTORES}
    votos["claude"] = liga.externas(v, claude, "claude")[0]
    return {k: e for k, d in votos.items() if (e := maestro.explicar(v, d))}


def informe(todo: dict, nuevo: dict, examen: dict) -> str:
    def pc(x: float | None, signo: bool = False) -> str:
        return "—" if x is None else f"{100 * x:{'+' if signo else ''}.0f}"
    t = ["# El maestro: por qué falla cada alumno", "",
         "Generado por `herramientas/maestro.py`. Mira las apuestas a dos horas de la liga en vivo, ya calificadas. No opera ni vota.", "",
         "«Al azar» es el acierto que saldría repartiendo a ciegas los mismos «sube» y «baja». Se cuentan sesiones, porque las apuestas de un mismo día se mueven juntas.", "",
         "| alumno | sesiones | apuestas | acierto % | al azar % | elegir el día | elegir el activo | error | errores / aciertos con el mercado % | dice baja: acierta / baja de verdad % |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k, e in todo.items():
        b = e["lados"]["baja"]
        t.append(f"| {k} | {e['sesiones']} | {e['apuestas']} | {pc(e['acierto'])} | {pc(e['azar'])} | {pc(e['elegir_dia'], True)} | {pc(e['elegir_activo'], True)} | "
                 f"{pc(e['error'])} | {pc(e['errores_del_mercado'])} / {pc(e['aciertos_del_mercado'])} | {pc(b['acierto'])} / {pc(b['frecuencia'])} |")
    t += ["", "## Lecciones", "", *[f"- {maestro.leccion(k, e)}" for k, e in todo.items()], "",
          f"## Examen del maestro (solo sesiones desde el {DESDE})", "",
          f"Llevan {max((e['sesiones'] for e in nuevo.values()), default=0)} de {maestro.MIN_SESIONES} sesiones. Protocolo: `investigacion/MAESTRO.md`.", ""]
    estado = {None: "pendiente", True: "se cumple", False: "no se cumple"}
    t += [f"- {PREGUNTAS[k]}: **{estado[v]}**." for k, v in examen.items()]
    return "\n".join(t) + "\n"


def main(carpeta: str = "salidas") -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    c = Path(carpeta)
    t = liga.tabla(liga._leer(c / "intradia.jsonl"))
    auto, claude = liga._leer(c / "apuestas_autoaprendiz.jsonl"), liga._leer(c / "apuestas_direccion.jsonl")
    todo = diagnosticar(t, auto, claude)
    nuevo = diagnosticar(t.loc[t.fecha >= DESDE], auto, claude)
    ex = maestro.examen(nuevo)
    texto = informe(todo, nuevo, ex)
    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.write_text(json.dumps({"alumnos": todo, "desde": DESDE, "nuevas": nuevo, "examen": ex}, ensure_ascii=False, indent=1), encoding="utf-8")
    INFORME.write_text(texto, encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    main(*sys.argv[1:2])
