"""Espera, tras la corrida diaria, a que Cboe publique el VIX de la sesión que acaba de cerrar.

La corrida de las 18:15 de Nueva York llega antes que el VIX del día, así que pronosticaba con la sesión anterior; el
respaldo nocturno de GitHub lo corregía a una hora variable y, si no llegaba, ese día se quedaba sin pronóstico. Este
módulo pregunta a Cboe cada 10 minutos, como mucho hasta las 23:00 de Nueva York. Solo lee datos.

Sale con código 1 si no hay nada que esperar (el pronóstico ya está al día) o si el VIX no llegó.
Uso: uv run python -m herramientas.esperar_vix"""

from __future__ import annotations

import sys
import time
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta

import pandas as pd

from herramientas import pronostico_diario as pdx
from herramientas.reparar_barras import calendario
from probable import intradia

PAUSA = 600.0     # segundos entre consultas
HORA_LIMITE = 23  # de Nueva York


def sesion_cerrada(ahora: datetime) -> date:
    """La última sesión del NYSE que ya cerró."""
    t = pd.Timestamp(ahora)
    cierres = calendario((t - timedelta(days=10)).date(), t.date())[0].market_close
    return cierres[cierres <= t].index[-1].date()


def esperar(objetivo: date, bajar: Callable[[], pd.Series], reloj: Callable[[], datetime],
            limite: datetime, dormir: Callable[[float], None] = time.sleep) -> bool:
    """True en cuanto el VIX trae `objetivo`; False si llega el límite. Un fallo de red se reintenta."""
    while True:
        try:
            if pd.Timestamp(objetivo) in bajar().index:
                return True
        except (OSError, ValueError, KeyError) as e:
            print(f"Cboe no respondió ({type(e).__name__}); se reintenta.", flush=True)
        if reloj() + timedelta(seconds=PAUSA) > limite:
            return False
        dormir(PAUSA)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ahora = datetime.now(UTC)
    objetivo = sesion_cerrada(ahora)
    if max((p["fecha"] for p in pdx.leer_diario()), default="") >= str(objetivo):
        print(f"El pronóstico del {objetivo} ya está hecho.")
        raise SystemExit(1)
    limite = pd.Timestamp(ahora).tz_convert(intradia.ZONA).normalize() + pd.Timedelta(hours=HORA_LIMITE)
    if not esperar(objetivo, lambda: pdx.vix_cboe(pdx._bajar(pdx.CBOE_VIX).decode()), lambda: datetime.now(UTC),
                   limite.to_pydatetime()):
        print(f"Cboe no publicó el VIX del {objetivo} antes del límite.")
        raise SystemExit(1)
    print(f"VIX del {objetivo} publicado; visto a las {datetime.now(UTC):%H:%M} UTC.")


if __name__ == "__main__":
    main()
