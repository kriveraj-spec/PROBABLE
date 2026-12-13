"""Calendario de eventos macro con hora conocida (sin datos de mercado).

FOMC: segundo día de cada reunión programada 2016–2024; el comunicado sale a las 14:00 de Nueva York.
Las reuniones no programadas (3 y 15 de marzo de 2020) quedan fuera: no se conocían de antemano.
La lista se comprueba contra federalreserve.gov con `herramientas.verificar_fomc` antes de usarla en un estudio.
"""

from __future__ import annotations

import json
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

HORA_FOMC = time(14, 0)  # America/New_York
NY, LIMA = ZoneInfo("America/New_York"), ZoneInfo("America/Lima")
PROXIMAS = Path(__file__).resolve().parents[1] / "calibraciones" / "fomc_proximas.json"

FOMC: tuple[date, ...] = tuple(date.fromisoformat(d) for d in (
    "2016-01-27", "2016-03-16", "2016-04-27", "2016-06-15", "2016-07-27", "2016-09-21", "2016-11-02", "2016-12-14",
    "2017-02-01", "2017-03-15", "2017-05-03", "2017-06-14", "2017-07-26", "2017-09-20", "2017-11-01", "2017-12-13",
    "2018-01-31", "2018-03-21", "2018-05-02", "2018-06-13", "2018-08-01", "2018-09-26", "2018-11-08", "2018-12-19",
    "2019-01-30", "2019-03-20", "2019-05-01", "2019-06-19", "2019-07-31", "2019-09-18", "2019-10-30", "2019-12-11",
    "2020-01-29", "2020-04-29", "2020-06-10", "2020-07-29", "2020-09-16", "2020-11-05", "2020-12-16",
    "2021-01-27", "2021-03-17", "2021-04-28", "2021-06-16", "2021-07-28", "2021-09-22", "2021-11-03", "2021-12-15",
    "2022-01-26", "2022-03-16", "2022-05-04", "2022-06-15", "2022-07-27", "2022-09-21", "2022-11-02", "2022-12-14",
    "2023-02-01", "2023-03-22", "2023-05-03", "2023-06-14", "2023-07-26", "2023-09-20", "2023-11-01", "2023-12-13",
    "2024-01-31", "2024-03-20", "2024-05-01", "2024-06-12", "2024-07-31", "2024-09-18", "2024-11-07", "2024-12-18",
))


def proximas(ruta: Path = PROXIMAS) -> list[date]:
    """Reuniones de este año y el siguiente leídas de federalreserve.gov (`verificar_fomc --proximas`)."""
    if not ruta.exists():
        return []
    return [date.fromisoformat(d) for d in json.loads(ruta.read_text(encoding="utf-8")).get("fechas", [])]


def aviso_fomc(ahora: datetime, fechas: list[date] | None = None) -> str | None:
    """Texto para Situación el día del anuncio y la víspera (LAB-44). Solo informa: no cambia ninguna regla."""
    fechas = proximas() if fechas is None else fechas
    hoy = ahora.astimezone(NY).date()
    if not fechas:
        return None
    if max(fechas) < hoy:
        return "Calendario de la Fed vencido: correr `verificar_fomc --proximas` (flujo Laboratorio, opción calendario)."
    anuncio = datetime.combine(hoy, HORA_FOMC, NY)
    lima = anuncio.astimezone(LIMA).strftime("%H:%M")
    if hoy in fechas:
        return (f"Hoy anuncia la Reserva Federal a las 14:00 NY ({lima} Lima). En 2022–24 el rango de 2 h que cruza el "
                "anuncio acertó solo 49 % (LAB-44): no abrir operaciones de horas antes del anuncio y tratar las "
                "invalidaciones con cautela hasta las 16:00.")
    siguiente = hoy + timedelta(days=1)
    while siguiente.weekday() >= 5:
        siguiente += timedelta(days=1)
    if siguiente in fechas:
        return ("Mañana anuncia la Reserva Federal (14:00 NY). Históricamente los índices subieron de 14:00 de la víspera "
                "a 13:45 del día (+24 pb de media, LAB-44); aún sin prueba en vivo: es contexto, no una orden.")
    return None
