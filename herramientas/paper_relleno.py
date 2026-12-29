"""Cuenta paper de siempre: el dinero que ningún libro usa trabaja en VOO. Dinero simulado.

Rivera (29-dic-2026): «las 2 cuentas siempre operando, siempre con todo el dinero». Este libro va aparte para no tocar las
reglas ni la comparación de los demás. Usa VOO, que sigue el mismo índice que SPY, porque los otros libros compran y venden
SPY y Alpaca rechaza órdenes opuestas en un mismo símbolo. Corre después de todos ellos, en cada pasada con la bolsa abierta:
lleva lo invertido hasta el TOPE del patrimonio, y si otro libro pide dinero, vende. Las posiciones en corto cuentan como
dinero usado, así no hay deuda.

Mismas garantías que `cuenta_paper` (clave PK, PARAR_PAPER). Uso: uv run python -m herramientas.paper_relleno [--enviar]"""

from __future__ import annotations

import argparse
import json
import os
import sys
import uuid
from datetime import datetime
from datetime import time as hora
from zoneinfo import ZoneInfo

from herramientas import cuenta_paper as cp
from herramientas.lab4 import RAIZ

NY = ZoneInfo("America/New_York")
SIMBOLO = "VOO"
TOPE, BANDA = 0.95, 0.01  # del patrimonio: hasta dónde llena / lo que tiene que faltar o sobrar para moverse
HASTA = hora(15, 50)  # después ya no compra: en los últimos minutos el precio se aleja
DIARIO = RAIZ / "salidas" / "paper_relleno.jsonl"


def leer() -> list[dict]:
    return [json.loads(x) for x in DIARIO.read_text(encoding="utf-8").splitlines() if x.strip()] if DIARIO.exists() else []


def guardar(ops: list[dict]) -> None:
    DIARIO.parent.mkdir(exist_ok=True)
    DIARIO.write_text("".join(json.dumps(o, ensure_ascii=False) + "\n" for o in ops), encoding="utf-8")


def paso(cli, ahora: datetime, enviar: bool, precio: float) -> list[str]:
    ops, hecho = leer(), []
    for o in ops:  # lo que de verdad se llenó
        if o.get("orden_id") and o.get("precio") is None:
            r = cli.get_order_by_id(o["orden_id"])
            o["precio"] = float(r.filled_avg_price) if r.filled_avg_price else None
            o["llenada"] = float(r.filled_qty or 0) * (1 if o["cantidad"] > 0 else -1)
    if any(o.symbol == SIMBOLO for o in cli.get_orders()):
        return ["la orden anterior de VOO sigue viva: espero"]
    patrimonio = float(cli.get_account().equity)
    posiciones = cli.get_all_positions()
    tengo = sum(float(p.qty) for p in posiciones if p.symbol == SIMBOLO)
    usado = sum(abs(float(p.market_value)) for p in posiciones if p.symbol != SIMBOLO)
    meta = max(TOPE * patrimonio - usado, 0.0)
    falta = meta - tengo * precio
    q = cp.fraccion(falta / precio)
    q = max(q, -tengo)
    if abs(falta) >= BANDA * patrimonio and q and (falta < 0 or ahora.astimezone(NY).time() < HASTA):
        o = {"hora": ahora.astimezone(NY).isoformat(timespec="seconds"), "simbolo": SIMBOLO, "cantidad": q, "senal_precio": precio, "precio": None,
             "patrimonio": round(patrimonio, 2), "usado_por_otros": round(usado, 2)}
        if enviar:
            from alpaca.trading.enums import OrderSide, TimeInForce
            from alpaca.trading.requests import MarketOrderRequest
            try:
                r = cli.submit_order(MarketOrderRequest(symbol=SIMBOLO, qty=abs(q), time_in_force=TimeInForce.DAY,
                                                        side=OrderSide.BUY if q > 0 else OrderSide.SELL,
                                                        client_order_id=f"probable-h-relleno-{uuid.uuid4().hex[:12]}"))
                o["orden_id"] = str(r.id)
            except Exception as e:  # noqa: BLE001 — se anota y se reintenta en la próxima pasada
                o["error"] = str(e)[:200]
        ops.append(o)
        hecho.append(f"{'compra' if q > 0 else 'vende'} {abs(q)} VOO: los demás libros usan US$ {usado:,.0f} de {patrimonio:,.0f}")
    else:
        hecho.append(f"nada que mover: los demás libros usan US$ {usado:,.0f} de {patrimonio:,.0f} y VOO tiene {tengo * precio:,.0f}")
    if enviar:
        guardar(ops)
    return hecho


def resultado(ops: list[dict], precio_ahora: float) -> float:
    """US$ ganados por este libro."""
    return float(sum(o["llenada"] * (precio_ahora - o["precio"]) for o in ops if o.get("precio")))


def main(argv: list[str] | None = None) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--enviar", action="store_true")
    args = ap.parse_args(argv if argv is not None else sys.argv[1:])
    if cp.PARAR.exists():
        return print(f"Detenido: existe {cp.PARAR}")
    if args.enviar and cp.nube_activa():
        return print("La cuenta paper la opera la nube (rama estado-paper): la laptop no manda órdenes.")
    cli = cp.cliente_paper()
    if not cli.get_clock().is_open:
        return print("Mercado cerrado.")
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockLatestTradeRequest
    datos = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    precio = float(datos.get_stock_latest_trade(StockLatestTradeRequest(symbol_or_symbols=SIMBOLO, feed="iex"))[SIMBOLO].price)
    for h in paso(cli, datetime.now(NY), args.enviar, precio):
        print(h)
    print(f"El relleno va US$ {resultado(leer(), precio):+,.2f}")
    return None


if __name__ == "__main__":
    main()
