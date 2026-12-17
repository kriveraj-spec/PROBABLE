"""LAB-65: el gimnasio a ciegas en días–semanas y con muchos activos a la vez (78): plazos de 1 día, 1 semana,
2 semanas y 1 mes; nota sobre «siempre sube» (protocolo en investigacion/LAB65.md). Descarga barras diarias SIP de
Alpaca 2016–2024 (no se versionan). Uso: uv run python -m herramientas.lab65 CARPETA"""

from __future__ import annotations

import os
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from herramientas import lab64
from herramientas.lab4 import RAIZ
from probable import dias
from probable import gimnasio as gm

ESTADO = RAIZ / "calibraciones" / "lab65_gimnasio.json"
RESULTADOS = RAIZ / "investigacion" / "LAB65_resultados.md"


def barras(carpeta: Path) -> pd.DataFrame:
    destino = carpeta / "diarias_sip_2016_2024.parquet"
    if destino.exists():
        return pd.read_parquet(destino)
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame

    cliente = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    partes = []
    for i in range(0, len(dias.UNIVERSO), 20):
        pedido = StockBarsRequest(symbol_or_symbols=dias.UNIVERSO[i:i + 20], timeframe=TimeFrame.Day,
                                  start=datetime(2015, 1, 1, tzinfo=UTC), end=datetime(2025, 1, 1, tzinfo=UTC),
                                  feed=DataFeed.SIP, adjustment=Adjustment.ALL)
        partes.append(cliente.get_stock_bars(pedido).df.reset_index())
    b = pd.concat(partes, ignore_index=True)
    b = b.loc[pd.to_datetime(b.timestamp, utc=True) < pd.Timestamp("2025-01-01", tz="UTC")]  # 2025+ sellado
    carpeta.mkdir(parents=True, exist_ok=True)
    b.to_parquet(destino, index=False)
    print(f"{b.symbol.nunique()} activos, {len(b)} barras diarias", flush=True)
    return b


def preparar(carpeta: Path) -> gm.Datos:
    x = dias.tabla(barras(carpeta))
    return dias.datos(x.loc[pd.to_datetime(x.fecha) >= "2016-01-01"])


if __name__ == "__main__":
    gm.ACTIVOS_POR_MUNDO = 20
    lab64.main("LAB-65", "sobre_deriva", ESTADO, RESULTADOS, "investigacion/LAB65.md", preparar)
