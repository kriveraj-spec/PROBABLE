"""LAB-QC2 · la mezcla de LAB-QC1 con fondos que se pueden comprar (valor, calidad e impulso) contra SPY y EFA.

Protocolo: investigacion/LAB_QC2.md. Corre en la nube (laboratorio.yml, opción `labqc2`). No opera.
Uso: uv run python -m herramientas.labqc2 datos   (con SONDEO=1 solo dice qué llegó, sin resultados)
"""

from __future__ import annotations

import json
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.labqc1 import azar, medir

RAIZ = Path(__file__).resolve().parents[1]
RESUMEN = RAIZ / "calibraciones" / "labqc2_resumen.json"
RESULTADOS = RAIZ / "investigacion" / "LAB_QC2_resultados.md"
MEZCLAS = {"EE. UU.": (("VLUE", "QUAL", "MTUM"), "SPY"), "Fuera de EE. UU.": (("IVLU", "IQLT", "IMTM"), "EFA")}
COSTO, SEMILLA = 0.0002, 20261229


def barras(carpeta: Path) -> pd.DataFrame:
    """Cierres diarios con dividendos reinvertidos, una columna por fondo; 2025 en adelante queda sellado."""
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame

    destino = carpeta / "labqc2_diarias.parquet"
    if destino.exists():
        return pd.read_parquet(destino)
    cliente = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    pedido = StockBarsRequest(symbol_or_symbols=[s for f, i in MEZCLAS.values() for s in (*f, i)], timeframe=TimeFrame.Day,
                              start=datetime(2015, 1, 1, tzinfo=UTC), end=datetime(2025, 1, 1, tzinfo=UTC),
                              feed=DataFeed.SIP, adjustment=Adjustment.ALL)
    b = cliente.get_stock_bars(pedido).df.reset_index()
    b["dia"] = pd.to_datetime(b.timestamp, utc=True).dt.tz_convert("America/New_York").dt.date
    c = b.pivot(index="dia", columns="symbol", values="close")
    c.index = pd.DatetimeIndex(c.index)
    c = c.loc[:"2024-12-31"]
    carpeta.mkdir(parents=True, exist_ok=True)
    c.to_parquet(destino)
    return c


def mensuales(c: pd.DataFrame) -> pd.DataFrame:
    """Rendimientos de cierre a cierre de mes, desde el primer mes completo en que existen todos."""
    ultimo = c.ffill().groupby(c.index.to_period("M")).last()
    return ultimo.pct_change(fill_method=None).dropna()


def estudio(r: pd.DataFrame) -> dict:
    rng = np.random.default_rng(SEMILLA)
    y = pd.DataFrame({k: r[list(f)].mean(axis=1) - COSTO for k, (f, _) in MEZCLAS.items()})
    m = pd.DataFrame({k: r[i] for k, (_, i) in MEZCLAS.items()})
    y["promedio"], m["promedio"] = y.mean(axis=1), m.mean(axis=1)
    out = {"desde": str(r.index[0]), "hasta": str(r.index[-1]), "tramos": {k: medir(y[k], m[k]) | {"p": azar((y[k] - m[k]).to_numpy(), rng)} for k in y},
           "fondos": {s: 12 * float((r[s] - r[i]).mean()) for f, i in MEZCLAS.values() for s in f}}
    out["pasa"] = all(x["ventaja"] > 0 for x in out["tramos"].values())
    return out


def informe(r: dict) -> str:
    def pc(x: float) -> str:
        return f"{100 * x:+.2f} %"
    t = ["# LAB-QC2 · La mezcla con fondos que se pueden comprar (resultados)", "",
         "Generado por `herramientas/labqc2.py` con el protocolo de `investigacion/LAB_QC2.md`, escrito antes de bajar los precios.", "",
         f"De {r['desde']} a {r['hasta']}. **Veredicto: {'SE PROPONE LA CUENTA DE PRÁCTICA' if r['pasa'] else 'NO PASA'}.**", "",
         "| mezcla | rinde al año | índice | ventaja media | p | peor caída | la del índice | peor racha contra el índice |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    t += [f"| {k} | {pc(x['rinde'])} | {pc(x['mercado'])} | {pc(x['ventaja'])} | {x['p']:.2f} | {100 * x['cae']:.0f} % | {100 * x['cae_mercado']:.0f} % | {100 * x['peor_racha']:.0f} % |"
          for k, x in r["tramos"].items()]
    t += ["", "| fondo | ventaja al año sobre su índice |", "|---|---:|", *[f"| {s} | {pc(v)} |" for s, v in r["fondos"].items()], "",
          "Fuente: precios diarios SIP de Alpaca con dividendos. Solo se publican agregados."]
    return "\n".join(t) + "\n"


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    c = barras(Path(carpeta))
    r = mensuales(c)
    print("Primer día por fondo:", {s: str(c[s].first_valid_index().date()) for s in c}, "meses:", len(r), str(r.index[0]), str(r.index[-1]), flush=True)
    if os.getenv("SONDEO"):
        return
    x = estudio(r)
    RESUMEN.write_text(json.dumps(x, ensure_ascii=False, indent=1), encoding="utf-8")
    RESULTADOS.write_text(informe(x), encoding="utf-8")
    print(informe(x))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
