"""Completa las barras regulares de 15 minutos que faltan en un parquet SIP (15 minutos sin operaciones).

La barra insertada repite el último cierre (apertura = máximo = mínimo = cierre, volumen y transacciones 0,
VWAP = cierre). Varios estudios del PR 84 se detienen ante un solo hueco: en 2016–2021 faltan dos barras del
22-feb-2016 en AAPL/MSFT/NVDA/QQQ/TLT, una del 16-mar-2020 en SCCO y 25 del 25-oct-2021 en FCX. CPER no se
repara: el 84 % de sus sesiones tiene huecos (casi sin operaciones a 15 minutos), así que no sirve para estas
pruebas. Los datos son de licencia: la salida queda fuera de Git.

Uso: uv run python -m herramientas.reparar_barras ORIGEN DESTINO"""

import argparse
from pathlib import Path

import pandas as pd
import pandas_market_calendars as mcal

MAX_SESIONES_CON_HUECO = 0.05


def reparar(b: pd.DataFrame) -> tuple[pd.DataFrame, pd.DatetimeIndex]:
    b = b.assign(timestamp=pd.to_datetime(b.timestamp, utc=True)).sort_values("timestamp")
    cal = mcal.get_calendar("NYSE").schedule(b.timestamp.min().date(), b.timestamp.max().date())
    rejilla = pd.DatetimeIndex([t for o, c in zip(cal.market_open, cal.market_close)
                                for t in pd.date_range(o, c, freq="15min", inclusive="left")])
    faltan = rejilla[~rejilla.isin(b.timestamp)]
    sesiones = pd.Series(faltan.tz_convert("America/New_York").date).nunique()
    if sesiones > max(1, MAX_SESIONES_CON_HUECO * len(cal)):
        raise ValueError(f"{b.symbol.iloc[0]}: {sesiones} de {len(cal)} sesiones con huecos; no se rellena")
    if len(faltan):
        cierres = b.set_index("timestamp").close
        c = cierres.reindex(cierres.index.union(faltan)).ffill().loc[faltan].to_numpy()
        nuevas = pd.DataFrame({"symbol": b.symbol.iloc[0], "timestamp": faltan, "open": c, "high": c, "low": c,
                               "close": c, "volume": 0, "trade_count": 0, "vwap": c})
        nuevas = nuevas[[k for k in b.columns if k in nuevas]].astype({k: b[k].dtype for k in b.columns if k in nuevas})
        b = pd.concat([b, nuevas]).sort_values("timestamp", ignore_index=True)
    return b, faltan


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("origen", type=Path)
    p.add_argument("destino", type=Path)
    a = p.parse_args()
    a.destino.mkdir(parents=True, exist_ok=True)
    for f in sorted(a.origen.glob("*.parquet")):
        try:
            b, faltan = reparar(pd.read_parquet(f))
        except ValueError as e:
            print(f"Omitido {e}")
            continue
        b.to_parquet(a.destino / f.name, index=False)
        print(f"{f.name}: {len(faltan)} barras insertadas")


if __name__ == "__main__":
    main()
