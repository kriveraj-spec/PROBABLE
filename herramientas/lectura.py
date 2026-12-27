"""Lectura por plazos (4 horas, día, semana y mes) de los 79 activos, cada madrugada (probable/lectura.py). Solo lee precios.

    uv run python -m herramientas.lectura anotar

Deja salidas/lectura.json (rama experimentador), que usa la decisión de trader. Opción `lectura` del laboratorio: lo mismo
sin guardar nada, para comprobarlo con precios reales."""

from __future__ import annotations

import json
import os
import sys
from datetime import UTC, datetime, time, timedelta
from pathlib import Path

import pandas as pd

from probable import dias, mente
from probable import lectura as le

SALIDA = Path(__file__).resolve().parents[1] / "salidas" / "lectura.json"
DIAS_DIARIAS, DIAS_CORTAS = 1500, 40  # corridos: alcanza para 35 meses y para unas 50 velas de 4 horas


def barras_alpaca(ahora: datetime) -> tuple[dict[str, pd.DataFrame], dict[str, pd.DataFrame]]:
    """(diarias, velas de 5 min) por activo, hasta la última sesión terminada antes de hoy."""
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
    cliente = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    hoy = ahora.astimezone(mente.NY).date()

    def pedir(marco: TimeFrame, atras: int) -> dict[str, pd.DataFrame]:
        out = {}
        for i in range(0, len(dias.UNIVERSO), 10):
            b = cliente.get_stock_bars(StockBarsRequest(
                symbol_or_symbols=dias.UNIVERSO[i:i + 10], timeframe=marco, start=ahora - timedelta(days=atras),
                end=datetime.combine(hoy, time(0), mente.NY), feed=DataFeed.SIP, adjustment=Adjustment.ALL)).data
            for a, v in b.items():
                out[a] = pd.DataFrame([{"timestamp": x.timestamp, "fecha": x.timestamp.astimezone(mente.NY).date(), "open": x.open,
                                        "high": x.high, "low": x.low, "close": x.close, "volume": x.volume}
                                       for x in v if x.timestamp.astimezone(mente.NY).date() < hoy])
        return out
    return pedir(TimeFrame.Day, DIAS_DIARIAS), pedir(TimeFrame(5, TimeFrameUnit.Minute), DIAS_CORTAS)


def anotar(ahora: datetime, barras=barras_alpaca) -> dict:
    diarias, velas = barras(ahora)
    momento = pd.Timestamp(datetime.combine(ahora.astimezone(mente.NY).date(), time(0), mente.NY))
    out = {"cuando": ahora.isoformat(timespec="seconds"), "activos": {
        a: le.leer(d, momento, velas.get(a)) for a, d in sorted(diarias.items()) if len(d) >= le.MEDIA}}
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(json.dumps(out, ensure_ascii=False) + "\n", encoding="utf-8")
    return out


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    x = anotar(datetime.now(UTC))["activos"]
    print(f"Leí {len(x)} activos; {sum(len(v['plazos']) == len(le.PLAZOS) for v in x.values())} con los cuatro plazos.")
    for a in ("SPY", "AAPL"):
        if a in x:
            print(a, x[a]["fecha"], le.lados(x[a]), "; ".join(le.frases(x[a])))


if __name__ == "__main__":
    main()
