"""Vigilancia en vivo (simulada) del cambio de mes TOM_-4_+3 en 8 ETF de acciones. Uso:
    uv run python -m herramientas.vigilar_tom

Descarga solo barras diarias desde el 2026-12-09 (nunca el bloque sellado 2025-01-02 …
2026-12-08), calcula cada ventana completa, la compara con la referencia histórica fija de
Stooq ≤ 2024 y actualiza la prueba secuencial (probable/monitor.py). No opera.
Registro local: datos/vigilancia/tom.jsonl. Resumen versionable: coordinacion/Vigilancia_TOM.md."""

import math
import os
import sys
from datetime import UTC, datetime, timedelta

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal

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


def observaciones(cierres: pd.DataFrame, ref: pd.Series) -> list[monitor.Observacion]:
    """Siete rendimientos requieren ocho cierres NYSE, incluidos los días sin datos."""
    if cierres.empty:
        return []
    if cierres.index.has_duplicates or cierres.columns.has_duplicates:
        raise ValueError("sesiones o símbolos duplicados")
    if cierres.index.min().date() < monitor.INICIO_VIGILANCIA:
        raise ValueError("cierre en el periodo sellado")
    cal = mcal.get_calendar("NYSE").schedule(monitor.INICIO_VIGILANCIA, cierres.index.max().date())
    dias = pd.DatetimeIndex(cal.index).tz_localize(None)
    precios = cierres.reindex(index=dias, columns=ACCIONES).astype(float)
    meses = dias.to_period("M")
    resultado = []
    for cambio in np.flatnonzero(meses[1:] != meses[:-1]) + 1:
        inicio, fin = cambio - V.antes, cambio + V.despues - 1
        if inicio < 1 or fin >= len(dias):
            continue
        ventana = precios.iloc[inicio - 1:fin + 1]
        excesos = []
        for simbolo in ACCIONES:
            serie = ventana[simbolo]
            if not np.isfinite(serie).all() or (serie <= 0).any():
                continue
            costo = lab.costo_lado(simbolo)
            neto = (serie.iloc[-1] / serie.iloc[0]) * (1 - costo) / (1 + costo) - 1
            excesos.append(neto - ref[simbolo])
        if not excesos:
            raise ValueError(f"ventana sin datos completos hasta {dias[fin].date()}")
        resultado.append(monitor.Observacion(dias[inicio].date(), dias[fin].date(),
                         float(np.mean(excesos)), len(excesos), len(ACCIONES)))
    return resultado


def actualizar(v, nuevas, ruta):
    """Conserva el prefijo existente y avisa únicamente de novedades confirmadas."""
    v.cargar(ruta)
    previas = list(v.observaciones)
    if len(nuevas) < len(previas):
        raise ValueError("descarga truncada, se conserva la bitácora anterior")
    for vieja, nueva in zip(previas, nuevas[:len(previas)], strict=True):
        if (vieja.fecha_inicio != nueva.fecha_inicio or vieja.fecha_fin != nueva.fecha_fin
                or vieja.completos != nueva.completos or vieja.esperados != nueva.esperados
                or not math.isclose(vieja.x, nueva.x, rel_tol=0, abs_tol=1e-10)):
            raise ValueError(f"revisión histórica en {vieja.fecha_fin}, se requiere conciliación")
    alertas = []
    for o in nuevas[len(previas):]:
        if o.completos != o.esperados:
            raise ValueError(f"ventana incompleta hasta {o.fecha_fin}, se conserva la bitácora")
        if not v.estado().startswith("sin decisión"):
            break
        alertas.extend(v.agregar(o))
    if len(v.observaciones) > len(previas):
        v.guardar(ruta)
    return alertas


def cerradas(cierres, corte, simbolos=None):
    """El corte ya descuenta el retraso del proveedor. Incluye cierres anticipados."""
    if cierres.empty:
        return cierres
    cal = mcal.get_calendar("NYSE").schedule(monitor.INICIO_VIGILANCIA, corte.date())
    dias = cal.index[cal.market_close <= corte]
    return cierres.reindex(index=dias, columns=simbolos or ACCIONES)


def descargar(simbolos: list[str] | None = None, campo: str = "close", dividendos: bool = True) -> pd.DataFrame:
    """Barras diarias desde el inicio de la vigilancia; `campo`: close (por defecto) u open. Sin `dividendos`, el precio que
    se vio ese día (solo ajustado por divisiones de acciones)."""
    simbolos = simbolos or ACCIONES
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
    from herramientas.red import reintentar
    pedido = StockBarsRequest(symbol_or_symbols=simbolos, timeframe=TimeFrame.Day, start=inicio, end=fin,
                              feed=DataFeed.SIP, adjustment=Adjustment.ALL if dividendos else Adjustment.SPLIT)
    df = reintentar(lambda: cliente.get_stock_bars(pedido)).df.reset_index()
    if df.empty:
        raise ValueError("descarga vacía, se conserva la bitácora")
    df["sesion"] = pd.to_datetime(df["timestamp"].dt.tz_convert("America/New_York").dt.date)
    cierres = df.pivot(index="sesion", columns="symbol", values=campo).sort_index()
    if cierres.index.min().date() < monitor.INICIO_VIGILANCIA:
        raise ValueError("se recibieron datos del bloque sellado")
    return cerradas(cierres, fin, simbolos)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ref, sigma = referencias()
    v = monitor.Vigilancia("LAB-6-TOM", DELTA, sigma)
    cierres = descargar()
    nuevas = observaciones(cierres, ref) if not cierres.empty else []
    for a in actualizar(v, nuevas, LEDGER):
        print("ALERTA:", a)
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
