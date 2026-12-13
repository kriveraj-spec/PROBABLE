"""Comprueba cada fecha de `probable.calendario.FOMC` contra las páginas de la Reserva Federal y escribe las
confirmadas en salidas/fomc_verificadas.json. Con --proximas, lee el calendario vigente de la Fed y guarda las
reuniones de este año y el siguiente en calibraciones/fomc_proximas.json (para el aviso de Situación).
Uso: uv run python -m herramientas.verificar_fomc [--proximas]"""

from __future__ import annotations

import html
import json
import re
import sys
import urllib.request
from datetime import UTC, date, datetime
from pathlib import Path

from probable.calendario import FOMC, PROXIMAS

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


MES = {m[:3]: i + 1 for i, m in enumerate(MESES)}
_M = "|".join(MESES + [m[:3] for m in MESES])
REUNION = re.compile(rf"\b(?:({_M})/)?({_M})\s+(\d{{1,2}})\s*[-–]\s*(\d{{1,2}})\b(?!\s*,)")


def reuniones(bloque: str, anio: int) -> list[date]:
    """Reuniones programadas (siempre de dos días, «January 26-27» o «Oct/Nov 31-1») de un año: día del anuncio."""
    out = set()
    for m in REUNION.finditer(bloque):
        mes = MES[m.group(2)[:3]]
        try:
            d = date(anio, mes, int(m.group(4)))
        except ValueError:
            continue
        if d.weekday() in (1, 2, 3):  # martes a jueves
            out.add(d)
    return sorted(out)


def proximas() -> None:
    hoy = datetime.now(UTC).date()
    t = texto(BASE + "fomccalendars.htm")
    fechas, dudas = [], []
    for anio in (hoy.year, hoy.year + 1):
        r = reuniones(_bloque(t, anio), anio)
        (fechas.extend(r) if len(r) == 8 else dudas.append(f"{anio}: {len(r)} reuniones leídas (se esperan 8)"))
    PROXIMAS.parent.mkdir(exist_ok=True)
    PROXIMAS.write_text(json.dumps({"fuente": BASE + "fomccalendars.htm", "consultado": hoy.isoformat(),
                                    "fechas": [d.isoformat() for d in fechas], "dudas": dudas}, indent=1),
                        encoding="utf-8")
    print(f"Próximas reuniones FOMC: {', '.join(d.isoformat() for d in fechas) or 'ninguna'}. {' '.join(dudas)}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    if "--proximas" in sys.argv[1:]:
        proximas()
        return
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
