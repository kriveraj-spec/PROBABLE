"""Escribe coordinacion/Semana.md: la semana en una página (fiabilidad, rangos, entrar/esperar, liga y
cuenta paper frente a controles). Solo lee lo que la nube ya guarda; no usa red ni manda órdenes.
Uso: uv run python -m herramientas.informe_semanal"""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime

from herramientas import cuenta_paper as cp
from herramientas import intradia_vivo, paper_intradia
from herramientas import pronostico_diario as pdx
from probable import semana

SALIDA = cp.RAIZ / "coordinacion" / "Semana.md"


def _jsonl(ruta) -> list[dict]:
    return [json.loads(x) for x in ruta.read_text(encoding="utf-8").splitlines() if x.strip()] if ruta.exists() else []


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    lat = paper_intradia.LATIDOS
    latidos = json.loads(lat.read_text(encoding="utf-8")) if lat.exists() else {}
    liga_ruta = cp.RAIZ / "salidas" / "liga_direccion.json"
    liga = json.loads(liga_ruta.read_text(encoding="utf-8")) if liga_ruta.exists() else {}
    ahora = datetime.now(UTC)
    import pandas_market_calendars as mcal
    cal = mcal.get_calendar("NYSE").schedule(start_date="2026-12-01", end_date=ahora.date())
    sesiones = [str(d.date()) for d, t in zip(cal.index, cal.market_close, strict=True) if t <= ahora]
    texto = semana.redactar(ahora, sesiones, latidos, paper_intradia.ESPERADAS, paper_intradia.leer(),
                            paper_intradia.tardia, _jsonl(intradia_vivo.DIARIO), pdx.leer_diario(),
                            cp.leer_libros(), liga)
    SALIDA.write_text(texto, encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    main()
