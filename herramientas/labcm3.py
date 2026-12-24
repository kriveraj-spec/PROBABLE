"""LAB-CM3 (y LAB-CM1/CM2): las cuentas con y sin seguimiento de la operación abierta simuladas sobre 2022–2024 (protocolo en investigacion/LAB_CM3.md).
Uso: uv run python -m herramientas.labcm3 CARPETA"""

import sys
from pathlib import Path

from herramientas.cuentas import historia

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    historia(Path(sys.argv[1]))
