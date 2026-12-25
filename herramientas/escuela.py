"""Lo que PROBABLE sabe de todo el proyecto (probable/escuela.py). Lee el repositorio; no opera ni usa la red.

    uv run python -m herramientas.escuela                      # una línea por tema
    uv run python -m herramientas.escuela "qué sabes de velas" # la clase de un tema
    uv run python -m herramientas.escuela --cuaderno SALIDA.md # el cuaderno completo
"""

from __future__ import annotations

import sys
from pathlib import Path

from probable import escuela, mente

RAIZ = Path(__file__).resolve().parents[1]


def escribir(destino: Path) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(escuela.cuaderno(mente.conocer(RAIZ, RAIZ)), encoding="utf-8")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if a[:1] == ["--cuaderno"]:
        escribir(Path(a[1]))
        return
    s = mente.conocer(RAIZ, RAIZ)
    r = escuela.clase(s, " ".join(a)) if a else None
    print("\n".join(r[0] if r else escuela.programa(s)))


if __name__ == "__main__":
    main()
