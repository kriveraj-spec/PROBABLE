"""LAB-28: vigila en vivo la regla de LAB-27 con reportes publicados desde el inicio de la vigilancia.
Guarda los eventos en salidas/reportes_vivo.jsonl (sin versionar) y solo cuenta eventos en
coordinacion/Reportes_vivo.md: el resultado no se mira hasta la evaluación pre-registrada (300 eventos o 2028-12-31).
Uso: uv run python -m herramientas.vigilar_reportes"""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime

import pandas as pd

from herramientas import activos, lab27
from herramientas.lab4 import RAIZ
from herramientas.lab24 import _edgar
from probable import monitor

DIARIO = RAIZ / "salidas" / "reportes_vivo.jsonl"
RESUMEN = RAIZ / "coordinacion" / "Reportes_vivo.md"
EVALUAR_CON, EVALUAR_EN = 300, "2028-12-31"


def reportes_nuevos(tickers: list[str]) -> dict[str, list[str]]:
    salida = {}
    for t in tickers:
        r = _edgar(f"https://data.sec.gov/submissions/CIK{lab27.CIK[t]:010d}.json")["filings"]["recent"]
        salida[t] = sorted({f for f, fm, it in zip(r["filingDate"], r["form"], r["items"])
                            if fm.startswith("8-K") and "2.02" in it and f >= str(monitor.INICIO_VIGILANCIA)})
    return salida


def cierres_vivos(tickers: list[str]) -> pd.DataFrame:
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame

    from herramientas.red import reintentar
    acc, _ = activos._clientes()
    inicio = datetime.combine(monitor.INICIO_VIGILANCIA, datetime.min.time(), UTC)
    df = reintentar(lambda: acc.get_stock_bars(StockBarsRequest(symbol_or_symbols=[*tickers, "SPY"], timeframe=TimeFrame.Day,
                                                                start=inicio, feed=DataFeed.SIP, adjustment=Adjustment.ALL))).df
    if df.empty:
        return pd.DataFrame()
    df = df.reset_index()
    if pd.to_datetime(df["timestamp"]).min().date() < monitor.INICIO_VIGILANCIA:
        raise ValueError("se recibieron datos del bloque sellado")
    df["fecha"] = pd.to_datetime(df["timestamp"]).dt.tz_localize(None).dt.normalize()
    return df.pivot_table(index="fecha", columns="symbol", values="close")


def actualizar(reps: dict[str, list[str]], c: pd.DataFrame) -> list[dict]:
    """Un registro por reporte: reacción (si ya hay 2 sesiones), señal y CAR a 20 sesiones (si ya maduró)."""
    filas = []
    for t, fechas in reps.items():
        if t not in c or "SPY" not in c:
            continue
        d = c[[t, "SPY"]].dropna()
        idx = d.index
        for f in fechas:
            i = idx.searchsorted(pd.Timestamp(f))
            ev = {"ticker": t, "reporte": f}
            if 1 <= i and i + 1 < len(idx):
                a, m = d[t].to_numpy(), d["SPY"].to_numpy()
                ear = float((a[i + 1] / a[i - 1] - 1) - (m[i + 1] / m[i - 1] - 1))
                senal = 1 if ear > lab27.UMBRAL else (-1 if ear < -lab27.UMBRAL else 0)
                ev.update(reaccion=ear, senal=senal, desde=str(idx[i + 1].date()))
                if senal and i + 1 + lab27.DIAS < len(idx):
                    car = float((a[i + 1 + lab27.DIAS] / a[i + 1] - 1) - (m[i + 1 + lab27.DIAS] / m[i + 1] - 1))
                    ev.update(car=car, neto=senal * car - lab27.COSTO)
            elif i < 1:
                ev["nota"] = "sin cierre previo dentro de la vigilancia"
            filas.append(ev)
    return filas


def activas(diario: list[dict]) -> dict[str, dict]:
    """Señales vigentes (con reacción fuerte y aún sin cumplir las 20 sesiones), por ticker."""
    return {e["ticker"]: e for e in diario if e.get("senal") and "car" not in e}


def leer() -> list[dict]:
    return [json.loads(x) for x in DIARIO.read_text(encoding="utf-8").splitlines() if x.strip()] if DIARIO.exists() else []


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    tickers = list(lab27.reportes())  # solo CIK verificados (caché de LAB-27)
    reps = reportes_nuevos(tickers)
    c = cierres_vivos(tickers) if any(reps.values()) else pd.DataFrame()
    diario = actualizar(reps, c) if not c.empty else []
    DIARIO.parent.mkdir(exist_ok=True)
    DIARIO.write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in diario), encoding="utf-8")
    con = [e for e in diario if e.get("senal")]
    maduros = [e for e in con if "car" in e]
    texto = ["# LAB-28 · vigilancia en vivo de reportes", "",
             ("Generado por `herramientas/vigilar_reportes.py`. Solo se cuentan eventos: el resultado no se mira hasta la "
             f"evaluación pre-registrada ({EVALUAR_CON} eventos con señal o el {EVALUAR_EN})."), "",
             f"- Reportes desde el {monitor.INICIO_VIGILANCIA}: {sum(len(v) for v in reps.values())}.",
             f"- Con reacción mayor a 3 %: {len(con)} ({sum(e['senal'] > 0 for e in con)} al alza, {sum(e['senal'] < 0 for e in con)} a la baja).",
             f"- Ya cumplieron las 20 sesiones: {len(maduros)} de {EVALUAR_CON}.", ""]
    RESUMEN.write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
