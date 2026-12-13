"""Escribe el informe diario del agente en salidas/informe_agente.md (local, sin versionar).
Uso: uv run python -m herramientas.informe_agente"""

import json
import sys

import pandas as pd

from herramientas import pronostico_diario
from herramientas.lab4 import RAIZ
from probable import cuenta, decisor, informe

SALIDA = RAIZ / "salidas" / "informe_agente.md"


def main(cierres: pd.DataFrame | None = None) -> str:
    sys.stdout.reconfigure(encoding="utf-8")
    diario = pronostico_diario.leer_diario()
    decisiones = ([json.loads(x) for x in decisor.DECISIONES.read_text(encoding="utf-8").splitlines() if x.strip()]
                  if decisor.DECISIONES.exists() else [])
    cuentas = None
    if cierres is not None and not cierres.empty and diario:
        cuentas = {n: cuenta.resumen(cuenta.simular(cierres, diario, p)) for n, p in cuenta.POLITICAS.items()}
    texto = informe.redactar(diario, decisiones, cuentas, pronostico_diario.ACTIVOS, pronostico_diario.VOL_PROPIA)
    if cierres is not None and not cierres.empty and diario:
        from herramientas.cerebro_direccion import nota_diaria
        texto += nota_diaria(diario, cierres)
    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.write_text(texto, encoding="utf-8")
    print(f"Informe del agente en {SALIDA}")
    return texto


if __name__ == "__main__":
    main()
