"""Comprueba cada fecha de `probable.calendario.FOMC` contra las páginas de la Reserva Federal.
Escribe las confirmadas en salidas/fomc_verificadas.json. Uso: uv run python -m herramientas.verificar_fomc"""

from __future__ import annotations

import html
import json
import re
import sys
import urllib.request
from pathlib import Path

from probable.calendario import FOMC

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "salidas" / "fomc_verificadas.json"
BASE = "https://www.federalreserve.gov/monetarypolicy/"
MESES = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
         "November", "December"]


def texto(url: str) -> str:
    pedido = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (investigacion PROBABLE)"})
    with urllib.request.urlopen(pedido, timeout=30) as r:
        crudo = r.read().decode("utf-8", "replace")
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", crudo)))


def aparece(t: str, d) -> bool:
    """«January 26-27», «April 30-May 1», «April/May 30-1» o «January 27» con el día final de la reunión."""
    mes = MESES[d.month - 1]
    return re.search(rf"{mes}\s+(\d+\s*-\s*)?{d.day}\b(?!\s*-\s*\d)", t) is not None


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    paginas: dict[int, str] = {}
    try:
        recientes = texto(BASE + "fomccalendars.htm")
    except Exception as e:  # noqa: BLE001
        recientes = ""
        print(f"No se pudo leer fomccalendars.htm: {e}")
    ok, falla = [], []
    for d in FOMC:
        if d.year not in paginas:
            try:
                paginas[d.year] = texto(BASE + f"fomchistorical{d.year}.htm")
            except Exception:  # noqa: BLE001
                paginas[d.year] = ""
        (ok if aparece(paginas[d.year], d) or aparece(_bloque(recientes, d.year), d) else falla).append(d.isoformat())
    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.write_text(json.dumps({"confirmadas": ok, "sin_confirmar": falla}, indent=1), encoding="utf-8")
    print(f"FOMC confirmadas {len(ok)}/{len(FOMC)}. Sin confirmar: {', '.join(falla) or 'ninguna'}")


def _bloque(t: str, anio: int) -> str:
    """Parte de fomccalendars.htm con las reuniones de ese año (entre «AAAA FOMC Meetings» y el año anterior)."""
    i = t.find(f"{anio} FOMC Meetings")
    if i < 0:
        return ""
    j = t.find(f"{anio - 1} FOMC Meetings", i)
    return t[i:j if j > 0 else None]


if __name__ == "__main__":
    main()
