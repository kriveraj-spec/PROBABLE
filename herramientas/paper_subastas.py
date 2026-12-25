"""Cuenta paper: TLT antes de las subastas largas del Tesoro (LAB-50 H1) en forma de posición, con su placebo.

Lección L45 (LAB-T8): la ventaja de un evento se gana manteniendo la posición todo el evento y pagando el costo
una vez. `subastas_previa` vende TLT en corto (CAPITAL) al cierre de la sesión que está 5 antes de una subasta a
10, 20 o 30 años ya anunciada y la recompra al cierre del día de la subasta (los 5 rendimientos que en 2016–2024
dieron −4,7 pb por día frente a +4,7 pb). `subastas_placebo` hace lo mismo 10 sesiones antes, solo si esa ventana
no toca otra subasta: si gana lo mismo, la subasta no aporta nada. Solo dinero simulado; mismas garantías que
`cuenta_paper` (clave PK, PARAR_PAPER). Empieza el ACTIVO_DESDE (21-dic-2026).

Uso: uv run python -m herramientas.paper_subastas [--enviar]"""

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
from herramientas import orden_neta, subastas
from herramientas.lab4 import RAIZ
from herramientas.paper_fomc import ACTIVO_DESDE, sesiones

NY = ZoneInfo("America/New_York")
# 20-dic-2026: bajado de 3.000 a 1.500 USD. La auditoría de Codex (Respuesta_Codex_01) halló que a T−5 solo
# 33 de 350 subastas estaban anunciadas formalmente; exigiendo el aviso la ventaja baja a +36 pb (p 0,064) y se
# vuelve negativa sin el 10 % mejor. LAB-SUB1 (calendarios tentativos): la fecha sí se conocía a T−5 en 2022–24,
# pero la prueba NO PASA (p 0,142). Queda en 1.500 USD; propuesta de retirarlo en la revisión de enero.
CAPITAL = 1_500.0
SIMBOLO = "TLT"
DIARIO = RAIZ / "salidas" / "paper_subastas.jsonl"
RESUMEN = RAIZ / "coordinacion" / "Paper_subastas.md"
CIERRE, CIERRE_FIN = hora(15, 30), hora(16, 0)  # entra y sale cerca del cierre (LAB-50 usó cierres diarios)
ANTES, PLACEBO = 5, 10


def plan(proximas: list[dict], ses: list[date], ahora: datetime) -> list[dict]:
    """(estrategia, entrada, salida) por subasta ya anunciada a la hora de entrar, con sesiones reales del NYSE."""
    pos = {d: i for i, d in enumerate(ses)}
    fechas = sorted({date.fromisoformat(x["fecha"]) for x in proximas
                     if pd.Timestamp(x["visto_en"]) <= pd.Timestamp(ahora)})
    ventanas = {(ses[pos[f] - ANTES], f) for f in fechas if f in pos and pos[f] >= ANTES}
    out = []
    for f in fechas:
        if f not in pos or pos[f] < ANTES + PLACEBO:
            continue
        i = pos[f]
        out.append({"estrategia": "subastas_previa", "entrada": ses[i - ANTES], "salida": f, "subasta": f})
        e, s = ses[i - ANTES - PLACEBO], ses[i - PLACEBO]
        if not any(a < s and e < b for a, b in ventanas):  # el placebo no puede tocar otra ventana de subasta
            out.append({"estrategia": "subastas_placebo", "entrada": e, "salida": s, "subasta": f})
    return [p for p in out if p["entrada"] >= ACTIVO_DESDE]


def leer() -> list[dict]:
    return [json.loads(x) for x in DIARIO.read_text(encoding="utf-8").splitlines() if x.strip()] if DIARIO.exists() else []


def guardar(ops: list[dict]) -> None:
    DIARIO.parent.mkdir(exist_ok=True)
    DIARIO.write_text("".join(json.dumps(o) + "\n" for o in ops), encoding="utf-8")


def sin_precio(o: dict) -> bool:
    return bool((o.get("entrada_id") and o.get("precio_entrada") is None)
                or (o.get("salida_id") and o.get("precio_salida") is None))


def abiertas(ops: list[dict] | None = None) -> dict[str, float]:
    """Acciones en corto aún abiertas (negativas) para que la cuenta diaria no las tome por descuadre."""
    total: dict[str, float] = {}
    for o in ops if ops is not None else leer():
        if o.get("cantidad") and o.get("entrada_id") and "salida_id" not in o:
            total[o["simbolo"]] = total.get(o["simbolo"], 0.0) - o["cantidad"]
    return total


def _orden(cli, simbolo: str, cantidad: float, compra: bool) -> str:
    from alpaca.trading.enums import OrderSide, TimeInForce
    from alpaca.trading.requests import MarketOrderRequest
    r = cli.submit_order(MarketOrderRequest(symbol=simbolo, qty=cantidad, time_in_force=TimeInForce.DAY,
                                            side=OrderSide.BUY if compra else OrderSide.SELL,
                                            client_order_id=f"probable-h-sub-{uuid.uuid4().hex[:12]}"))
    return str(r.id)


def paso(cli, ahora: datetime, enviar: bool, planes: list[dict], precio: float | None) -> list[str]:
    ny = ahora.astimezone(NY)
    hoy, t = ny.date(), ny.time()
    ops, hecho = leer(), []
    for o in ops:  # recompras (si una corrida faltó, en la siguiente, marcada tardía)
        if "salida_id" in o or not o.get("entrada_id"):
            continue
        prevista = date.fromisoformat(o["salida_prevista"])
        if (hoy == prevista and t >= CIERRE) or hoy > prevista:
            if enviar:
                try:
                    o["salida_id"], _ = orden_neta.enviar(cli, lambda *a: _orden(cli, *a), SIMBOLO, o["cantidad"])
                except Exception as e:  # noqa: BLE001 — sigue abierta y se reintenta en la próxima corrida
                    hecho.append(f"recompra rechazada {SIMBOLO}: {str(e)[:200]}")
                    continue
            o["salida_hora"], o["tardia"] = ny.isoformat(), hoy > prevista
            if enviar:
                guardar(ops)  # la orden aceptada se guarda antes de cualquier otra llamada que pueda fallar
            hecho.append(f"recompra {o['cantidad']} {SIMBOLO} ({o['estrategia']})")
    for p in planes:  # ventas en corto
        if hoy != p["entrada"] or not CIERRE <= t < CIERRE_FIN or not precio:
            continue
        if any(o["estrategia"] == p["estrategia"] and o["fecha"] == hoy.isoformat() for o in ops):
            continue
        q = int(CAPITAL // precio)  # en corto, Alpaca no admite fracciones
        o = {"fecha": hoy.isoformat(), "estrategia": p["estrategia"], "subasta": p["subasta"].isoformat(),
             "simbolo": SIMBOLO, "cantidad": q, "senal_precio": precio, "entrada_hora": ny.isoformat(),
             "salida_prevista": p["salida"].isoformat()}
        ops.append(o)
        if enviar and q > 0:
            # La cuenta es una sola: si otro libro tiene TLT en largo, el corto va en dos órdenes (ver orden_neta).
            guardar(ops)  # antes de mandar: si la corrida muere a medias, no se vende dos veces
            try:
                o["entrada_id"], hechas = orden_neta.enviar(cli, lambda *a: _orden(cli, *a), SIMBOLO, -q)
                o["cantidad"] = abs(hechas)
            except Exception as e:  # noqa: BLE001 — Alpaca puede rechazar: se anota, sin `entrada_id` no cuenta
                o["error"] = str(e)[:300]
            guardar(ops)
            if o.get("error"):
                hecho.append(f"venta en corto rechazada {SIMBOLO}: {o['error'][:200]}")
                continue
        hecho.append(f"vende en corto {q} {SIMBOLO} ({p['estrategia']})")
    for o in ops:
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
    lineas = ["# Cuenta paper: TLT antes de las subastas del Tesoro (LAB-50)", "",
              (f"Generado por `herramientas/paper_subastas.py`. Dinero simulado. Desde {ACTIVO_DESDE}. «subastas_previa» vende "
               "TLT en corto 5 sesiones antes de cada subasta larga y lo recompra al cierre de la subasta; «subastas_placebo» "
               "hace lo mismo 10 sesiones antes. Ganancia positiva = TLT bajó, como predice LAB-50."), ""]
    filas = []
    for o in ops:
        if o.get("precio_entrada") and o.get("precio_salida"):
            filas.append({"estrategia": o["estrategia"], "subasta": o["subasta"],
                          "r": 1 - o["precio_salida"] / o["precio_entrada"], "tardia": bool(o.get("tardia"))})
    if not filas:
        return "\n".join(lineas + ["Aún sin operaciones cerradas.", ""])
    d = pd.DataFrame(filas)
    lineas += ["| estrategia | subasta | ganancia del corto | tardía |", "|---|---|---:|---|",
               *[f"| {r.estrategia} | {r.subasta} | {1e4 * r.r:+.1f} pb | {'sí' if r.tardia else 'no'} |"
                 for r in d.itertuples()], ""]
    for e, g in d.loc[~d.tardia].groupby("estrategia"):
        lineas.append(f"- {e}: {len(g)} subastas, media {1e4 * g.r.mean():+.1f} pb, gana {100 * (g.r > 0).mean():.0f} %"
                      f" (desv. {1e4 * float(np.std(g.r)):.0f} pb).")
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
    proximas = subastas.leer()
    if not proximas:
        print("Sin subastas anunciadas.")
        return
    fechas = [date.fromisoformat(x["fecha"]) for x in proximas]
    planes = plan(proximas, sesiones(min(fechas) - timedelta(days=40), max(fechas)), ahora)
    pendiente = any((o.get("entrada_id") and "salida_id" not in o) or sin_precio(o) for o in leer())
    if not pendiente and not any(p["entrada"] == ahora.date() for p in planes):
        print("Hoy no toca nada.")
        return
    cli = cp.cliente_paper()
    if not cli.get_clock().is_open:
        print("Mercado cerrado.")
        return
    import os

    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockLatestTradeRequest
    datos = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    ult = datos.get_stock_latest_trade(StockLatestTradeRequest(symbol_or_symbols=[SIMBOLO], feed="iex"))
    for h in paso(cli, ahora, args.enviar, planes, float(ult[SIMBOLO].price)):
        print(h)
    if args.enviar:
        RESUMEN.write_text(informe(leer()), encoding="utf-8")


if __name__ == "__main__":
    main()
