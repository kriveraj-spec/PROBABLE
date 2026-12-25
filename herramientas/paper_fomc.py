"""Cuenta paper: deriva previa al anuncio de la Fed (LAB-44, H2) con su placebo.

`fomc_previa` compra SPY, QQQ, IWM y DIA (CAPITAL repartido) a partir de las 14:00 NY de la víspera de cada
reunión de la Fed y vende a partir de las 13:30 del día del anuncio (antes del comunicado de las 14:00).
`fomc_placebo` hace lo mismo una semana antes (5 sesiones), en días sin anuncio: si gana lo mismo, la deriva
previa no aporta nada. Solo dinero simulado; mismas garantías que `cuenta_paper` (clave PK, PARAR_PAPER).
Empieza el ACTIVO_DESDE (21-dic-2026, adelantado a pedido de Rivera).

Uso: uv run python -m herramientas.paper_fomc [--enviar]"""

from __future__ import annotations

import argparse
import json
import sys
import uuid
from datetime import date, datetime, timedelta
from datetime import time as hora
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from herramientas import cuenta_paper as cp
from herramientas import orden_neta
from herramientas.lab4 import RAIZ
from probable import calendario

NY = ZoneInfo("America/New_York")
CAPITAL = 6_000.0
SIMBOLOS = ("SPY", "QQQ", "IWM", "DIA")
DIARIO = RAIZ / "salidas" / "paper_fomc.jsonl"
RESUMEN = RAIZ / "coordinacion" / "Paper_fomc.md"
ACTIVO_DESDE = date(2026, 12, 21)  # Rivera 20-dic: «que ya funcione» → libro «PROBABLE real» con las 3 señales que pasaron
ENTRADA, ENTRADA_FIN, SALIDA = hora(14, 0), hora(15, 30), hora(13, 30)
PLACEBO_SESIONES = 5


def sesiones(desde: date, hasta: date) -> list[date]:
    import pandas_market_calendars as mcal
    return [d.date() for d in mcal.get_calendar("XNYS").schedule(desde, hasta).index]


def plan(fomc: list[date], ses: list[date]) -> list[dict]:
    """(estrategia, día de entrada, día de salida) por reunión, con sesiones reales del NYSE."""
    out = []
    for f in fomc:
        if f not in ses:
            continue
        i = ses.index(f)
        if i >= 1:
            out.append({"estrategia": "fomc_previa", "entrada": ses[i - 1], "salida": f, "reunion": f})
        if i >= 1 + PLACEBO_SESIONES:
            out.append({"estrategia": "fomc_placebo", "entrada": ses[i - 1 - PLACEBO_SESIONES],
                        "salida": ses[i - PLACEBO_SESIONES], "reunion": f})
    return [p for p in out if p["entrada"] >= ACTIVO_DESDE]


def leer() -> list[dict]:
    return [json.loads(x) for x in DIARIO.read_text(encoding="utf-8").splitlines() if x.strip()] if DIARIO.exists() else []


def guardar(ops: list[dict]) -> None:
    DIARIO.parent.mkdir(exist_ok=True)
    DIARIO.write_text("".join(json.dumps(o) + "\n" for o in ops), encoding="utf-8")


def abiertas(ops: list[dict] | None = None) -> dict[str, float]:
    """Acciones aún abiertas por símbolo (para que la cuenta diaria y Situación no las tomen por descuadre)."""
    total: dict[str, float] = {}
    for o in ops if ops is not None else leer():
        if o.get("cantidad") and o.get("entrada_id") and "salida_id" not in o:
            total[o["simbolo"]] = total.get(o["simbolo"], 0.0) + o["cantidad"]
    return total


def _orden(cli, simbolo: str, cantidad: float, compra: bool) -> str:
    from alpaca.trading.enums import OrderSide, TimeInForce
    from alpaca.trading.requests import MarketOrderRequest
    r = cli.submit_order(MarketOrderRequest(symbol=simbolo, qty=cantidad, time_in_force=TimeInForce.DAY,
                                            side=OrderSide.BUY if compra else OrderSide.SELL,
                                            client_order_id=f"probable-h-fomc-{uuid.uuid4().hex[:12]}"))
    return str(r.id)


def sin_precio(o: dict) -> bool:
    return bool((o.get("entrada_id") and o.get("precio_entrada") is None)
                or (o.get("salida_id") and o.get("precio_salida") is None))


def completas(ops: list[dict]) -> list[dict]:
    """Operaciones de cestas que entraron con los cuatro índices: las únicas que miden lo que probó LAB-44.
    Regla fijada el 25-dic-2026, antes de la primera operación (la primera entra el 19-ene-2027)."""
    dentro: dict[tuple[str, str], set[str]] = {}
    for o in ops:
        if o.get("entrada_id"):
            dentro.setdefault((o["estrategia"], o["fecha"]), set()).add(o["simbolo"])
    return [o for o in ops if dentro.get((o["estrategia"], o["fecha"])) == set(SIMBOLOS)]


def _salir(cli, ny: datetime, enviar: bool, ops: list[dict]) -> list[str]:
    """Vende lo vencido (si una corrida faltó, en la siguiente, marcado tardío). Un rechazo no corta las demás."""
    hoy, t, hecho = ny.date(), ny.time(), []
    for o in list(ops):
        if "salida_id" in o or not o.get("entrada_id"):
            continue
        prevista = date.fromisoformat(o["salida_prevista"])
        if not ((hoy == prevista and t >= SALIDA) or hoy > prevista):
            continue
        if enviar:
            try:
                ids, hechas = orden_neta.enviar(cli, lambda *a: _orden(cli, *a), o["simbolo"], -o["cantidad"])
            except Exception as e:  # noqa: BLE001 — sigue abierta y se reintenta en la próxima corrida
                hecho.append(f"venta rechazada {o['simbolo']}: {str(e)[:200]}")
                continue
            falta = round(o["cantidad"] - abs(hechas), 9)
            if falta > 1e-6:  # si otro libro está corto, la fracción no se puede vender: queda abierta aparte
                ops.append({**o, "cantidad": falta, "residuo": True})
                o["cantidad"] = round(abs(hechas), 9)
            o["salida_id"] = ids
        o["salida_hora"] = ny.isoformat()
        o["tardia"] = not o.get("residuo") and (hoy > prevista or t >= calendario.HORA_FOMC)
        if enviar:
            guardar(ops)  # la orden aceptada se guarda antes de cualquier otra llamada que pueda fallar
        hecho.append(f"vende {o['cantidad']} {o['simbolo']} ({o['estrategia']})")
    return hecho


def _entrar(cli, ny: datetime, enviar: bool, planes: list[dict], precios: dict[str, float], ops: list[dict]) -> list[str]:
    """Compra la cesta de hoy. Lo que Alpaca rechace se reintenta mientras dure la ventana (14:00–15:30)."""
    hoy, hecho = ny.date(), []
    if not ENTRADA <= ny.time() < ENTRADA_FIN:
        return hecho
    for p in planes:
        if hoy != p["entrada"]:
            continue
        ya = {o["simbolo"]: o for o in ops if o["estrategia"] == p["estrategia"] and o["fecha"] == hoy.isoformat()}
        for s in SIMBOLOS:
            o = ya.get(s)
            if not precios.get(s) or (o and (o.get("entrada_id") or not o.get("error"))):
                continue  # sin precio, ya comprada, o quedó a medias sin saber si la orden salió: no se repite
            if o is None:
                o = {"fecha": hoy.isoformat(), "estrategia": p["estrategia"], "reunion": p["reunion"].isoformat(),
                     "simbolo": s, "salida_prevista": p["salida"].isoformat()}
                ops.append(o)
            o.pop("error", None)
            o |= {"cantidad": round(CAPITAL / len(SIMBOLOS) / precios[s], 3), "senal_precio": precios[s],
                  "entrada_hora": ny.isoformat()}
            if enviar:
                guardar(ops)  # antes de mandar: si la corrida muere a medias, no se compra dos veces
                try:
                    o["entrada_id"], hechas = orden_neta.enviar(cli, lambda *a: _orden(cli, *a), s, o["cantidad"])
                    o["cantidad"] = abs(hechas)
                except Exception as e:  # noqa: BLE001 — se anota y se sigue con los demás índices
                    o["error"] = str(e)[:300]
                    hecho.append(f"compra rechazada {s}: {str(e)[:200]}")
                guardar(ops)
            if not o.get("error"):
                hecho.append(f"compra {o['cantidad']} {s} ({p['estrategia']})")
    return hecho


def paso(cli, ahora: datetime, enviar: bool, planes: list[dict], precios: dict[str, float]) -> list[str]:
    """Una revisión: sale, entra o completa precios. Devuelve lo hecho (texto).

    La cuenta es una sola para todos los libros: cada orden pasa por `orden_neta` (parte la que cruza cero)."""
    ny = ahora.astimezone(NY)
    ops = leer()
    hecho = _salir(cli, ny, enviar, ops) + _entrar(cli, ny, enviar, planes, precios, ops)
    for o in ops:  # precios reales de ejecución
        for clave, pid in (("precio_entrada", "entrada_id"), ("precio_salida", "salida_id")):
            if o.get(pid) and o.get(clave) is None:
                try:
                    o[clave] = orden_neta.precio(cli, o[pid])
                except Exception as e:  # noqa: BLE001 — se reintenta en la próxima corrida
                    hecho.append(f"precio de {o[pid]} aún no disponible ({e})")
    if enviar:
        guardar(ops)
    return hecho


def informe(ops: list[dict]) -> str:
    filas, ops = [], completas(ops)
    for (e, f), g in pd.DataFrame(ops).groupby(["estrategia", "reunion"]) if ops else []:
        g = g.dropna(subset=["precio_entrada", "precio_salida"]) if "precio_salida" in g else g.iloc[0:0]
        if g.empty:
            continue
        r = float(np.mean(g.precio_salida / g.precio_entrada - 1))
        filas.append({"estrategia": e, "reunion": f, "r": r, "tardia": bool(g.get("tardia", pd.Series([False])).any())})
    lineas = ["# Cuenta paper: deriva previa al anuncio de la Fed (LAB-44)", "",
              (f"Generado por `herramientas/paper_fomc.py`. Dinero simulado. Desde {ACTIVO_DESDE}. «fomc_previa» compra los 4 "
               "índices a las 14:00 de la víspera y vende antes del anuncio; «fomc_placebo» hace lo mismo una semana "
               "antes. En 2016–24 la víspera ganó +24,5 pb de media frente a +5,6 pb de un día cualquiera."), ""]
    if not filas:
        return "\n".join(lineas + ["Aún sin operaciones cerradas.", ""])
    d = pd.DataFrame(filas)
    lineas += ["| estrategia | reunión | rendimiento | tardía |", "|---|---|---:|---|",
               *[f"| {r.estrategia} | {r.reunion} | {1e4 * r.r:+.1f} pb | {'sí' if r.tardia else 'no'} |"
                 for r in d.itertuples()], ""]
    for e, g in d.loc[~d.tardia].groupby("estrategia"):
        lineas.append(f"- {e}: {len(g)} reuniones, media {1e4 * g.r.mean():+.1f} pb, sube {100 * (g.r > 0).mean():.0f} %.")
    return "\n".join(lineas) + "\n"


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
    fomc = calendario.proximas()
    if not fomc:
        print("Sin calendario de la Fed.")
        return
    planes = plan(fomc, sesiones(min(fomc) - timedelta(days=20), max(fomc)))
    pendiente = any((o.get("entrada_id") and "salida_id" not in o) or sin_precio(o) for o in leer())
    if not pendiente and not any(p["entrada"] == ahora.date() for p in planes):
        print("Hoy no toca nada.")
        return
    cli = cp.cliente_paper()
    if not cli.get_clock().is_open:
        print("Mercado cerrado.")
        return
    precios = {p.symbol: float(p.current_price) for p in cli.get_all_positions() if p.symbol in SIMBOLOS}
    import os

    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockLatestTradeRequest
    datos = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    ult = datos.get_stock_latest_trade(StockLatestTradeRequest(symbol_or_symbols=list(SIMBOLOS), feed="iex"))
    precios |= {s: float(x.price) for s, x in ult.items()}
    for h in paso(cli, ahora, args.enviar, planes, precios):
        print(h)
    if args.enviar:
        RESUMEN.write_text(informe(leer()), encoding="utf-8")


if __name__ == "__main__":
    main()
