"""Descarga barras de 15 minutos (SPY por omisión) a datos/ (carpeta ignorada por Git).

Nunca descarga el periodo de prueba final de G01 (desde el 2 ene 2025) salvo con --prueba-final,
que solo debe usarse una vez, después de fijar el protocolo. Uso:
    uv run python -m herramientas.descargar_barras [--simbolos SPY QQQ ...] [--feeds sip iex]
"""

import argparse
import os
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from alpaca.common.exceptions import APIError
from alpaca.data.enums import Adjustment, DataFeed
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parents[1]
INICIO_PRUEBA = datetime(2025, 1, 1, tzinfo=UTC)
TRAMOS = {"sip": datetime(2016, 1, 1, tzinfo=UTC), "iex": datetime(2020, 7, 27, tzinfo=UTC)}


def con_paciencia(pedir, intentos: int = 6, espera: float = 60.0):
    """Repite el pedido si Alpaca dice «demasiados pedidos»: la clave es compartida y el límite se cuenta por minuto."""
    for i in range(intentos):
        try:
            return pedir()
        except APIError as e:
            if e.status_code != 429 or i == intentos - 1:
                raise
            print(f"Alpaca pide esperar; reintento en {espera:.0f} s", flush=True)
            time.sleep(espera)


def descargar(simbolo: str, feed: str, inicio: datetime, fin: datetime) -> Path:
    load_dotenv(RAIZ / ".env")
    cliente = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    pedido = StockBarsRequest(symbol_or_symbols=simbolo, timeframe=TimeFrame(15, TimeFrameUnit.Minute),
                              start=inicio, end=fin, feed=DataFeed(feed),
                              adjustment=Adjustment.ALL)
    df = con_paciencia(lambda: cliente.get_stock_bars(pedido)).df.reset_index()
    destino = RAIZ / "datos" / f"{simbolo.lower()}_15m_{feed}_{inicio:%Y%m%d}_{fin:%Y%m%d}.parquet"
    destino.parent.mkdir(exist_ok=True)
    df.to_parquet(destino, index=False)
    return destino


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--prueba-final", action="store_true")
    ap.add_argument("--simbolos", nargs="+", default=["SPY"])
    ap.add_argument("--feeds", nargs="+", default=list(TRAMOS), choices=list(TRAMOS))
    args = ap.parse_args()
    for simbolo in args.simbolos:
        for feed in args.feeds:
            inicio = INICIO_PRUEBA if args.prueba_final else TRAMOS[feed]
            fin = datetime(2026, 12, 1, tzinfo=UTC) if args.prueba_final else INICIO_PRUEBA
            ruta = descargar(simbolo, feed, inicio, fin)
            print(f"{simbolo} {feed}: {ruta.name} ({ruta.stat().st_size / 1e6:.1f} MB)", flush=True)


if __name__ == "__main__":
    main()
