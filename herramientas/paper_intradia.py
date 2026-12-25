"""Cuenta paper de Alpaca, corto plazo: estrategias de horas que abren y cierran el mismo día.

Mismas garantías que `cuenta_paper` (solo paper, clave PK, paro con `salidas/PARAR_PAPER`, lista de
símbolos, topes). Cada estrategia tiene un libro virtual de `CAPITAL` USD, solo compra, como mucho una
operación por día, y todo se cierra antes de las 15:50 de Nueva York. Las señales usan barras de 15
minutos IEX en vivo (las SIP gratuitas llegan con 15 minutos de retraso) y solo del día en curso.

En la nube (GitHub Actions, `.github/workflows/paper.yml`) corre una vez cada 30 minutos, por eso las
ventanas de entrada duran al menos 30 minutos. En la laptop puede correr en bucle (`--bucle`).
Cada operación guarda su precio real de ejecución; `informe()` estima, por estrategia, aciertos, ganancia media en puntos básicos y su intervalo, contra la de azar.

Uso: uv run python -m herramientas.paper_intradia [--bucle] [--enviar]"""

from __future__ import annotations

import argparse
import functools
import json
import sys
import time
import uuid
from datetime import UTC, datetime, timedelta
from datetime import time as hora
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from herramientas import cuenta_paper as cp
from herramientas.lab4 import RAIZ

NY = ZoneInfo("America/New_York")
CAPITAL = 5_000.0
DIARIO = RAIZ / "salidas" / "paper_intradia.jsonl"  # una línea por operación (entrada y salida)
RESUMEN = RAIZ / "coordinacion" / "Paper_intradia.md"
CIERRE_FORZADO = hora(15, 50)
# En la nube (GitHub Actions) se revisa cada 30 minutos y la última corrida con mercado abierto cae a las
# 15:35 de Nueva York en invierno; además el cron de GitHub puede llegar tarde. Una posición que vence a
# partir de las 15:40, o que sigue abierta desde las 15:00, se cierra con una orden «al cierre» (MOC,
# TimeInForce.CLS) para que no quede abierta de noche. Alpaca acepta esas órdenes hasta las 15:50.
LIMITE_FIABLE = hora(15, 40)
# En la cuenta PAPER de Alpaca las órdenes al cierre (CLS) caducan sin llenarse: el 14 y 15-dic «expired»; del 16 al
# 18-dic la salida se reenvió después del cierre y se vendió al día siguiente. Por eso, sin CLS: toda posición de horas
# se cierra con orden de mercado normal en la última corrida fiable (15:35), y no se abren nuevas desde las 15:30.
USAR_CLS = False
CIERRE_SEGURO = hora(15, 30)
MUERTAS = {"canceled", "expired", "rejected"}  # órdenes que ya no se van a ejecutar
DESDE_CIERRE = hora(15, 0)
PAUSA = 120  # segundos entre revisiones en bucle
# Red de seguridad en el corredor (desde el 13-dic-2026): el despertador de la nube puede fallar (el 11-dic una
# compra de las 13:26 se vendió recién a las 16:51, fuera de horario). Por eso, apenas se llena una compra de
# horas se deja también una venta «al cierre» (MOC) en Alpaca: si no llega ninguna corrida, la posición igual
# sale ese día. Cuando sí llega la corrida del vencimiento, se cancela esa red y se vende a mercado.
TOLERANCIA_SALIDA = timedelta(minutes=20)  # una salida más tarde que esto ya no mide la estrategia: es «tardía»
# Las corridas llegan cada 30 min pero no al segundo: sin esta holgura, una revisión 10 s antes de la hora de salida no
# vendía y la siguiente salía 30 min tarde, fuera de la tabla (5 de 14 operaciones del 18 al 24-dic-2026).
HOLGURA = timedelta(minutes=5)
LATIDOS = RAIZ / "salidas" / "paper_latidos.json"  # horas de cada corrida con mercado abierto (por día)
ESPERADAS = 13  # corridas por sesión con el despertador cada 30 min (9:35 a 15:35 de Nueva York)


def _h(t: str) -> hora:
    return hora(*map(int, t.split(":")))


# Condiciones sobre las velas cerradas del día (`b`: 15 min IEX, columnas open/close) y el cierre previo.
def _siempre(b, prev, ahora):
    return True


def _salto_alto(b, prev, ahora):
    return prev is not None and len(b) > 0 and b["open"].iloc[0] / prev - 1 > 0.005


def _caida_15m(b, prev, ahora):
    return len(b) >= 2 and b["close"].iloc[-1] / b["close"].iloc[-2] - 1 < -0.004


def _dia_rojo(b, prev, ahora):
    return prev is not None and len(b) > 0 and b["close"].iloc[-1] / prev - 1 < -0.01


def _azar(b, prev, ahora):
    """Control: entra a una hora al azar entre 10:00 y 14:30 (semilla = el día)."""
    rng = np.random.default_rng(int(ahora.strftime("%Y%m%d")))
    minuto = int(rng.integers(0, 10)) * 30
    return ahora.time() >= (datetime.combine(ahora.date(), hora(10, 0)) + timedelta(minutes=minuto)).time()


# nombre: (símbolo, condición, hora mínima de entrada, hora máxima de entrada, minutos que se mantiene)
ESTRATEGIAS = {
    "dia_completo": ("SPY", _siempre, "10:00", "10:45", 345),  # deriva intradía: 10:00 a 15:45
    "ultima_hora": ("SPY", _siempre, "15:00", "15:35", 45),
    "salto_alto_mediodia": ("SPY", _salto_alto, "11:00", "11:45", 120),  # el «patrón» de LAB-34, ahora en vivo
    "rebote_15m": ("SPY", _caida_15m, "10:00", "14:30", 60),
    "rebote_dia_rojo": ("QQQ", _dia_rojo, "13:00", "14:30", 60),
    "azar_horas": ("SPY", _azar, "10:00", "14:30", 60),
}


def leer() -> list[dict]:
    return [json.loads(x) for x in DIARIO.read_text(encoding="utf-8").splitlines() if x.strip()] if DIARIO.exists() else []


def guardar(ops: list[dict]) -> None:
    DIARIO.parent.mkdir(exist_ok=True)
    DIARIO.write_text("".join(json.dumps(o) + "\n" for o in ops), encoding="utf-8")


def abiertas(ops: list[dict] | None = None) -> dict[str, float]:
    """Acciones intradía aún abiertas por símbolo (para que la cuenta diaria no las toque)."""
    total: dict[str, float] = {}
    for o in ops if ops is not None else leer():
        if o.get("cantidad") and "salida_id" not in o:
            total[o["simbolo"]] = total.get(o["simbolo"], 0.0) + o["cantidad"]
    return total


def barras_hoy(simbolos: list[str], ahora: datetime) -> dict[str, pd.DataFrame]:
    import os

    from alpaca.data.enums import DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
    from dotenv import load_dotenv

    from herramientas.red import reintentar
    load_dotenv(RAIZ / ".env")
    cli = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    inicio = datetime.combine(ahora.date(), hora(9, 30), NY).astimezone(UTC)
    df = reintentar(lambda: cli.get_stock_bars(StockBarsRequest(
        symbol_or_symbols=simbolos, timeframe=TimeFrame(15, TimeFrameUnit.Minute), start=inicio,
        end=ahora.astimezone(UTC), feed=DataFeed.IEX))).df
    salida = {}
    for s in simbolos:
        hay = not df.empty and s in df.index.get_level_values("symbol")
        b = df.xs(s, level="symbol") if hay else pd.DataFrame(columns=["open", "close"])
        if hay:
            b = b[b.index + pd.Timedelta(minutes=15) <= pd.Timestamp(ahora)]  # solo velas cerradas
        salida[s] = b
    return salida


def cierre_previo(simbolos: list[str], hoy) -> dict[str, float]:
    from herramientas import vigilar_tom
    c = vigilar_tom.descargar(simbolos)
    c = c[c.index < pd.Timestamp(hoy)]
    return {s: float(c[s].dropna().iloc[-1]) for s in simbolos if s in c and c[s].notna().any()}


def _al_cierre(vence: datetime, ahora: datetime) -> bool:
    """¿Conviene dejar ya una orden al cierre? Solo antes de las 15:50 (luego Alpaca la rechaza)."""
    return USAR_CLS and ahora.time() < CIERRE_FORZADO and (vence.time() >= LIMITE_FIABLE or ahora.time() >= DESDE_CIERRE)


@functools.lru_cache(maxsize=64)
def _cierre_mercado(dia) -> hora:
    """Hora de cierre NYSE de ese día (13:00 en los cierres anticipados); 16:00 si el calendario no responde."""
    try:
        import pandas_market_calendars as mcal

        s = mcal.get_calendar("NYSE").schedule(start_date=dia, end_date=dia)
        if len(s):
            return s["market_close"].iloc[0].tz_convert(NY).time()
    except Exception as e:  # noqa: BLE001 - sin calendario se usa el cierre normal
        print(f"Calendario NYSE no disponible: {e}", flush=True)
    return hora(16, 0)


def _limite(ahora: datetime) -> hora:
    """Desde esta hora se cierra todo con orden normal y no se abre nada (sin CLS, la de las 15:35 es la última).
    En días de cierre anticipado se adelanta lo mismo que el cierre."""
    fin = datetime.combine(ahora.date(), _cierre_mercado(ahora.date()))
    base = CIERRE_FORZADO if USAR_CLS else CIERRE_SEGURO
    return (fin - (datetime.combine(ahora.date(), hora(16, 0)) - datetime.combine(ahora.date(), base))).time()


def _ejecutada(cli, orden_id: str, enviar: bool, intentos: int = 10) -> bool:
    """Espera (hasta ~20 s) a que se llene la compra; sin la posición, Alpaca rechazaría la venta."""
    if not enviar:
        return True
    for i in range(intentos):
        if cli.get_order_by_id(orden_id).filled_avg_price:
            return True
        if i < intentos - 1:
            time.sleep(2)
    return False


def _estado(r) -> str:
    return str(getattr(r, "status", "") or "").lower().split(".")[-1]


def _quitar_red(cli, red_id: str, enviar: bool, intentos: int = 10) -> str:
    """Cancela la venta al cierre de seguridad. Devuelve «cancelada», «ejecutada» o «sigue» (no se pudo)."""
    if not enviar:
        return "cancelada"
    try:
        cli.cancel_order_by_id(red_id)
    except Exception as e:  # noqa: BLE001 - Alpaca no deja cancelar una orden ya llenada o ya en subasta
        print(f"No se pudo cancelar la red {red_id}: {e}", flush=True)
    for i in range(intentos):  # la cancelación es asíncrona: hasta que no termine, las acciones siguen retenidas
        r = cli.get_order_by_id(red_id)
        if r.filled_avg_price:
            return "ejecutada"
        if _estado(r) in MUERTAS:
            return "cancelada"
        if i < intentos - 1:
            time.sleep(1)
    return "sigue"


def tardia(o: dict) -> bool:
    """¿La salida llegó tan tarde que el resultado ya no mide la estrategia (p. ej. vendida al día siguiente)?"""
    if "salida_hora" not in o:
        return False
    salida, vence = datetime.fromisoformat(o["salida_hora"]), datetime.fromisoformat(o["vence"])
    if o.get("salida_tipo") == "red":  # salió con la red al cierre porque no llegó la corrida del vencimiento
        return datetime.combine(vence.date(), CIERRE_FORZADO, vence.tzinfo) - vence > TOLERANCIA_SALIDA
    if o.get("salida_tipo") == "al_cierre":
        return False
    return salida - vence > TOLERANCIA_SALIDA


def latido(ahora: datetime) -> None:
    """Anota una corrida con mercado abierto (para saber si el despertador de la nube funciona)."""
    d = json.loads(LATIDOS.read_text(encoding="utf-8")) if LATIDOS.exists() else {}
    d.setdefault(ahora.date().isoformat(), []).append(ahora.strftime("%H:%M"))
    d = dict(sorted(d.items())[-30:])
    LATIDOS.parent.mkdir(exist_ok=True)
    LATIDOS.write_text(json.dumps(d), encoding="utf-8")


def esperadas(dia: str) -> int:
    """Corridas esperadas ese día: cada 30 min de 9:35 al cierre real (7 en los cierres de las 13:00)."""
    fin = _cierre_mercado(datetime.fromisoformat(dia).date())
    return min(ESPERADAS, int((fin.hour * 60 + fin.minute - (9 * 60 + 35)) // 30) + 1)


def aviso_latidos(hoy: str, margen: int = 3) -> str | None:
    """Aviso si la última sesión con registro (anterior a `hoy`) tuvo muy pocas corridas de horas."""
    if not LATIDOS.exists():
        return None
    d = {k: v for k, v in json.loads(LATIDOS.read_text(encoding="utf-8")).items() if k < hoy}
    if not d:
        return None
    dia = max(d)
    n = len(set(d[dia]))
    if n >= esperadas(dia) - margen:
        return None
    return (f"El {dia} solo hubo {n} de {esperadas(dia)} revisiones de horas ({', '.join(sorted(set(d[dia])))} NY): "
            "el despertador de la nube falló; las salidas de horas quedaron a cargo de la red al cierre.")


def paso(cli, ahora: datetime, enviar: bool, barras=None, prev=None) -> list[str]:
    """Una revisión: completa precios, cierra lo vencido y abre lo que toque. Devuelve lo que hizo.
    `barras` y `prev` se pueden pasar ya calculados (pruebas)."""
    hechos, ops, hoy = [], leer(), ahora.date().isoformat()
    if enviar:
        for o in ops:  # precios reales de ejecución
            for clave, pid in (("precio_entrada", "entrada_id"), ("precio_salida", "salida_id")):
                if pid in o and o.get(clave) is None and "salida_estado" not in o:
                    r = cli.get_order_by_id(o[pid])
                    o[clave] = float(r.filled_avg_price) if r.filled_avg_price else None
                    estado = _estado(r)
                    if pid == "salida_id" and o[clave] is None and estado in MUERTAS:
                        if o["fecha"] == hoy:  # la salida no se hizo: se vuelve a cerrar en esta misma corrida
                            for k in ("salida_id", "salida_hora", "salida_tipo"):
                                o.pop(k, None)
                        else:  # de otro día: la posición ya la absorbió la cuenta diaria; no se cuenta
                            o["salida_estado"] = estado

    def mandar(simbolo, lado, cantidad, etiqueta, al_cierre=False):
        if not enviar:
            return f"plan-{uuid.uuid4().hex[:6]}"
        from alpaca.common.exceptions import APIError
        from alpaca.trading.enums import OrderSide, TimeInForce
        from alpaca.trading.requests import MarketOrderRequest
        tif = TimeInForce.CLS if al_cierre else TimeInForce.DAY
        try:
            r = cli.submit_order(MarketOrderRequest(symbol=simbolo, qty=cantidad, time_in_force=tif,
                                                    side=OrderSide.BUY if lado == "buy" else OrderSide.SELL,
                                                    client_order_id=f"probable-h-{etiqueta[:20]}-{uuid.uuid4().hex[:8]}"))
        except APIError as e:
            # Alpaca rechaza, p. ej., una compra si otro libro ya tiene una venta al cierre del mismo símbolo
            # («potential wash trade»). Se anota y se sigue: una orden rechazada no debe tumbar la corrida.
            hechos.append(f"rechazada {lado} {etiqueta} {simbolo}: {str(e)[:120]}")
            return None
        return str(r.id)

    def red_es_salida(o, tipo="al_cierre"):
        o["salida_id"], o["salida_hora"], o["salida_tipo"] = o.pop("red_id"), ahora.isoformat(), tipo

    abierto = ahora.time() < hora(16, 0)  # main() solo llama con el mercado abierto, salvo la corrida de cierre
    for o in ops:  # salidas: al vencer, a la hora de cierre forzado o con orden al cierre
        if "salida_id" in o or "salida_estado" in o:
            continue
        vence = datetime.fromisoformat(o["vence"])
        if o.get("red_id") and (o["fecha"] != hoy or not abierto or ahora.time() >= CIERRE_FORZADO):
            # Ya no se puede cancelar la red (o no hubo corrida a tiempo): la salida es la red.
            red_es_salida(o, "red" if ahora >= vence + TOLERANCIA_SALIDA else "al_cierre")
            hechos.append(f"sale con la red al cierre {o['estrategia']} {o['simbolo']}")
        elif ahora >= vence - HOLGURA or ahora.time() >= _limite(ahora) or o["fecha"] != hoy:
            if o.get("red_id"):
                quitar = _quitar_red(cli, o["red_id"], enviar)
                if quitar != "cancelada":  # ya se ejecutó o sigue retenida: esa es la salida
                    red_es_salida(o)
                    hechos.append(f"sale con la red al cierre {o['estrategia']} {o['simbolo']}")
                    continue
                o["red_cancelada"] = o.pop("red_id")
            sid = mandar(o["simbolo"], "sell", o["cantidad"], o["estrategia"])
            if sid is None:  # rechazada: la próxima corrida vuelve a intentar la salida
                continue
            o["salida_id"], o["salida_hora"] = sid, ahora.isoformat()
            hechos.append(f"cierra {o['estrategia']} {o['simbolo']}" + (" (tarde)" if tardia(o) else ""))
        elif _al_cierre(vence, ahora):
            if o.get("red_id"):  # la red ya es una orden al cierre: no hace falta otra
                red_es_salida(o)
            else:
                sid = mandar(o["simbolo"], "sell", o["cantidad"], o["estrategia"], al_cierre=True)
                if sid is None:
                    continue
                o["salida_id"], o["salida_hora"], o["salida_tipo"] = sid, ahora.isoformat(), "al_cierre"
            hechos.append(f"cierra al cierre {o['estrategia']} {o['simbolo']}")
        elif USAR_CLS and not o.get("red_id") and _ejecutada(cli, o["entrada_id"], enviar, intentos=1):
            red = mandar(o["simbolo"], "sell", o["cantidad"], o["estrategia"], al_cierre=True)
            if red is not None:
                o["red_id"] = red
                hechos.append(f"red al cierre {o['estrategia']} {o['simbolo']}")
    hechas = {o["estrategia"] for o in ops if o["fecha"] == hoy}
    pendientes = {n: e for n, e in ESTRATEGIAS.items() if n not in hechas and _h(e[2]) <= ahora.time() <= _h(e[3])}
    if pendientes and ahora.time() < _limite(ahora):
        simbolos = sorted({e[0] for e in pendientes.values()})
        barras = barras if barras is not None else barras_hoy(simbolos, ahora)
        prev = prev if prev is not None else cierre_previo(simbolos, ahora.date())
        for n, (s, cond, _, _, minutos) in pendientes.items():
            b = barras.get(s, pd.DataFrame())
            if b.empty or not cond(b, prev.get(s), ahora):
                continue
            precio = float(b["close"].iloc[-1])
            cantidad = float(int(CAPITAL / precio))  # acciones enteras: Alpaca no acepta fracciones al cierre
            if s not in cp.PERMITIDOS or cantidad * precio > cp.TOPE_ORDEN or cantidad <= 0:
                continue
            vence = min(ahora + timedelta(minutes=minutos), datetime.combine(ahora.date(), CIERRE_FORZADO, NY))
            eid = mandar(s, "buy", cantidad, n)
            if eid is None:  # rechazada: no hay operación que seguir
                continue
            ops.append({"fecha": hoy, "estrategia": n, "simbolo": s, "cantidad": cantidad, "senal_precio": precio,
                        "entrada_hora": ahora.isoformat(), "vence": vence.isoformat(),
                        "entrada_id": eid, "precio_entrada": None, "precio_salida": None})
            hechos.append(f"abre {n} {s} {cantidad}")
            if USAR_CLS and _ejecutada(cli, ops[-1]["entrada_id"], enviar):
                o = ops[-1]
                sid = mandar(s, "sell", cantidad, n, al_cierre=True)
                if sid is None:  # rechazada: la próxima corrida pone la red o la salida
                    pass
                elif _al_cierre(vence, ahora):  # no habrá otra corrida fiable antes del cierre: sale ya al cierre
                    o["salida_id"], o["salida_hora"], o["salida_tipo"] = sid, ahora.isoformat(), "al_cierre"
                    hechos.append(f"cierra al cierre {n} {s}")
                else:  # red de seguridad: si no llega la corrida del vencimiento, sale igual al cierre
                    o["red_id"] = sid
                    hechos.append(f"red al cierre {n} {s}")
    if enviar:
        guardar(ops)
        RESUMEN.write_text(informe(ops), encoding="utf-8")
    return hechos


def informe(ops: list[dict]) -> str:
    """Estimación por estrategia con las operaciones cerradas: aciertos, media en pb, intervalo 90 % (bootstrap)."""
    filas = []
    rng = np.random.default_rng(0)
    for n in ESTRATEGIAS:
        r = np.array([(o["precio_salida"] / o["precio_entrada"] - 1) * 1e4 for o in ops
                      if o["estrategia"] == n and o.get("precio_entrada") and o.get("precio_salida") and not tardia(o)])
        if len(r) == 0:
            filas.append(f"| {n} | 0 | – | – | – |")
            continue
        lo, hi = np.quantile(rng.choice(r, (2000, len(r))).mean(1), [0.05, 0.95])
        filas.append(f"| {n} | {len(r)} | {100 * (r > 0).mean():.0f} % | {r.mean():+.1f} | {lo:+.1f} a {hi:+.1f} |")
    return "\n".join(["# Cuenta paper, corto plazo (horas)", "",
                      ("Generado por `herramientas/paper_intradia.py`. Dinero simulado. Precios reales de ejecución de la "
                      "cuenta paper (Alpaca no cobra comisión; el diferencial ya está en los precios)."), "",
                      ("Una estrategia solo es candidata si su intervalo queda por encima de 0 **y** le gana a `azar_horas` "
                      "durante muchas operaciones. Con pocas operaciones el intervalo es muy ancho: es normal."), "",
                      "| estrategia | operaciones cerradas | ganadoras | media pb | intervalo 90 % pb |",
                      "|---|---:|---:|---:|---:|", *filas, "", *_pie(ops)])


def _pie(ops: list[dict]) -> list[str]:
    """Lo que no entra en la tabla: salidas tardías (no miden la estrategia) y corridas por sesión."""
    pie = []
    tard = [o for o in ops if tardia(o)]
    if tard:
        pie.append(f"Fuera de la tabla: {len(tard)} operación(es) con salida tardía (más de "
                   f"{int(TOLERANCIA_SALIDA.total_seconds() // 60)} min después del vencimiento), porque no miden la "
                   "estrategia: " + "; ".join(f"{o['fecha']} {o['estrategia']}" for o in tard) + ".")
    if LATIDOS.exists():
        d = json.loads(LATIDOS.read_text(encoding="utf-8"))
        ult = sorted(d)[-5:]
        pie.append("Revisiones con mercado abierto (hechas de esperadas): "
                   + ", ".join(f"{k}: {len(set(d[k]))} de {esperadas(k)}" for k in ult) + ".")
    return [y for x in pie for y in (x, "")]


def main(argv: list[str] | None = None) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--enviar", action="store_true", help="mandar las órdenes a la cuenta paper")
    ap.add_argument("--bucle", action="store_true", help="revisar cada 2 minutos hasta las 16:00 de Nueva York")
    args = ap.parse_args(argv if argv is not None else sys.argv[1:])
    if cp.PARAR.exists():
        print(f"Detenido: existe {cp.PARAR}")
        return
    if args.enviar and cp.nube_activa():
        print("La cuenta paper la opera la nube (rama estado-paper): la laptop no manda órdenes.")
        return
    cli = cp.cliente_paper()
    while True:
        ahora = datetime.now(NY)
        if cli.get_clock().is_open:
            if args.enviar:
                latido(ahora)
            for h in paso(cli, ahora, args.enviar):
                print(f"{ahora:%H:%M} {h}", flush=True)
        elif not args.bucle or ahora.time() >= hora(16, 0):
            if args.enviar:
                paso(cli, ahora, args.enviar)  # completa los precios de ejecución del día
            break
        if not args.bucle or cp.PARAR.exists():
            break
        time.sleep(PAUSA)


if __name__ == "__main__":
    main()
