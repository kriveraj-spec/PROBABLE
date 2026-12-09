"""Lista de seguimiento de activos concretos (materias primas, empresas y cripto) y su validación.

Cada activo usa su propia calibración: barras diarias de Alpaca hasta el 2024-12-31 (la prueba final
de 2025-2026 sigue sellada) y su volatilidad propia como escala. Se calibra hasta 2021 y se prueba
en 2022–2024, a 1, 2 y 5 sesiones.
Uso: uv run python -m herramientas.activos"""

from __future__ import annotations

import os
import sys
from datetime import UTC, datetime

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from probable import pronostico as pn

LISTA = {
    "GLD": "oro (ETF)",
    "CPER": "cobre (ETF de futuros)",
    "FCX": "Freeport-McMoRan, minera de cobre y oro",
    "SCCO": "Southern Copper, minera de cobre",
    "NVDA": "Nvidia",
    "AAPL": "Apple",
    "MSFT": "Microsoft",
    "BTC/USD": "bitcoin",
    "ETH/USD": "ether",
    "PEPE/USD": "PEPE (memecoin)",
}
DIR = RAIZ / "datos" / "diario_alpaca"
INICIO, CORTE = datetime(2016, 1, 1, tzinfo=UTC), datetime(2025, 1, 1, tzinfo=UTC)
FIN_CAL, PRUEBA, FIN = "2021-12-31", "2022-01-01", "2024-12-31"
HORIZONTES = (1, 2, 5)


def es_cripto(simbolo: str) -> bool:
    return "/" in simbolo


def archivo(simbolo: str) -> str:
    return simbolo.replace("/", "_").lower()


def _clientes():
    from alpaca.data.historical import CryptoHistoricalDataClient, StockHistoricalDataClient
    from dotenv import load_dotenv
    load_dotenv(RAIZ / ".env")
    k, s = os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY")
    return StockHistoricalDataClient(k, s), CryptoHistoricalDataClient(k, s)


def descargar(simbolo: str, inicio: datetime = INICIO, fin: datetime = CORTE) -> pd.Series:
    """Cierres diarios (ajustados en acciones). Nunca pide datos posteriores al corte."""
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.requests import CryptoBarsRequest, StockBarsRequest
    from alpaca.data.timeframe import TimeFrame

    from herramientas.red import reintentar
    if fin > CORTE:
        raise ValueError("el bloque 2025–2026 está sellado")
    acc, cri = _clientes()
    if es_cripto(simbolo):
        df = reintentar(lambda: cri.get_crypto_bars(CryptoBarsRequest(symbol_or_symbols=simbolo, timeframe=TimeFrame.Day,
                                                                       start=inicio, end=fin))).df
    else:
        df = reintentar(lambda: acc.get_stock_bars(StockBarsRequest(symbol_or_symbols=simbolo, timeframe=TimeFrame.Day,
                                                                    start=inicio, end=fin, feed=DataFeed.SIP,
                                                                    adjustment=Adjustment.ALL))).df
    df = df.reset_index()
    if df.empty:
        return pd.Series(dtype=float, name=simbolo, index=pd.DatetimeIndex([]))
    return pd.Series(df["close"].to_numpy(), index=pd.to_datetime(df["timestamp"]).dt.tz_localize(None).dt.normalize(),
                     name=simbolo).sort_index()


def cierres(simbolo: str) -> pd.Series:
    ruta = DIR / f"{archivo(simbolo)}.parquet"
    if not ruta.exists():
        DIR.mkdir(parents=True, exist_ok=True)
        descargar(simbolo).to_frame("cierre").to_parquet(ruta)
    s = pd.read_parquet(ruta)["cierre"]
    return s.loc[s.index <= pd.Timestamp(FIN)]


def cortes(c: pd.Series) -> tuple[str, str]:
    """Fin de calibración e inicio de prueba: 2021/2022 por omisión; con historia corta (cripto en Alpaca
    empieza en 2021) se calibra hasta 2022 y se prueba en 2023–2024."""
    return (FIN_CAL, PRUEBA) if len(c) and c.index[0] <= pd.Timestamp("2019-12-31") else ("2022-12-31", "2023-01-01")


def validar(c: pd.Series, h: int) -> dict:
    if len(c) < 60:
        return {"h": h, "calibracion": 0, "prueba": 0, "suficiente": False}
    fin_cal, prueba = cortes(c)
    t = pn.tabla_z(c, pn.vol_propia(c), h)
    cal, pr = t.loc[t.index <= fin_cal], t.loc[(t.index >= prueba) & (t.index <= FIN)]
    if len(cal) < 250 or len(pr) < 100:
        return {"h": h, "calibracion": len(cal), "prueba": len(pr), "suficiente": False}
    lo, hi = np.quantile(cal["z"], [0.05, 0.95])
    dentro = ((pr["z"] >= lo) & (pr["z"] <= hi)).mean()
    rlo, rhi = np.quantile(cal["r"], [0.05, 0.95])
    fijo = ((pr["r"] >= rlo) & (pr["r"] <= rhi)).mean()
    caida = -0.03 * np.sqrt(h)  # umbral de caída proporcional al horizonte
    zc = np.sort(cal["z"].to_numpy())
    p = np.searchsorted(zc, (caida / pr["s"]).to_numpy()) / len(zc)
    y = (pr["r"] < caida).to_numpy(float)
    return {"h": h, "calibracion": len(cal), "prueba": len(pr), "suficiente": True,
            "cobertura": float(dentro), "cobertura_fija": float(fijo),
            "brier": float(np.mean((p - y) ** 2)), "brier_fijo": float(np.mean((np.mean(cal["r"] < caida) - y) ** 2)),
            "vol_mediana": float(pn.vol_propia(c).loc[prueba:FIN].median()), "prueba_desde": prueba[:4]}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    filas = ["| Activo | Qué es | Vol. anual mediana | h | Cobertura 5–95 % (fija) | Brier caída (fija) |",
             "|---|---|---:|---:|---|---|"]
    for sim, desc in LISTA.items():
        c = cierres(sim)
        for h in HORIZONTES:
            v = validar(c, h)
            if not v["suficiente"]:
                filas.append(f"| {sim} | {desc} | — | {h} | sin historia en Alpaca antes de 2025 | — |")
                continue
            filas.append(f"| {sim} | {desc} | {v['vol_mediana']:.0f} % | {h} | {100 * v['cobertura']:.1f} % desde {v['prueba_desde']} "
                         f"({100 * v['cobertura_fija']:.1f} %) | {v['brier']:.4f} ({v['brier_fijo']:.4f}) |")
        print("\n".join(filas[-len(HORIZONTES):]), flush=True)
    (RAIZ / "salidas").mkdir(exist_ok=True)
    (RAIZ / "salidas" / "activos_validacion.md").write_text("\n".join(filas) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
