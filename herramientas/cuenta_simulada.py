"""Cuentas simuladas en vivo: operan con el diario de pronósticos desde el 2026-12-09 y se comparan
con solo mantener SPY. Registra las sorpresas (movimientos fuera del rango) para aprender de ellas.
Uso: uv run python -m herramientas.cuenta_simulada  (la rutina lo llama con --tom)."""

import sys

import pandas as pd

from herramientas import pronostico_diario, vigilar_tom
from herramientas.lab4 import RAIZ
from probable import cuenta

RESUMEN = RAIZ / "coordinacion" / "Cuenta_simulada.md"


def sorpresas(diario: list[dict]) -> list[dict]:
    """Pronósticos calificados cuyo resultado cayó fuera del rango 5–95 %: los errores a estudiar."""
    return [p for p in diario if "resultado" in p and not p["resultado"]["dentro"]]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    diario = pronostico_diario.leer_diario()
    try:
        cierres = vigilar_tom.descargar()[pronostico_diario.ACTIVOS]
    except (ValueError, KeyError):
        cierres = pd.DataFrame()
    lineas = ["# Cuentas simuladas en vivo (agregados)", "",
              "Generado por `herramientas/cuenta_simulada.py`. Capital inicial 10 000 USD simulados; sin dinero real.", ""]
    if cierres.empty or not diario:
        lineas.append("Pendiente: aún no hay cierres y pronósticos desde el 2026-12-09.")
    else:
        lineas += ["| cuenta | sesiones | valor | rendimiento | caída máx. | costos | exposición media |", "|---|---|---|---|---|---|---|"]
        for nombre, pol in cuenta.POLITICAS.items():
            r = cuenta.resumen(cuenta.simular(cierres, diario, pol))
            lineas.append(f"| {nombre} | {r['sesiones']} | {r['valor_final']:.0f} | {100 * r['rendimiento']:+.2f} % | "
                          f"{100 * r['caida_maxima']:.2f} % | {r['costos']:.2f} | {100 * r['exposicion_media']:.0f} % |")
    s = sorpresas(diario)
    calificados = sum("resultado" in p for p in diario)
    lineas += ["", (f"Sorpresas (fuera del rango 5–95 %): {len(s)} de {calificados} calificados "
               f"(esperado ≈ 10 %). Cada una se revisa en la revisión mensual."), ""]
    RESUMEN.write_text("\n".join(lineas), encoding="utf-8")
    print("\n".join(lineas))
    from herramientas import informe_agente

    informe_agente.main(cierres)


if __name__ == "__main__":
    main()
