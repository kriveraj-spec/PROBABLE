"""LAB-E2 · ¿la prima del informe de empleo aparece también los días del IPC? (1994–2015). Pre-registro:
investigacion/LAB-E2_preregistro.md. Misma regla, datos y criterio que LAB-E1 (herramientas/labe1.py).

    uv run python -m herramientas.labe2 datos
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from herramientas import labe1


def estudio(m):
    return labe1.estudio(m, ev=labe1.fechas(m, "ipc_1994_2015.json", "ipc"), control="sin_empleo")


def informe(r: dict) -> str:
    return labe1.informe(r, "# LAB-E2 · La misma prima los días del IPC (1994–2015)", "LAB-E2",
                         "H2 sin días cerca del empleo")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    carpeta = Path(sys.argv[1] if len(sys.argv) > 1 else "datos") / "labe1"
    r = estudio(labe1.mercado(carpeta))
    out = labe1.RAIZ / "investigacion"
    (out / "LAB-E2_resultado.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "LAB-E2_resultado.md").write_text(informe(r), encoding="utf-8")
    print(informe(r))


if __name__ == "__main__":
    main()
