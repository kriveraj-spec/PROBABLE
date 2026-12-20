"""Rebalanceo de fin de mes en vivo (LAB-74 pasó; L68). Solo anota y califica: no manda órdenes.

6 sesiones antes del último día de bolsa del mes, al cierre, mira SPY − TLT del mes y anota la apuesta contraria para
las 5 sesiones finales (largo TLT / corto SPY si las acciones iban ganando). Al cerrar el mes la califica neta de
costos. Salidas: salidas/rebalanceo_vivo.jsonl y coordinacion/Rebalanceo.md.
Uso: uv run python -m herramientas.rebalanceo_vivo"""

from __future__ import annotations

import json
import os
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pandas as pd

from herramientas.lab39 import costo
from herramientas.lab74 import DIAS

RAIZ = Path(__file__).resolve().parents[1]
REGISTRO = RAIZ / "salidas" / "rebalanceo_vivo.jsonl"
INFORME = RAIZ / "coordinacion" / "Rebalanceo.md"
INICIO = date(2026, 12, 21)
COSTO = costo("SPY") + costo("TLT")


def sesiones_mes(anio: int, mes: int) -> list[date]:
    import pandas_market_calendars as mcal

    fin = (pd.Timestamp(anio, mes, 1) + pd.offsets.MonthEnd(0)).date()
    cal = mcal.get_calendar("NYSE").schedule(date(anio, mes, 1).isoformat(), fin.isoformat())
    return [d.date() for d in cal.index]


def dia_senal(anio: int, mes: int, dias: int = DIAS) -> tuple[date, date]:
    s = sesiones_mes(anio, mes)
    return s[-dias - 1], s[-1]


def cierres(desde: date, ahora: datetime) -> pd.DataFrame:
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame

    cli = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    b = cli.get_stock_bars(StockBarsRequest(symbol_or_symbols=["SPY", "TLT"], timeframe=TimeFrame.Day,
                                            start=datetime.combine(desde, datetime.min.time(), UTC),
                                            end=ahora - timedelta(minutes=20), feed=DataFeed.SIP,
                                            adjustment=Adjustment.ALL)).df.reset_index()
    b["fecha"] = pd.to_datetime(b.timestamp, utc=True).dt.tz_convert("America/New_York").dt.date
    return b.pivot_table(index="fecha", columns="symbol", values="close").sort_index()


def leer() -> list[dict]:
    if not REGISTRO.exists():
        return []
    return [json.loads(x) for x in REGISTRO.read_text(encoding="utf-8").splitlines() if x.strip()]


def anotar(reg: list[dict], c: pd.DataFrame, hoy: date, visto: str) -> list[dict]:
    """Anota la señal del mes si hoy es su día y ya está el cierre de hoy."""
    senal, fin = dia_senal(hoy.year, hoy.month)
    mes = f"{hoy:%Y-%m}"
    if hoy != senal or hoy < INICIO or any(r["mes"] == mes for r in reg) or senal not in c.index:
        return reg
    prev = [d for d in c.index if d < date(hoy.year, hoy.month, 1)]
    if not prev:
        return reg
    base = prev[-1]
    mtd = (c.loc[senal, "SPY"] / c.loc[base, "SPY"] - 1) - (c.loc[senal, "TLT"] / c.loc[base, "TLT"] - 1)
    pos = "largo TLT / corto SPY" if mtd > 0 else "largo SPY / corto TLT"
    return [*reg, {"mes": mes, "senal": str(senal), "fin": str(fin), "mtd_pb": round(1e4 * mtd, 1), "posicion": pos,
                   "visto": visto, "resultado_pb": None}]


def calificar(reg: list[dict], c: pd.DataFrame) -> list[dict]:
    for r in reg:
        fin, senal = date.fromisoformat(r["fin"]), date.fromisoformat(r["senal"])
        if r["resultado_pb"] is None and fin in c.index and senal in c.index:
            final = (c.loc[fin, "SPY"] / c.loc[senal, "SPY"] - 1) - (c.loc[fin, "TLT"] / c.loc[senal, "TLT"] - 1)
            signo = -1 if r["mtd_pb"] > 0 else 1
            r["resultado_pb"] = round(1e4 * (signo * final - COSTO), 1)
    return reg


def informe(reg: list[dict], hoy: date) -> str:
    senal, fin = dia_senal(hoy.year, hoy.month)
    if hoy > senal:
        m = pd.Timestamp(hoy) + pd.offsets.MonthBegin(1)
        senal, fin = dia_senal(m.year, m.month)
    hechos = [r for r in reg if r["resultado_pb"] is not None]
    abiertos = [r for r in reg if r["resultado_pb"] is None]
    lineas = ["# Rebalanceo de fin de mes (en vivo, sin órdenes)", "",
              ("Regla de LAB-74 (pasó en 2022–24: +83 pb/mes netos, p 0,014; 2016–21 +58 pb): 6 sesiones antes del fin de mes, "
              "si SPY le ganó a TLT en el mes, apostar lo contrario las 5 sesiones finales (y al revés). Solo se anota y califica."),
              "", f"Próxima señal: cierre del {senal:%d-%m-%Y} (sale el {fin:%d-%m-%Y}). Actualizado {hoy:%d-%m-%Y}.", ""]
    for r in abiertos:
        lineas.append(f"**Abierta:** {r['mes']}: {r['posicion']} desde el cierre del {r['senal']} hasta el {r['fin']} "
                      f"(el mes iba {r['mtd_pb']:+.0f} pb a favor de {'SPY' if r['mtd_pb'] > 0 else 'TLT'}).")
    if hechos:
        tot = sum(r["resultado_pb"] for r in hechos)
        lineas += ["", (f"Meses calificados: {len(hechos)}, total {tot:+.0f} pb netos, aciertos "
                       f"{sum(r['resultado_pb'] > 0 for r in hechos)}/{len(hechos)}."), "",
                   "| mes | posición | mes iba (pb) | resultado neto (pb) |", "|---|---|---:|---:|"]
        lineas += [f"| {r['mes']} | {r['posicion']} | {r['mtd_pb']:+.0f} | {r['resultado_pb']:+.1f} |" for r in hechos]
    return "\n".join([*lineas, ""])


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ahora = datetime.now(UTC)
    hoy = pd.Timestamp(ahora).tz_convert("America/New_York").date()
    c = cierres(hoy - timedelta(days=70), ahora)
    reg = calificar(anotar(leer(), c, hoy, ahora.isoformat(timespec="seconds")), c)
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in reg), encoding="utf-8")
    INFORME.write_text(informe(reg, hoy), encoding="utf-8")
    print(INFORME.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
