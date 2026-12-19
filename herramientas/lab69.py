"""LAB-69: la ruptura de LAB-66, pero solo con tendencia «limpia» (eficiencia de Kaufman, R² a una recta) o con el
mercado en calma (ATR por debajo de lo normal). Mismo método: elige en 2016–2021, juzga 2022–2024 contra cero y
contra entradas al azar (protocolo en investigacion/LAB69.md). Uso: uv run python -m herramientas.lab69 CARPETA"""

from __future__ import annotations

import sys
from pathlib import Path

from herramientas import lab66
from herramientas.lab4 import RAIZ
from probable import tendencia_movil as tm

RESULTADOS = RAIZ / "investigacion" / "LAB69_resultados.md"

if __name__ == "__main__":
    lab66.SEMILLA = 69
    lab66.main(Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "datos", tm.VARIANTES_69, RESULTADOS,
               "LAB-69 · tendencia limpia y en calma")
