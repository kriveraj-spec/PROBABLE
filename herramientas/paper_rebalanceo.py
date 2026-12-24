"""Cuenta paper: rebalanceo de fin de mes (LAB-74 pasó, L68) con su placebo. Dinero simulado.

`rebalanceo_pares` (LAB-75 T3 pasó): la misma regla en QQQ−TLT, IWM−TLT, EFA−TLT y SPY−IEF, US$ 1.500 por pata.
`rebalanceo_fin_mes`: a las 15:30–16:00 NY de la sesión que está 6 antes del último día de bolsa del mes, mira
SPY − TLT del mes (desde el cierre del mes anterior hasta el último precio) y toma la posición contraria con
CAPITAL por pata: si las acciones iban ganando, compra TLT y vende SPY en corto; si iban perdiendo, al revés.
Cierra todo a las 15:30 del último día del mes. `rebalanceo_placebo` aplica la misma regla 10 sesiones antes (mitad
de mes; `rebalanceo_pares_placebo` igual para los pares): si gana lo mismo, el fin de mes no aporta nada. Mismas garantías que `cuenta_paper` (clave PK, PARAR_PAPER).

Todas las patas del día se suman por símbolo y se manda solo el neto (`orden_neta`): la cuenta es una sola y Alpaca
rechaza órdenes opuestas. Un par con una pata rechazada es incompleto: se cierra en la corrida siguiente y no cuenta en
el marcador, gane o pierda (regla fijada el 23-dic-2026, antes de ver resultados).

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
from herramientas import orden_neta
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


def clave(o: dict) -> tuple[str, str, str]:
    return o["fecha"], o["estrategia"], o.get("par", "")


def incompletos(ops: list[dict]) -> set[tuple[str, str, str]]:
    """Pares con alguna pata que no llegó a entrar."""
    return {clave(o) for o in ops if not o.get("entrada_id")}


# 23-dic-2026: la base del mes salió del cierre del 1-dic y no del 30-nov (ver `base_mes`), y estos dos pares entraron al
# revés de lo que manda la regla (con la base correcta: SPY−TLT +163 pb, SPY−IEF +67 pb). IWM−TLT sí iba bien. No miden
# la señal: se cierran y no cuentan, aunque al 24-dic iban ganando.
MAL_ENTRADOS = {("2026-12-23", "rebalanceo_fin_mes", "SPY−TLT"), ("2026-12-23", "rebalanceo_pares", "SPY−IEF")}


def excluidos(ops: list[dict]) -> set[tuple[str, str, str]]:
    """Pares que se cierran cuanto antes y no cuentan en el marcador: incompletos o entrados con la señal mal calculada."""
    return incompletos(ops) | (MAL_ENTRADOS & {clave(o) for o in ops})


def completas(ops: list[dict]) -> list[dict]:
    """Patas de pares que entraron enteros y bien calculados: las únicas que cuentan en el marcador."""
    malos = excluidos(ops)
    return [o for o in ops if clave(o) not in malos]


def sin_precio(o: dict) -> bool:
    return bool((o.get("entrada_id") and o.get("precio_entrada") is None)
                or (o.get("salida_id") and o.get("precio_salida") is None))


def prevista(o: dict) -> date:
    return date.fromisoformat(o["salida_prevista"])


def _cerrar(cli, ny: datetime, enviar: bool, ops: list[dict]) -> list[str]:
    """Cierra lo vencido y las patas sueltas de pares incompletos, con una orden neta por símbolo."""
    hoy, hecho, malos = ny.date(), [], excluidos(ops)
    por_simbolo: dict[str, list[dict]] = {}
    for o in ops:
        if "salida_id" in o or not o.get("entrada_id"):
            continue
        if (hoy == prevista(o) and ny.time() >= CIERRE) or hoy > prevista(o) or clave(o) in malos:
            por_simbolo.setdefault(o["simbolo"], []).append(o)
    for s, patas in por_simbolo.items():
        neto = round(-sum(o["lado"] * o["cantidad"] for o in patas), 9)
        ids = orden_neta.SIN_ORDEN
        if enviar and neto:
            try:
                ids, hechas = orden_neta.enviar(cli, lambda *a: _orden(cli, *a), s, neto)
            except Exception as e:  # noqa: BLE001 — sigue abierta y se reintenta en la próxima corrida
                hecho.append(f"cierre rechazado {s}: {str(e)[:200]}")
                continue
            falta = round(abs(neto) - abs(hechas), 9)
            if falta > 1e-6:  # menos de una acción que el corto no admite: queda abierta aparte y se reintenta
                mayor = max((o for o in patas if -o["lado"] * neto > 0), key=lambda o: o["cantidad"])
                ops.append({**mayor, "cantidad": falta, "residuo": True})
                mayor["cantidad"] = round(mayor["cantidad"] - falta, 9)
                hecho.append(f"cierre de {s} incompleto: {hechas:g} de {neto:g}")
        for o in patas:
            o["salida_hora"], o["tardia"] = ny.isoformat(), hoy > prevista(o) and not o.get("residuo")
            if enviar:
                o["salida_id"] = ids
            hecho.append(f"cierra {o['cantidad']} {s} ({o['estrategia']}{', fuera del marcador' if clave(o) in malos else ''})")
        if enviar:
            guardar(ops)
    return hecho


def _abrir(cli, ny: datetime, enviar: bool, planes: list[dict], precios: dict[str, float], base: dict[str, float],
           ops: list[dict]) -> list[str]:
    """Abre las ventanas de hoy: calcula todas las patas, las suma por símbolo y manda solo el neto."""
    hoy, hecho, nuevas = ny.date(), [], []
    if not CIERRE <= ny.time() < CIERRE_FIN:
        return []
    for p in planes:
        if hoy != p["entrada"] or any(o["estrategia"] == p["estrategia"] and o["fecha"] == hoy.isoformat() for o in ops):
            continue
        for a, b, cap in PARES[libro(p["estrategia"])]:
            if not all(precios.get(x) and base.get(x) for x in (a, b)):
                hecho.append(f"faltan precios de {a}/{b}: no entra")
                continue
            mtd = (precios[a] / base[a] - 1) - (precios[b] / base[b] - 1)
            par = [{"fecha": hoy.isoformat(), "estrategia": p["estrategia"], "par": f"{a}−{b}", "simbolo": s, "lado": lado,
                    "cantidad": int(cap * escala(hoy) // precios[s]),  # enteras: el corto no admite fracciones
                    "mtd_pb": round(1e4 * mtd, 1), "senal_precio": precios[s], "entrada_hora": ny.isoformat(),
                    "salida_prevista": p["salida"].isoformat()} for s, lado in direccion(mtd, a, b).items()]
            if not all(o["cantidad"] for o in par):
                hecho.append(f"{a}/{b}: una pata no llega a una acción, no entra")
                continue
            nuevas += par
            hecho += [f"{'compra' if o['lado'] > 0 else 'vende en corto'} {o['cantidad']} {o['simbolo']} "
                      f"({o['estrategia']}, mes {1e4 * mtd:+.0f} pb)" for o in par]
    ops += nuevas
    if not enviar or not nuevas:
        return hecho
    guardar(ops)  # antes de mandar: si la corrida muere a medias, lo que falte queda como par incompleto
    # Primero los símbolos de menos pares: si uno falla, su par se retira del neto de los que faltan (TLT va al final).
    simbolos = sorted({o["simbolo"] for o in nuevas}, key=lambda s: (sum(o["simbolo"] == s for o in nuevas), s))
    for s in simbolos:
        caidos = {clave(o) for o in nuevas if o.get("error")}
        patas = [o for o in nuevas if o["simbolo"] == s and clave(o) not in caidos]
        for o in nuevas:
            if o["simbolo"] == s and clave(o) in caidos:
                o["error"] = "no enviada: la otra pata del par fue rechazada"
        if not patas:
            continue
        neto = sum(o["lado"] * o["cantidad"] for o in patas)
        if neto == 0:
            for o in patas:
                o["entrada_id"], o["precio_entrada"] = orden_neta.SIN_ORDEN, o["senal_precio"]
        else:
            try:
                ids, hechas = orden_neta.enviar(cli, lambda *a: _orden(cli, *a), s, neto)
            except Exception as e:  # noqa: BLE001 — Alpaca puede rechazar (p. ej. corto sin acciones prestables)
                for o in patas:
                    o["error"] = str(e)[:300]
                hecho.append(f"orden rechazada {s}: {str(e)[:300]}")
            else:
                # Al cruzar de largo fraccionado a corto puede faltar menos de una acción: se quita de la pata mayor.
                falta = round(abs(neto) - abs(hechas), 9)
                if falta:
                    mayor = max((o for o in patas if o["lado"] * neto > 0), key=lambda o: o["cantidad"])
                    mayor["cantidad"] = round(mayor["cantidad"] - falta, 9)
                for o in patas:
                    o["entrada_id"] = ids
                hecho.append(f"orden neta {s}: {hechas:+g}")
        guardar(ops)
    return hecho


def paso(cli, ahora: datetime, enviar: bool, planes: list[dict], precios: dict[str, float],
         base: dict[str, float]) -> list[str]:
    """Una revisión: cierra lo vencido, abre la ventana de hoy y completa precios. `base`: cierre del mes anterior."""
    ny = ahora.astimezone(NY)
    ops = leer()
    hecho = _cerrar(cli, ny, enviar, ops) + _abrir(cli, ny, enviar, planes, precios, base, ops)
    for o in ops:
        for campo, pid in (("precio_entrada", "entrada_id"), ("precio_salida", "salida_id")):
            if o.get(pid) and o.get(campo) is None:
                if o[pid] == orden_neta.SIN_ORDEN:
                    o[campo] = precios.get(o["simbolo"])
                    continue
                try:
                    o[campo] = orden_neta.precio(cli, o[pid])
                except Exception as e:  # noqa: BLE001 — se reintenta en la próxima corrida
                    hecho.append(f"precio de {o[pid]} aún no disponible ({e})")
    if enviar:
        guardar(ops)
    return hecho


def resultados(ops: list[dict]) -> pd.DataFrame:
    """Dólares por operación cerrada (las dos patas sumadas), sin los pares incompletos."""
    filas = [{"estrategia": o["estrategia"], "fecha": o["fecha"], "usd": o["lado"] * o["cantidad"] * (o["precio_salida"] - o["precio_entrada"]),
              "tardia": bool(o.get("tardia"))} for o in completas(ops) if o.get("precio_entrada") and o.get("precio_salida")]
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
    for f, e, par in sorted(excluidos(ops)):
        patas = [o for o in ops if clave(o) == (f, e, par)]
        usd = sum(o["lado"] * o["cantidad"] * (o["precio_salida"] - o["precio_entrada"]) for o in patas
                  if o.get("precio_entrada") and o.get("precio_salida"))
        lineas.append(f"- {'Entró al revés' if (f, e, par) in MAL_ENTRADOS else 'Par incompleto'}, fuera del marcador: {par} ({e}, {f}): US$ {usd:+,.2f} ya cerrados.")
    if r.empty:
        return "\n".join([*lineas, "", "Aún sin operaciones cerradas.", ""])
    lineas += ["", "| estrategia | entrada | US$ | tardía |", "|---|---|---:|---|"]
    lineas += [f"| {x.estrategia} | {x.fecha} | {x.usd:+,.2f} | {'sí' if x.tardia else 'no'} |" for x in r.itertuples()]
    return "\n".join([*lineas, ""])


def base_mes(barras: pd.DataFrame, ini: date) -> dict[str, float]:
    """Último cierre ANTERIOR al día `ini` por símbolo. Alpaca incluye el extremo `end`: la barra diaria del día 1 lleva
    la hora 00:00 NY y entraba como base (23-dic-2026), así que se filtra por fecha y no por posición."""
    b = barras.loc[pd.to_datetime(barras.timestamp, utc=True).dt.tz_convert(NY).dt.date < ini].sort_values("timestamp")
    return {s: float(g.close.iloc[-1]) for s, g in b.groupby("symbol")}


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
    pendiente = any((o.get("entrada_id") and "salida_id" not in o) or sin_precio(o) for o in leer())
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
    base = base_mes(b, ini)
    for h in paso(cli, ahora, args.enviar, planes, precios, base):
        print(h)
    if args.enviar:
        RESUMEN.write_text(informe(leer()), encoding="utf-8")


if __name__ == "__main__":
    main()
