"""LAB-64b: el mismo gimnasio a ciegas, pero cada vida se califica por lo que gana POR ENCIMA de «siempre sube» en el
mismo plazo (comprar siempre vale 0) y los rasgos que no varían ya no pueden parecer robustos
(protocolo en investigacion/LAB64b.md). Uso: uv run python -m herramientas.lab64b CARPETA"""

from __future__ import annotations

from herramientas import lab64
from herramientas.lab4 import RAIZ

ESTADO = RAIZ / "calibraciones" / "lab64b_gimnasio.json"
RESULTADOS = RAIZ / "investigacion" / "LAB64b_resultados.md"

if __name__ == "__main__":
    lab64.main("LAB-64b", "sobre_deriva", ESTADO, RESULTADOS, "investigacion/LAB64b.md")
