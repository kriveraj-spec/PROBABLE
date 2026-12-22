"""Segunda publicación de cada corrida de la nube: la vela que cierra después de que la corrida empezó.

El SIP gratuito de Alpaca llega 15 minutos tarde y el despertador suena a :05 y :35, así que la vela que cierra a :00
o :30 quedaba sin publicar hasta la corrida siguiente (hasta 38 minutos después de su cierre). Este módulo espera a que
esté disponible, actualiza el pronóstico a dos horas y termina. No manda órdenes ni vota.

Sale con código 1 si no hay nada que publicar (mercado cerrado o el siguiente despertador está demasiado cerca).
Uso: uv run python -m herramientas.refrescar_velas"""

from __future__ import annotations

import sys
import time
from datetime import UTC, datetime, timedelta

import pandas as pd

from herramientas import intradia_vivo as iv

RETRASO = timedelta(minutes=16)     # 15 min del SIP gratuito + 1 de margen
COLCHON = timedelta(seconds=30)     # la vela ya debe estar dentro del corte al descargar
DESPERTADOR = (5, 35)               # minutos en que llega la siguiente corrida
DESPEJE = timedelta(minutes=4)      # la publicación empieza al menos este tiempo antes del despertador


def momento(ahora: datetime) -> datetime | None:
    """Cuándo descargar para ver la próxima vela que se vuelve disponible, o None si no toca."""
    ahora = pd.Timestamp(ahora).tz_convert("UTC")
    espera = RETRASO + COLCHON
    cierre = (ahora - espera).floor("15min") + iv.VELA
    if cierre - iv.VELA not in iv._rejilla_nyse(cierre.year):
        return None
    hora = ahora.floor("h")
    siguiente = min(t for h in (0, 1) for m in DESPERTADOR if (t := hora + pd.Timedelta(hours=h, minutes=m)) > ahora)
    cuando = cierre + espera
    return cuando.to_pydatetime() if cuando <= siguiente - DESPEJE else None


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ahora = datetime.now(UTC)
    cuando = momento(ahora)
    if cuando is None:
        print("Sin vela nueva que publicar antes de la próxima corrida.")
        raise SystemExit(1)
    print(f"Espera hasta las {cuando:%H:%M:%S} UTC a la vela siguiente.", flush=True)
    time.sleep(max(0.0, (cuando - ahora).total_seconds()))
    iv.main(retraso=RETRASO)


if __name__ == "__main__":
    main()
