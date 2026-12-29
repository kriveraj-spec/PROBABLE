"""LAB-MC2 en la nube: miles de cuentas en cripto (2021–2024) y en el resto del mundo (2016–2024).
Protocolo en investigacion/LAB_MC2.md.

    uv run python -m herramientas.labmc2 CARPETA       # con SONDEO=cripto o SONDEO=global corre solo ese mundo
"""

import os
import sys
from pathlib import Path

from herramientas.miles import historia
from probable import mundos

if __name__ == "__main__":
    if not mundos.MEDIDO.exists():
        raise SystemExit("falta calibraciones/mercados.json: primero se mide el costo de cada mercado")
    for mundo in [os.environ.get("SONDEO")] if os.environ.get("SONDEO") in ("cripto", "global") else ("cripto", "global"):
        historia(Path(sys.argv[1]), mundo)
