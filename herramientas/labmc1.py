"""LAB-MC1 en la nube: miles de cuentas sobre 2016–2024. Protocolo en investigacion/LAB_MC1.md.

    uv run python -m herramientas.labmc1 CARPETA"""

import sys
from pathlib import Path

from herramientas.miles import historia

if __name__ == "__main__":
    historia(Path(sys.argv[1]))
