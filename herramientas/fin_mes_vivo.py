"""Fin de mes en bonos, en vivo (vigilancia prospectiva de LAB-71 H2, L65; no manda órdenes).

Regla fijada antes (LAB-71): TLT (y IEF) rinden más en los 3 últimos días de bolsa de cada mes que en el resto.
Desde 2026-12-21 se cuenta cada mes completo con las barras diarias SIP y se compara con los demás días.
Escribe coordinacion/Fin_de_mes.md. Uso: uv run python -m herramientas.fin_mes_vivo"""

from __future__ import annotations

import os
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab71 import FIN_MES, marca_fin_mes

RAIZ = Path(__file__).resolve().parents[1]
INFORME = RAIZ / "coordinacion" / "Fin_de_mes.md"
INICIO = date(2026, 12, 21)
ACTIVOS = ("TLT", "IEF")


def barras(desde: date, ahora: datetime) -> pd.DataFrame:
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame

    cli = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    pedido = StockBarsRequest(symbol_or_symbols=list(ACTIVOS), timeframe=TimeFrame.Day,
                              start=datetime.combine(desde, datetime.min.time(), UTC), end=ahora - timedelta(minutes=20),
                              feed=DataFeed.SIP, adjustment=Adjustment.ALL)
    return cli.get_stock_bars(pedido).df.reset_index()


def tabla(b: pd.DataFrame, hoy: date) -> pd.DataFrame:
    """Rendimiento diario por activo en meses completos desde INICIO, con la marca de fin de mes."""
    b = b.copy()
    b["fecha"] = pd.to_datetime(b.timestamp, utc=True).dt.tz_convert("America/New_York").dt.date
    c = b.pivot_table(index="fecha", columns="symbol", values="close").sort_index()
    r = c.pct_change()
    ses = list(r.index)
    marca = marca_fin_mes(ses, FIN_MES)
    mes_actual = (hoy.year, hoy.month)
    completo = pd.Series([(d.year, d.month) < mes_actual for d in ses], index=ses)
    x = r.assign(fin_mes=marca)
    return x.loc[completo & (x.index >= INICIO)].dropna(how="all", subset=list(ACTIVOS))


def informe(x: pd.DataFrame, hoy: date) -> str:
    lineas = ["# Fin de mes en bonos (vigilancia en vivo)", "",
              (f"Regla fijada en LAB-71 (L65): TLT e IEF suben más los {FIN_MES} últimos días de bolsa del mes. "
              f"Cuenta desde {INICIO:%d-%m-%Y}, solo meses completos. No manda órdenes. Actualizado {hoy:%d-%m-%Y}."), ""]
    if x.empty:
        return "\n".join([*lineas, "Aún no hay un mes completo (el primero cierra a fin de diciembre de 2026).", ""])
    meses = len({(d.year, d.month) for d in x.index})
    lineas += [f"Meses completos: {meses}. Umbral para tomarlo en serio: 24 meses con la diferencia > 0.", "",
               "| activo | días fin de mes | media (pb) | otros días | media (pb) | diferencia (pb) | sube fin de mes % |",
               "|---|---:|---:|---:|---:|---:|---:|"]
    for a in ACTIVOS:
        if a not in x:
            continue
        f, o = x.loc[x.fin_mes, a].dropna(), x.loc[~x.fin_mes, a].dropna()
        lineas.append(f"| {a} | {len(f)} | {1e4 * f.mean():+.1f} | {len(o)} | {1e4 * o.mean():+.1f} | "
                      f"{1e4 * (f.mean() - o.mean()):+.1f} | {100 * float((f > 0).mean()) if len(f) else np.nan:.0f} |")
    return "\n".join([*lineas, ""])


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ahora = datetime.now(UTC)
    hoy = ahora.date()
    x = tabla(barras(INICIO - timedelta(days=10), ahora), hoy)
    INFORME.write_text(informe(x, hoy), encoding="utf-8")
    print(INFORME.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
