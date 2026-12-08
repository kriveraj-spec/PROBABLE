"""Paso 4: cobertura de barras diarias de SPY en IEX y SIP (Alpaca) y razón de volumen.

Solo lectura de datos de mercado. No opera, no consulta la cuenta y no guarda precios.
Lee las claves desde .env (nunca las imprime). Uso: uv run python -m herramientas.cobertura_alpaca
"""

import os
import sys
from datetime import UTC, datetime, timedelta
from itertools import pairwise
from pathlib import Path

from alpaca.data.enums import DataFeed
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame
from dotenv import load_dotenv

INICIO = datetime(2016, 1, 1, tzinfo=UTC)
FIN = datetime.now(UTC) - timedelta(minutes=16)  # el plan gratuito no da SIP de los últimos 15 min


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    clave, secreto = os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY")
    if not clave or not secreto:
        sys.exit("Faltan ALPACA_API_KEY o ALPACA_SECRET_KEY en .env")
    cliente = StockHistoricalDataClient(clave, secreto)
    datos = {}
    for feed in (DataFeed.IEX, DataFeed.SIP):
        pedido = StockBarsRequest(symbol_or_symbols="SPY", timeframe=TimeFrame.Day,
                                  start=INICIO, end=FIN, feed=feed)
        barras = cliente.get_stock_bars(pedido).data.get("SPY", [])
        datos[feed.value] = {b.timestamp.date(): b for b in barras}

    for anio in range(INICIO.year, FIN.year + 1):
        print(anio, {k: sum(1 for d in v if d.year == anio) for k, v in datos.items()})

    iex = sorted(datos["iex"])
    print("Primera barra IEX:", iex[0], "· SIP:", min(datos["sip"]))
    huecos = [(a, b) for a, b in pairwise(iex) if (b - a).days > 5]
    print("Huecos IEX de más de 5 días:", [(str(a), str(b)) for a, b in huecos])

    comunes = [d for d in iex if d in datos["sip"] and d >= huecos[-1][1]] if huecos else iex
    r = sorted(datos["iex"][d].volume / datos["sip"][d].volume for d in comunes)
    print(f"Razón de volumen IEX/SIP ({len(r)} sesiones): mediana {r[len(r) // 2]:.4f}, "
          f"p10 {r[len(r) // 10]:.4f}, p90 {r[9 * len(r) // 10]:.4f}")


if __name__ == "__main__":
    main()
