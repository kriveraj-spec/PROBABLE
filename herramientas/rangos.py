"""Rango de los activos que pasaron LAB-RG1, cada madrugada (probable/rangos.py). Solo lee precios: no manda órdenes. Opción `rangos` del laboratorio: corre lo mismo sin guardar nada, para comprobarlo con precios reales.

    uv run python -m herramientas.rangos anotar     # califica los vencidos y anota los de hoy

Deja salidas/rangos.jsonl (rama experimentador), que leen «cuánto puedo perder» y la decisión de trader.
"""

from __future__ import annotations

import json
import os
import sys
from datetime import UTC, datetime, time, timedelta
from pathlib import Path

import pandas as pd

from probable import dias, mente
from probable import rangos as rg

RAIZ = Path(__file__).resolve().parents[1]
REGISTRO = RAIZ / "salidas" / "rangos.jsonl"
MEDIDOS = RAIZ / "calibraciones" / "rangos_79.json"


def cierres_alpaca(ahora: datetime) -> pd.DataFrame:
    """Cierres diarios ajustados hasta la última sesión terminada antes de hoy (fechas × activos)."""
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame
    cliente = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    hoy = ahora.astimezone(mente.NY).date()
    filas = []
    for i in range(0, len(dias.UNIVERSO), 20):
        b = cliente.get_stock_bars(StockBarsRequest(
            symbol_or_symbols=dias.UNIVERSO[i:i + 20], timeframe=TimeFrame.Day, start=ahora - timedelta(days=1400),
            end=datetime.combine(hoy, time(0), mente.NY), feed=DataFeed.SIP, adjustment=Adjustment.ALL)).data
        filas += [(x.timestamp.astimezone(mente.NY).date(), a, x.close) for a, v in b.items() for x in v]
    c = pd.DataFrame(filas, columns=["fecha", "activo", "close"]).pivot(index="fecha", columns="activo", values="close").sort_index()
    return c.loc[[d < hoy for d in c.index]]


def anotar(ahora: datetime, cierres=cierres_alpaca) -> tuple[int, int]:
    medidos = json.loads(MEDIDOS.read_text(encoding="utf-8"))
    filas, c = mente._leer_jsonl(REGISTRO), cierres(ahora)
    n = rg.calificar(filas, c)
    ya = {(f["fecha"], f["activo"], f["h"]) for f in filas}
    nuevas = [{**f, "registrada": ahora.isoformat(timespec="seconds")} for f in rg.hoy(c, medidos["version"], medidos["sirven"])
              if (f["fecha"], f["activo"], f["h"]) not in ya]
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    REGISTRO.write_text("".join(json.dumps(f, ensure_ascii=False) + "\n" for f in filas + nuevas), encoding="utf-8")
    listas = [f for f in filas if "dentro" in f]
    if listas:
        print(f"En vivo: {100 * sum(f['dentro'] for f in listas) / len(listas):.1f} % dentro de {len(listas)} (se promete 90 %).")
    return n, len(nuevas)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    print("Rangos calificados {}, anotados {}.".format(*anotar(datetime.now(UTC))))


if __name__ == "__main__":
    main()
