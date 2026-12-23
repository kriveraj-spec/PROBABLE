"""Cuenta paper: rebalanceo de fin de mes (LAB-74 pasó, L68) con su placebo. Dinero simulado.

`rebalanceo_pares` (LAB-75 T3 pasó): la misma regla en QQQ−TLT, IWM−TLT, EFA−TLT y SPY−IEF, US$ 1.500 por pata.
`rebalanceo_fin_mes`: a las 15:30–16:00 NY de la sesión que está 6 antes del último día de bolsa del mes, mira
SPY − TLT del mes (desde el cierre del mes anterior hasta el último precio) y toma la posición contraria con
CAPITAL por pata: si las acciones iban ganando, compra TLT y vende SPY en corto; si iban perdiendo, al revés.
Cierra todo a las 15:30 del último día del mes. `rebalanceo_placebo` aplica la misma regla 10 sesiones antes (mitad
de mes; `rebalanceo_pares_placebo` igual para los pares): si gana lo mismo, el fin de mes no aporta nada. Mismas garantías que `cuenta_paper` (clave PK, PARAR_PAPER).

Uso: uv run python -m herramientas.paper_rebalanceo [--enviar]"""

from __future__ import annotations

import argparse
import json
import os
import sys
import uuid
from datetime import date, datetime, timedelta
from datetime import time as hora
from zoneinfo import ZoneInfo

import pandas as pd

from herramientas import cuenta_paper as cp
from herramientas.lab4 import RAIZ
from herramientas.paper_fomc import sesiones

NY = ZoneInfo("America/New_York")
CAPITAL = 3_000.0  # por pata
DIARIO = RAIZ / "salidas" / "paper_rebalanceo.jsonl"
RESUMEN = RAIZ / "coordinacion" / "Paper_rebalanceo.md"
ACTIVO_DESDE = date(2026, 12, 21)
CIERRE, CIERRE_FIN = hora(15, 30), hora(16, 0)
DIAS, PLACEBO = 5, 10
# (acciones, bonos, US$ por pata) por estrategia
PARES = {"rebalanceo_fin_mes": [("SPY", "TLT", CAPITAL)],
         "rebalanceo_pares": [("QQQ", "TLT", 1_500.0), ("IWM", "TLT", 1_500.0), ("EFA", "TLT", 1_500.0), ("SPY", "IEF", 1_500.0)]}
SIMBOLOS = sorted({x for v in PARES.values() for a, b, _ in v for x in (a, b)})
# Tope de TLT (LAB-84: las señales juntas llegaron a poner 75 % de la cuenta en bonos). Rivera, 23-dic: «haz lo que creas
# necesario». Desde la señal de enero, la suma de patas en TLT del día de entrada no pasa de TOPE_TLT; todas las patas
# de ese día se achican en la misma proporción para no cambiar la apuesta, solo su tamaño.
TOPE_TLT, TOPE_DESDE = 6_000.0, date(2027, 1, 1)


def escala(hoy: date) -> float:
    """Factor de tamaño de las patas que entran `hoy` (1 antes de TOPE_DESDE)."""
    if hoy < TOPE_DESDE:
        return 1.0
    tlt = sum(cap for v in PARES.values() for _, b, cap in v if b == "TLT")
    return min(1.0, TOPE_TLT / tlt) if tlt else 1.0


def libro(estrategia: str) -> str:
    """Estrategia real a la que pertenece una ventana (la del placebo usa los mismos pares)."""
    return {"rebalanceo_placebo": "rebalanceo_fin_mes", "rebalanceo_pares_placebo": "rebalanceo_pares"}.get(estrategia, estrategia)


def plan(hoy: date) -> list[dict]:
    """Ventanas del mes de `hoy` con sesiones reales del NYSE."""
    ini = date(hoy.year, hoy.month, 1)
    fin = (pd.Timestamp(ini) + pd.offsets.MonthEnd(0)).date()
    s = sesiones(ini, fin)
    out = []
    for real, placebo in (("rebalanceo_fin_mes", "rebalanceo_placebo"), ("rebalanceo_pares", "rebalanceo_pares_placebo")):
        out.append({"estrategia": real, "entrada": s[-DIAS - 1], "salida": s[-1]})
        if len(s) > DIAS + 1 + PLACEBO:
            out.append({"estrategia": placebo, "entrada": s[-DIAS - 1 - PLACEBO], "salida": s[-1 - PLACEBO]})
    return [p for p in out if p["entrada"] >= ACTIVO_DESDE]


def leer() -> list[dict]:
    return [json.loads(x) for x in DIARIO.read_text(encoding="utf-8").splitlines() if x.strip()] if DIARIO.exists() else []


def guardar(ops: list[dict]) -> None:
    DIARIO.parent.mkdir(exist_ok=True)
    DIARIO.write_text("".join(json.dumps(o) + "\n" for o in ops), encoding="utf-8")


def abiertas(ops: list[dict] | None = None) -> dict[str, float]:
    """Acciones abiertas por símbolo con signo (corto en negativo) para que la cuenta diaria no las tome por descuadre."""
    total: dict[str, float] = {}
    for o in ops if ops is not None else leer():
        if o.get("cantidad") and o.get("entrada_id") and "salida_id" not in o:
            total[o["simbolo"]] = total.get(o["simbolo"], 0.0) + o["lado"] * o["cantidad"]
    return total


def direccion(mtd: float, acciones: str = "SPY", bonos: str = "TLT") -> dict[str, int]:
    """+1 compra, −1 corto. Si las acciones le ganaron a los bonos en el mes (mtd > 0): largo bonos, corto acciones."""
    return {bonos: 1, acciones: -1} if mtd > 0 else {bonos: -1, acciones: 1}


def _orden(cli, simbolo: str, cantidad: float, compra: bool) -> str:
    from alpaca.trading.enums import OrderSide, TimeInForce
    from alpaca.trading.requests import MarketOrderRequest
    r = cli.submit_order(MarketOrderRequest(symbol=simbolo, qty=cantidad, time_in_force=TimeInForce.DAY,
                                            side=OrderSide.BUY if compra else OrderSide.SELL,
                                            client_order_id=f"probable-h-reb-{uuid.uuid4().hex[:12]}"))
    return str(r.id)


def paso(cli, ahora: datetime, enviar: bool, planes: list[dict], precios: dict[str, float],
         base: dict[str, float]) -> list[str]:
    """Una revisión: cierra lo vencido, abre la ventana de hoy y completa precios. `base`: cierre del mes anterior."""
    ny = ahora.astimezone(NY)
    hoy, t = ny.date(), ny.time()
    ops, hecho = leer(), []
    for o in ops:
        if "salida_id" in o or not o.get("entrada_id"):
            continue
        prevista = date.fromisoformat(o["salida_prevista"])
        if (hoy == prevista and t >= CIERRE) or hoy > prevista:
            o["salida_hora"], o["tardia"] = ny.isoformat(), hoy > prevista
            if enviar:
                o["salida_id"] = _orden(cli, o["simbolo"], o["cantidad"], compra=o["lado"] < 0)
                guardar(ops)
            hecho.append(f"cierra {o['cantidad']} {o['simbolo']} ({o['estrategia']})")
    for p in planes:
        if hoy != p["entrada"] or not CIERRE <= t < CIERRE_FIN:
            continue
        if any(o["estrategia"] == p["estrategia"] and o["fecha"] == hoy.isoformat() for o in ops):
            continue
        for a, b, cap in PARES[libro(p["estrategia"])]:
            if not all(precios.get(x) and base.get(x) for x in (a, b)):
                hecho.append(f"faltan precios de {a}/{b}: no entra")
                continue
            mtd = (precios[a] / base[a] - 1) - (precios[b] / base[b] - 1)
            for s, lado in direccion(mtd, a, b).items():
                q = int(cap * escala(hoy) // precios[s])  # enteras: el corto no admite fracciones
                o = {"fecha": hoy.isoformat(), "estrategia": p["estrategia"], "par": f"{a}−{b}", "simbolo": s, "lado": lado, "cantidad": q,
                     "mtd_pb": round(1e4 * mtd, 1), "senal_precio": precios[s], "entrada_hora": ny.isoformat(),
                     "salida_prevista": p["salida"].isoformat()}
                ops.append(o)
                if enviar and q > 0:
                    try:
                        o["entrada_id"] = _orden(cli, s, q, compra=lado > 0)
                    except Exception as e:  # noqa: BLE001 — Alpaca puede rechazar (p. ej. corto sin acciones prestables)
                        o["error"] = str(e)[:200]
                        hecho.append(f"orden rechazada {s}: {o['error']}")
                    guardar(ops)
                hecho.append(f"{'compra' if lado > 0 else 'vende en corto'} {q} {s} ({p['estrategia']}, mes {1e4 * mtd:+.0f} pb)")
    for o in ops:
        for clave, pid in (("precio_entrada", "entrada_id"), ("precio_salida", "salida_id")):
            if o.get(pid) and o.get(clave) is None:
                try:
                    r = cli.get_order_by_id(o[pid])
                except Exception as e:  # noqa: BLE001 — se reintenta en la próxima corrida
                    hecho.append(f"precio de {o[pid]} aún no disponible ({e})")
                    continue
                o[clave] = float(r.filled_avg_price) if r.filled_avg_price else None
    if enviar:
        guardar(ops)
    return hecho


def resultados(ops: list[dict]) -> pd.DataFrame:
    """Dólares por operación cerrada (las dos patas sumadas)."""
    filas = [{"estrategia": o["estrategia"], "fecha": o["fecha"], "usd": o["lado"] * o["cantidad"] * (o["precio_salida"] - o["precio_entrada"]),
              "tardia": bool(o.get("tardia"))} for o in ops if o.get("precio_entrada") and o.get("precio_salida")]
    if not filas:
        return pd.DataFrame(columns=["estrategia", "fecha", "usd", "tardia"])
    return pd.DataFrame(filas).groupby(["estrategia", "fecha"], as_index=False).agg(usd=("usd", "sum"), tardia=("tardia", "max"))


def informe(ops: list[dict]) -> str:
    r = resultados(ops)
    lineas = ["# Cuenta paper: rebalanceo de fin de mes (LAB-74)", "",
              (f"Generado por `herramientas/paper_rebalanceo.py`. Dinero simulado, desde {ACTIVO_DESDE}. SPY−TLT US$ {CAPITAL:,.0f} por pata; "
              "4 pares más (LAB-75) US$ 1.500 por pata."), ""]
    abiertas_ = [o for o in ops if o.get("entrada_id") and "salida_id" not in o]
    for o in abiertas_:
        lineas.append(f"- Abierta: {'largo' if o['lado'] > 0 else 'corto'} {o['cantidad']} {o['simbolo']} ({o['estrategia']}) "
                      f"hasta el {o['salida_prevista']}.")
    if r.empty:
        return "\n".join([*lineas, "", "Aún sin operaciones cerradas.", ""])
    lineas += ["", "| estrategia | entrada | US$ | tardía |", "|---|---|---:|---|"]
    lineas += [f"| {x.estrategia} | {x.fecha} | {x.usd:+,.2f} | {'sí' if x.tardia else 'no'} |" for x in r.itertuples()]
    return "\n".join([*lineas, ""])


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
    planes = plan(ahora.date())
    pendiente = any(o.get("entrada_id") and "salida_id" not in o for o in leer())
    if not pendiente and not any(p["entrada"] == ahora.date() for p in planes):
        print("Hoy no toca nada.")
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
    ult = datos.get_stock_latest_trade(StockLatestTradeRequest(symbol_or_symbols=SIMBOLOS, feed="iex"))
    precios = {s: float(ult[s].price) for s in SIMBOLOS if s in ult}
    ini = date(ahora.year, ahora.month, 1)
    b = datos.get_stock_bars(StockBarsRequest(symbol_or_symbols=SIMBOLOS, timeframe=TimeFrame.Day,
                                              start=datetime.combine(ini - timedelta(days=10), hora(0), NY),
                                              end=datetime.combine(ini, hora(0), NY), feed=DataFeed.SIP,
                                              adjustment=Adjustment.ALL)).df.reset_index()
    base = {s: float(g.sort_values("timestamp").close.iloc[-1]) for s, g in b.groupby("symbol")}
    for h in paso(cli, ahora, args.enviar, planes, precios, base):
        print(h)
    if args.enviar:
        RESUMEN.write_text(informe(leer()), encoding="utf-8")


if __name__ == "__main__":
    main()
