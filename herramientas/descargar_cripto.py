"""Barras de 15 minutos de cripto (Alpaca) de 2021 a 2024, a datos/ (sin versionar). El bloque 2025+ sigue sellado.
Uso: uv run python -m herramientas.descargar_cripto BTC/USD ETH/USD"""

import sys
from datetime import UTC, datetime

from herramientas import activos
from herramientas.lab4 import RAIZ

INICIO, FIN = datetime(2021, 1, 1, tzinfo=UTC), datetime(2025, 1, 1, tzinfo=UTC)


def ruta(simbolo: str):
    return RAIZ / "datos" / f"{activos.archivo(simbolo)}_15m_20210101_20250101.parquet"


def descargar(simbolo: str):
    from alpaca.data.requests import CryptoBarsRequest
    from alpaca.data.timeframe import TimeFrame, TimeFrameUnit

    from herramientas.red import reintentar
    _, cri = activos._clientes()
    df = reintentar(lambda: cri.get_crypto_bars(CryptoBarsRequest(symbol_or_symbols=simbolo, timeframe=TimeFrame(15, TimeFrameUnit.Minute),
                                                                   start=INICIO, end=FIN))).df.reset_index()
    df.to_parquet(ruta(simbolo), index=False)
    return ruta(simbolo)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for s in sys.argv[1:] or ["BTC/USD", "ETH/USD"]:
        r = descargar(s)
        print(s, r.name, f"{r.stat().st_size / 1e6:.1f} MB", flush=True)
