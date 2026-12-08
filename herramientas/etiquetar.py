"""Pre-registro con control del revisor C7 (Debilidades n.º 15). Uso:
    uv run python -m herramientas.etiquetar investigacion/LAB12.md

El protocolo debe incluir un bloque ```propuesta``` con los campos de `probable.propuestas.Propuesta`
en JSON. Si el revisor objeta algo, solo se etiqueta cuando el protocolo tiene una sección
"## Adenda C7" que cita textualmente cada objeción y la responde. La etiqueta es el `id` de la
propuesta y apunta al commit actual; el protocolo debe estar ya confirmado."""

from __future__ import annotations

import copy
import json
import re
import subprocess
import sys
from pathlib import Path

from probable.cerebro import Registro
from probable.propuestas import Propuesta, revisar

IDENTIDAD = ["-c", "user.name=kriveraj-spec", "-c", "user.email=315928040+kriveraj-spec@users.noreply.github.com"]


def leer_propuesta(texto: str) -> Propuesta:
    m = re.search(r"```propuesta\s*\n(.*?)\n```", texto, re.DOTALL)
    if not m:
        raise ValueError("el protocolo no tiene un bloque ```propuesta")
    return Propuesta(**json.loads(m.group(1)))


def objeciones_sin_responder(texto: str, objeciones: list[str]) -> list[str]:
    partes = re.split(r"^## Adenda C7\s*$", texto, maxsplit=1, flags=re.MULTILINE)
    if len(partes) < 2:
        return objeciones
    adenda = re.split(r"^## ", partes[1], maxsplit=1, flags=re.MULTILINE)[0]
    return [o for o in objeciones if o not in adenda]


def comprobar(texto: str, registro: Registro) -> tuple[Propuesta, list[str], list[str]]:
    """Devuelve la propuesta, todas las objeciones de C7 y las que impiden etiquetar."""
    p = leer_propuesta(texto)
    h = registro.hipotesis.get(p.id)
    if h is not None and not h.fases and h.etiqueta == p.id:
        # Recién dada de alta en el cerebro para este mismo pre-registro: se revisa como propuesta.
        registro = copy.deepcopy(registro)
        del registro.hipotesis[p.id]
    obj = revisar(p, registro)
    # Un id repetido nunca se acepta con adenda: una variación necesita un id nuevo.
    duras = [o for o in obj if o.startswith("el id ya existe")]
    return p, obj, duras + objeciones_sin_responder(texto, [o for o in obj if o not in duras])


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    args = argv if argv is not None else sys.argv[1:]
    ruta = Path(args[0])
    texto = ruta.read_text(encoding="utf-8")
    p, obj, pendientes = comprobar(texto, Registro.cargar())
    for o in obj:
        print(f"C7 objeta: {o}")
    if pendientes:
        print("No se etiqueta. Falta responder en '## Adenda C7' (citando el texto exacto):")
        for o in pendientes:
            print(f"  - {o}")
        return 1
    sucio = subprocess.run(["git", "status", "--porcelain", "--", str(ruta)], capture_output=True, text=True,
                           check=True).stdout.strip()
    if sucio:
        print("No se etiqueta: el protocolo tiene cambios sin confirmar.")
        return 1
    subprocess.run(["git", *IDENTIDAD, "tag", "-a", p.id, "-m", f"Pre-registro {p.id} ({ruta.as_posix()})"],
                   check=True)
    print(f"Etiqueta {p.id} creada.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
