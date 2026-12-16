"""LAB-55: autoaprendiz v2 (un paso por hora de vencimiento, paso menor) en 2016–2024 (protocolo en
investigacion/LAB55.md). Mismo recorrido y mismas hipótesis que LAB-54; cambia solo la manera de aprender.
Uso: uv run python -m herramientas.lab55 CARPETA_PARQUETS"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from herramientas import lab54
from herramientas.lab4 import RAIZ
from probable import autoaprendiz as aa
from probable import velas

VERSION = "autoaprendiz-v2"
PESOS = RAIZ / "calibraciones" / "lab55_autoaprendiz.json"
RESULTADOS = RAIZ / "investigacion" / "LAB55_resultados.md"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    x = lab54.preparar(Path(sys.argv[1]))
    completo = aa.Autoaprendiz(velas.TODOS, VERSION)
    p = aa.recorrer(x, completo)
    pp = aa.recorrer(x, aa.Autoaprendiz(lab54.SOLO_PRECIOS, VERSION))
    pb = aa.recorrer(x, aa.Autoaprendiz([], VERSION))
    res = lab54.evaluar(x, p, pp, pb)
    PESOS.parent.mkdir(exist_ok=True)
    PESOS.write_text(json.dumps(completo.a_dict() | {"protocolo": "investigacion/LAB55.md", "hasta": "2024-12-31"},
                                ensure_ascii=False, indent=1), encoding="utf-8")
    texto = lab54.informe(res, completo, len(x)).replace("# LAB-54 · resultados", "# LAB-55 · resultados (autoaprendiz v2)")
    texto = texto.replace("`herramientas/lab54.py` con el protocolo `investigacion/LAB54.md`",
                          "`herramientas/lab55.py` con el protocolo `investigacion/LAB55.md`")
    RESULTADOS.write_text(texto, encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    main()
