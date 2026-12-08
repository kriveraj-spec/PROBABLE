"""Vigilancia en vivo (simulada) del cambio de mes TOM_-4_+3 en 8 ETF de acciones. Uso:
    uv run python -m herramientas.vigilar_tom

Descarga solo barras diarias desde el 2026-12-09 (nunca el bloque sellado 2025-01-02 …
2026-12-08), calcula cada ventana completa, la compara con la referencia histórica fija de
Stooq ≤ 2024 y actualiza la prueba secuencial (probable/monitor.py). No opera.
Registro local: datos/vigilancia/tom.jsonl. Resumen versionable: coordinacion/Vigilancia_TOM.md."""

import os
import sys
from datetime import UTC, datetime, timedelta

import pandas as pd

from herramientas.lab4 import RAIZ
from probable import lab5, monitor, stooq
from probable import laboratorio as lab

ACCIONES = ["SPY", "QQQ", "IWM", "DIA", "XLF", "XLK", "XLE", "XLV"]
V = lab5.Variante("TOM_-4_+3", "TOM", 4, 3)
DELTA = 0.0025  # efecto previsto tras regresión a la media (LAB-6 midió 0,35 %)
LEDGER = RAIZ / "datos" / "vigilancia" / "tom.jsonl"
RESUMEN = RAIZ / "coordinacion" / "Vigilancia_TOM.md"


def _historico(fecha: pd.Timestamp) -> str:
    return "historia" if pd.Timestamp("2005-03-01") <= fecha <= pd.Timestamp("2024-12-31") else "fuera"


def referencias() -> tuple[pd.Series, float]:
    """Referencia fija por ETF (ventana media de 7 sesiones, 2005-03 … 2024-12) y σ del exceso
    medio de los 8 ETF por cambio de mes en ese mismo tramo."""
    ref, xs = {}, []
    for s in ACCIONES:
        r = stooq.leer(s)["cierre"].pct_change().dropna()
        op = lab5.tom(V, r, _historico, costo=lab.costo_lado(s))
        op = op[op["periodo"] == "historia"]
        ref[s] = (op["neto"] - op["x"]).iloc[0]  # media de ventanas del periodo
        xs.append(op.set_index("fecha")["x"].rename(s))
    sigma = float(pd.concat(xs, axis=1).dropna().mean(axis=1).std())
    return pd.Series(ref), sigma


def _vigilancia(fecha: pd.Timestamp) -> str:
    return "vigilancia" if fecha.date() >= monitor.INICIO_VIGILANCIA else "sellado"


def observaciones(cierres: pd.DataFrame, ref: pd.Series) -> list[monitor.Observacion]:
    """cierres: sesiones × ETF desde el 2026-12-09. Devuelve las ventanas completas."""
    filas = {}
    for s in ACCIONES:
        if s not in cierres:
            continue
        r = cierres[s].pct_change().dropna()
        if len(r) < 8:
            continue
        op = lab5.tom(V, r, _vigilancia, costo=lab.costo_lado(s))
        op = op[op["periodo"] == "vigilancia"]
        for _, f in op.iterrows():
            filas.setdefault(f["fecha"], {})[s] = f["neto"] - ref[s]
    obs = []
    for fin, por_etf in sorted(filas.items()):
        k = cierres.index.get_loc(fin)
        inicio = cierres.index[k - 6]
        obs.append(monitor.Observacion(inicio.date(), fin.date(), float(pd.Series(por_etf).mean()),
                                       len(por_etf), len(ACCIONES)))
    return obs


def descargar() -> pd.DataFrame:
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame
    from dotenv import load_dotenv
    load_dotenv(RAIZ / ".env")
    inicio = datetime.combine(monitor.INICIO_VIGILANCIA, datetime.min.time(), UTC)
    fin = datetime.now(UTC) - timedelta(minutes=20)  # SIP gratuito: al menos 15 min de retraso
    if fin <= inicio:
        return pd.DataFrame()
    cliente = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    df = cliente.get_stock_bars(StockBarsRequest(symbol_or_symbols=ACCIONES, timeframe=TimeFrame.Day,
                                                 start=inicio, end=fin, feed=DataFeed.SIP,
                                                 adjustment=Adjustment.ALL)).df.reset_index()
    if df.empty:
        return df
    df["sesion"] = pd.to_datetime(df["timestamp"].dt.tz_convert("America/New_York").dt.date)
    cierres = df.pivot(index="sesion", columns="symbol", values="close").sort_index()
    if cierres.index.min().date() < monitor.INICIO_VIGILANCIA:
        raise ValueError("se recibieron datos del bloque sellado")
    return cierres


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ref, sigma = referencias()
    v = monitor.Vigilancia("LAB-6-TOM", DELTA, sigma)
    cierres = descargar()
    nuevas = observaciones(cierres, ref) if not cierres.empty else []
    for o in nuevas:
        for a in v.agregar(o):
            print("ALERTA:", a)
    v.guardar(LEDGER)
    res = v.resumen()
    texto = ["# Vigilancia en vivo (simulada) del cambio de mes", "",
             ("Generado por `herramientas/vigilar_tom.py`. Solo cambios de mes que empiezan el 2026-12-09 "
             "o después; el bloque 2025-01-02 … 2026-12-08 sigue sellado. No se opera."), "",
             f"- Hipótesis: {res['hipotesis']} (ventana −4/+3, promedio de 8 ETF de acciones).",
             f"- Efecto previsto δ = {100 * DELTA:.2f} %; σ histórica = {100 * sigma:.2f} %.",
             f"- Observaciones: {res['observaciones']}; exceso medio: "
             + ("—" if res["observaciones"] == 0 else f"{100 * res['exceso_medio']:+.3f} %"),
             f"- log LR = {res['log_lr']:.2f} (a favor ≥ {res['limite_a_favor']:.2f}; en contra ≤ {res['limite_en_contra']:.2f}).",
             f"- Meses esperados para decidir si el efecto es real: ≈ {monitor.meses_esperados(DELTA, sigma):.0f}.",
             f"- **Estado: {res['estado']}.**", ""]
    RESUMEN.write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
