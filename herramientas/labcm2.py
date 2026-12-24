"""LAB-CM2 (y LAB-CM1): las cuentas con y sin revisión de temporalidades simuladas sobre 2022–2024 (protocolo en investigacion/LAB_CM2.md).
Uso: uv run python -m herramientas.labcm2 CARPETA"""

import sys
from pathlib import Path

from herramientas.cuentas import historia

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    historia(Path(sys.argv[1]))
