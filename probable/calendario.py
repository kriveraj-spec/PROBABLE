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


# Datos de las 8:30 (Nueva York), publicados por la BLS antes de la apertura. Fechas leídas del archivo de
# publicaciones de la BLS (bls.gov/bls/news-release/empsit.htm y cpi.htm) el 2026-12-13; la nube las vuelve a
# comprobar con `herramientas.verificar_macro`. Algunas caen en días sin bolsa (Viernes Santo): el estudio las omite.
HORA_MACRO = time(8, 30)
EMPLEO: tuple[date, ...] = tuple(date.fromisoformat(d) for d in ["2016-01-08", "2016-02-05", "2016-03-04", "2016-04-01", "2016-05-06", "2016-06-03", "2016-07-08", "2016-08-05", "2016-09-02", "2016-10-07", "2016-11-04", "2016-12-02", "2017-01-06", "2017-02-03", "2017-03-10", "2017-04-07", "2017-05-05", "2017-06-02", "2017-07-07", "2017-08-04", "2017-09-01", "2017-10-06", "2017-11-03", "2017-12-08", "2018-01-05", "2018-02-02", "2018-03-09", "2018-04-06", "2018-05-04", "2018-06-01", "2018-07-06", "2018-08-03", "2018-09-07", "2018-10-05", "2018-11-02", "2018-12-07", "2019-01-04", "2019-02-01", "2019-03-08", "2019-04-05", "2019-05-03", "2019-06-07", "2019-07-05", "2019-08-02", "2019-09-06", "2019-10-04", "2019-11-01", "2019-12-06", "2020-01-10", "2020-02-07", "2020-03-06", "2020-04-03", "2020-05-08", "2020-06-05", "2020-07-02", "2020-08-07", "2020-09-04", "2020-10-02", "2020-11-06", "2020-12-04", "2021-01-08", "2021-02-05", "2021-03-05", "2021-04-02", "2021-05-07", "2021-06-04", "2021-07-02", "2021-08-06", "2021-09-03", "2021-10-08", "2021-11-05", "2021-12-03", "2022-01-07", "2022-02-04", "2022-03-04", "2022-04-01", "2022-05-06", "2022-06-03", "2022-07-08", "2022-08-05", "2022-09-02", "2022-10-07", "2022-11-04", "2022-12-02", "2023-01-06", "2023-02-03", "2023-03-10", "2023-04-07", "2023-05-05", "2023-06-02", "2023-07-07", "2023-08-04", "2023-09-01", "2023-10-06", "2023-11-03", "2023-12-08", "2024-01-05", "2024-02-02", "2024-03-08", "2024-04-05", "2024-05-03", "2024-06-07", "2024-07-05", "2024-08-02", "2024-09-06", "2024-10-04", "2024-11-01", "2024-12-06"])
IPC: tuple[date, ...] = tuple(date.fromisoformat(d) for d in ["2016-01-20", "2016-02-19", "2016-03-16", "2016-04-14", "2016-05-17", "2016-06-16", "2016-07-15", "2016-08-16", "2016-09-16", "2016-10-18", "2016-11-17", "2016-12-15", "2017-01-18", "2017-02-15", "2017-03-15", "2017-04-14", "2017-05-12", "2017-06-14", "2017-07-14", "2017-08-11", "2017-09-14", "2017-10-13", "2017-11-15", "2017-12-13", "2018-01-12", "2018-02-14", "2018-03-13", "2018-04-11", "2018-05-10", "2018-06-12", "2018-07-12", "2018-08-10", "2018-09-13", "2018-10-11", "2018-11-14", "2018-12-12", "2019-01-11", "2019-02-13", "2019-03-12", "2019-04-10", "2019-05-10", "2019-06-12", "2019-07-11", "2019-08-13", "2019-09-12", "2019-10-10", "2019-11-13", "2019-12-11", "2020-01-14", "2020-02-13", "2020-03-11", "2020-04-10", "2020-05-12", "2020-06-10", "2020-07-14", "2020-08-12", "2020-09-11", "2020-10-13", "2020-11-12", "2020-12-10", "2021-01-13", "2021-02-10", "2021-03-10", "2021-04-13", "2021-05-12", "2021-06-10", "2021-07-13", "2021-08-11", "2021-09-14", "2021-10-13", "2021-11-10", "2021-12-10", "2022-01-12", "2022-02-10", "2022-03-10", "2022-04-12", "2022-05-11", "2022-06-10", "2022-07-13", "2022-08-10", "2022-09-13", "2022-10-13", "2022-11-10", "2022-12-13", "2023-01-12", "2023-02-14", "2023-03-14", "2023-04-12", "2023-05-10", "2023-06-13", "2023-07-12", "2023-08-10", "2023-09-13", "2023-10-12", "2023-11-14", "2023-12-12", "2024-01-11", "2024-02-13", "2024-03-12", "2024-04-10", "2024-05-15", "2024-06-12", "2024-07-11", "2024-08-14", "2024-09-11", "2024-10-10", "2024-11-13", "2024-12-11"])
