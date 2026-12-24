"""Diagnóstico de una sola vez (rama temporal): solo lee precios."""
import os
from datetime import UTC, date, datetime, timedelta
import pandas as pd
from alpaca.data.enums import Adjustment, DataFeed
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame
from herramientas.paper_rebalanceo import NY, SIMBOLOS
cli = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
for aj in (Adjustment.RAW, Adjustment.ALL):
    b = cli.get_stock_bars(StockBarsRequest(symbol_or_symbols=SIMBOLOS, timeframe=TimeFrame.Day, start=datetime(2026, 11, 24, tzinfo=NY),
        end=datetime.now(UTC) - timedelta(minutes=20), feed=DataFeed.SIP, adjustment=aj)).df.reset_index()
    print(aj, b.timestamp.iloc[0]); b["d"] = pd.to_datetime(b.timestamp, utc=True).dt.tz_convert(NY).dt.date
    c = b.pivot_table(index="d", columns="symbol", values="close"); print(c.to_string())
b = cli.get_stock_bars(StockBarsRequest(symbol_or_symbols=SIMBOLOS, timeframe=TimeFrame.Day, start=datetime(2026, 11, 21, tzinfo=NY),
    end=datetime(2026, 12, 1, tzinfo=NY), feed=DataFeed.SIP, adjustment=Adjustment.ALL)).df.reset_index()
print("ultima barra de la consulta del 23-dic:", b.timestamp.max())
P = {"SPY": 733.19, "TLT": 79.835, "QQQ": 675.9, "IWM": 266.56, "EFA": 99.695, "IEF": 90.71}
for et, dia in (("30-nov", c.index[c.index < date(2026, 12, 1)][-1]), ("1-dic", date(2026, 12, 1))):
    m = {s: P[s] / c.loc[dia, s] - 1 for s in P}
    print(et, {f"{a}-{t}": round(1e4 * (m[a] - m[t]), 1) for a, t in (("SPY", "TLT"), ("QQQ", "TLT"), ("IWM", "TLT"), ("EFA", "TLT"), ("SPY", "IEF"))})
