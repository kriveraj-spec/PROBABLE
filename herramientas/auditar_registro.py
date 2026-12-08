"""Comprueba el registro, su historia en Git y el informe generado. Sin datos de mercado."""

import argparse
import json
import re
import subprocess

from probable.cerebro import REGISTRO, Registro
from probable.explicador import SALIDA, explicar

RAIZ = REGISTRO.parents[1]


def comprobar_historial(anterior: str, actual: str) -> Registro:
    """Permite añadir fases válidas, completar el prerregistro y anexar hipótesis."""
    Registro.desde_json(anterior)
    r = Registro.desde_json(actual)
    antes, ahora = json.loads(anterior), json.loads(actual)
    if len(ahora) < len(antes):
        raise ValueError("se eliminaron hipótesis")
    for original, nueva in zip(antes, ahora[: len(antes)], strict=True):
        clave = original["id"]
        for campo, valor in original.items():
            if campo == "fases":
                for fase, evidencia in valor.items():
                    if nueva["fases"].get(fase) != evidencia:
                        raise ValueError(f"{clave}: se borró o modificó {fase}")
            elif campo in ("documento", "etiqueta") and not valor:
                continue
            elif nueva.get(campo) != valor:
                raise ValueError(f"{clave}: cambió {campo} o el orden histórico")
    return r


def base_git(revision: str) -> str:
    if not re.fullmatch(r"[a-fA-F0-9]{40}", revision):
        raise ValueError("la base debe ser un SHA completo")
    nombre = REGISTRO.relative_to(RAIZ).as_posix()
    return subprocess.run(
        ["git", "show", f"{revision}:{nombre}"],
        cwd=RAIZ,
        capture_output=True,
        encoding="utf-8",
        check=True,
    ).stdout


def auditar(base=None):
    texto = REGISTRO.read_text(encoding="utf-8")
    r = comprobar_historial(base_git(base) if base else "[]", texto)
    if explicar(r) != SALIDA.read_text(encoding="utf-8"):
        raise ValueError(
            "informe desactualizado. Ejecuta uv run --locked python -m probable.explicador"
        )
    print(f"{len(r.hipotesis)} hipótesis, {r.variantes_totales()} variantes. {r.veredicto()}.")
    print("Historial contrastado con Git." if base else "Control local sin comparación con Git.")
    return r


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="SHA completo de la revisión anterior")
    auditar(parser.parse_args().base)
