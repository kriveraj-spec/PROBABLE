"""LAB-PR1: práctica a ciegas en muchos activos y plazos (protocolo en investigacion/LAB_PR1.md; código en herramientas/practica.py).

Uso: uv run python -m herramientas.labpr1 CARPETA"""

import sys
from pathlib import Path

from herramientas.practica import historia

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    historia(Path(sys.argv[1]))
