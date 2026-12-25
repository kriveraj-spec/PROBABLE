"""Cuenta paper: la BASE de «PROBABLE real», siempre invertida en SPY. Dinero simulado.

Rivera (20-dic-2026): «quiero algo que funcione ya, que no use el esperar». Por eso el estado por defecto no es
efectivo sino el índice: CAPITAL en SPY todo el tiempo. Defensa de tendencia larga (lo que convergió LAB-70: «comprado
salvo tendencia larga rota»): si la media de 50 sesiones de SPY está por debajo de la de 200, la base baja a la mitad.
Las tres señales de evento (`paper_fomc`, `paper_subastas`, `paper_rebalanceo`) mueven la posición encima de esta base.

Una revisión al día entre 15:30 y 16:00 NY: ajusta a la meta si se aparta más de BANDA del capital.
Mismas garantías que `cuenta_paper` (clave PK, PARAR_PAPER).

Uso: uv run python -m herramientas.paper_base [--enviar]"""

from __future__ import annotations

import argparse
import json
import os
import sys
import uuid
from datetime import datetime, timedelta
from datetime import time as hora
from zoneinfo import ZoneInfo

import numpy as np

from herramientas import cuenta_paper as cp
from herramientas.lab4 import RAIZ

NY = ZoneInfo("America/New_York")
SIMBOLO = "SPY"
CAPITAL = 12_000.0
DEFENSA = 0.5  # exposición con la tendencia larga rota
BANDA = 0.05   # no se ajusta por diferencias menores al 5 % del capital
DIARIO = RAIZ / "salidas" / "paper_base.jsonl"
DESDE, HASTA = hora(15, 30), hora(16, 0)


def leer() -> list[dict]:
    return [json.loads(x) for x in DIARIO.read_text(encoding="utf-8").splitlines() if x.strip()] if DIARIO.exists() else []


def guardar(ops: list[dict]) -> None:
    DIARIO.parent.mkdir(exist_ok=True)
    DIARIO.write_text("".join(json.dumps(o) + "\n" for o in ops), encoding="utf-8")


def abiertas(ops: list[dict] | None = None) -> dict[str, float]:
    """Acciones de SPY de la base (para que la cuenta diaria no las tome por descuadre)."""
    q = sum(o["cantidad"] for o in (ops if ops is not None else leer()) if o.get("orden_id"))
    return {SIMBOLO: round(q, 3)} if q else {}


def exposicion(cierres: np.ndarray) -> tuple[float, str]:
    """1 con tendencia larga sana (media 50 ≥ media 200), DEFENSA si está rota. Sin 200 cierres: 1."""
    if len(cierres) < 200:
        return 1.0, "sin historia suficiente: base completa"
    m50, m200 = float(np.mean(cierres[-50:])), float(np.mean(cierres[-200:]))
    if m50 >= m200:
        return 1.0, f"tendencia larga sana (media 50 {m50:.2f} ≥ media 200 {m200:.2f})"
    return DEFENSA, f"tendencia larga rota (media 50 {m50:.2f} < media 200 {m200:.2f}): base a la mitad"


def cerradas(barras, hoy) -> np.ndarray:
    """Cierres de sesiones anteriores a `hoy` (hora de Nueva York). Alpaca incluye el extremo `end` y la barra diaria lleva
    fecha 00:00 NY: sin este filtro entraba la barra a medias de hoy en las medias (mismo fallo que el PR 260)."""
    dias = barras.index.get_level_values("timestamp").tz_convert(NY).date
    return barras.close.to_numpy(dtype=float)[dias < hoy]


def paso(cli, ahora: datetime, enviar: bool, precio: float, cierres: np.ndarray) -> list[str]:
    ny = ahora.astimezone(NY)
    hoy, t = ny.date(), ny.time()
    ops, hecho = leer(), []
    for o in ops:  # precios de ejecución
        if o.get("orden_id") and o.get("precio") is None:
            try:
                r = cli.get_order_by_id(o["orden_id"])
                o["precio"] = float(r.filled_avg_price) if r.filled_avg_price else None
            except Exception as e:  # noqa: BLE001
                hecho.append(f"precio de {o['orden_id']} aún no disponible ({e})")
    if DESDE <= t < HASTA and not any(o["fecha"] == hoy.isoformat() for o in ops):
        expo, motivo = exposicion(cierres)
        meta = cp.fraccion(CAPITAL * expo / precio)
        actual = abiertas(ops).get(SIMBOLO, 0.0)
        dif = round(meta - actual, 3)
        if abs(dif) * precio >= BANDA * CAPITAL:
            o = {"fecha": hoy.isoformat(), "hora": ny.isoformat(), "simbolo": SIMBOLO, "cantidad": dif,
                 "exposicion": expo, "motivo": motivo, "senal_precio": precio}
            if enviar:
                from alpaca.trading.enums import OrderSide, TimeInForce
                from alpaca.trading.requests import MarketOrderRequest
                try:
                    r = cli.submit_order(MarketOrderRequest(
                        symbol=SIMBOLO, qty=abs(dif), time_in_force=TimeInForce.DAY,
                        side=OrderSide.BUY if dif > 0 else OrderSide.SELL,
                        client_order_id=f"probable-h-base-{uuid.uuid4().hex[:12]}"))
                    o["orden_id"] = str(r.id)
                except Exception as e:  # noqa: BLE001
                    o["error"] = str(e)[:200]
            ops.append(o)
            hecho.append(f"{'compra' if dif > 0 else 'vende'} {abs(dif)} SPY (base al {expo:.0%}: {motivo})")
        else:
            hecho.append(f"base en su meta ({actual} SPY, {expo:.0%}): nada que ajustar")
    if enviar:
        guardar(ops)
    return hecho


def resultado(ops: list[dict], precio_ahora: float) -> float:
    """US$ ganados por la base: valor actual menos lo pagado (ventas restan)."""
    llenas = [o for o in ops if o.get("orden_id") and o.get("precio")]
    return float(sum(o["cantidad"] * (precio_ahora - o["precio"]) for o in llenas))


def main(argv: list[str] | None = None) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--enviar", action="store_true")
    args = ap.parse_args(argv if argv is not None else sys.argv[1:])
    if cp.PARAR.exists():
        print(f"Detenido: existe {cp.PARAR}")
        return
    if args.enviar and cp.nube_activa():
        print("La cuenta paper la opera la nube (rama estado-paper): la laptop no manda órdenes.")
        return
    ahora = datetime.now(NY)
    t = ahora.time()
    if not DESDE <= t < HASTA and not any(o.get("orden_id") and o.get("precio") is None for o in leer()):
        print("Fuera de la ventana de la base (15:30–16:00 NY).")
        return
    cli = cp.cliente_paper()
    if not cli.get_clock().is_open:
        print("Mercado cerrado.")
        return
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest, StockLatestTradeRequest
    from alpaca.data.timeframe import TimeFrame
    datos = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    precio = float(datos.get_stock_latest_trade(StockLatestTradeRequest(symbol_or_symbols=SIMBOLO, feed="iex"))[SIMBOLO].price)
    hoy = ahora.date()
    b = datos.get_stock_bars(StockBarsRequest(symbol_or_symbols=SIMBOLO, timeframe=TimeFrame.Day,
                                              start=datetime.combine(hoy - timedelta(days=420), hora(0), NY),
                                              end=datetime.combine(hoy, hora(0), NY), feed=DataFeed.SIP,
                                              adjustment=Adjustment.ALL)).df
    for h in paso(cli, ahora, args.enviar, precio, cerradas(b, hoy)):
        print(h)


if __name__ == "__main__":
    main()
