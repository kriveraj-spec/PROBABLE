"""PROBABLE en todos los mercados de Alpaca, las 24 horas, en una cuenta PAPER aparte. Dinero simulado.

Usa las claves ALPACA_MERCADOS_API_KEY y ALPACA_MERCADOS_SECRET_KEY, de otra cuenta paper: así no choca con los libros que ya
corren. Se niega a operar si la clave no es de paper (PK), si es la misma cuenta de siempre o si la cuenta nueva ya traía
posiciones ajenas. Reglas en `probable/mercados.py`, prueba en `investigacion/LAB_TM1.md`, guía en
`coordinacion/Todos_los_mercados.md`. Para apagarlo: crear `coordinacion/APAGAR_MERCADOS` en main.

Uso: uv run python -m herramientas.mercados plan      (lee y cuenta qué haría; no manda órdenes)
     uv run python -m herramientas.mercados operar    (una pasada con órdenes)
     uv run python -m herramientas.mercados esperar --minutos N
     uv run python -m herramientas.mercados sondeo    (qué cripto se puede operar y cuánto cuesta cada activo)"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from herramientas.red import reintentar
from probable import criterio as cr
from probable import mercados as mk
from probable import opciones as op
from probable import tiempos as tt
from probable import volver as vo

RAIZ = Path(__file__).resolve().parents[1]
NY, LIMA = ZoneInfo("America/New_York"), ZoneInfo("America/Lima")
LIBRO = RAIZ / "salidas" / "mercados" / "operaciones.json"
MEDIDO = RAIZ / "calibraciones" / "mercados.json"
VOLVER = RAIZ / "calibraciones" / "labsv1.json"  # con qué regla se sale y vuelve a entrar
OPCIONES = RAIZ / "calibraciones" / "labcr2.json"  # lo que dejó cada opción en la historia
TIEMPOS = RAIZ / "calibraciones" / "tiempos.json"  # cuánto tardan las operaciones iguales (LAB-TT1)
INFORME = RAIZ / "coordinacion" / "Mercados.md"
APAGAR = RAIZ / "coordinacion" / "APAGAR_MERCADOS"
MINUTOS = (2, 32)  # cada media hora, con la vela de cripto recién cerrada
RETRASO = timedelta(minutes=16)  # el SIP gratis llega 15 minutos tarde
VIEJA = {True: timedelta(hours=2), False: timedelta(hours=1, minutes=30)}  # cripto / bolsa: con datos más viejos no se entra
PERDIDA_DIA = 0.02  # con esta caída en el día ya no abre nada nuevo hasta mañana; lo abierto se sigue cuidando
MINIMO = {True: 11.0, False: 2.0}  # US$ por orden: Alpaca pide 10 en cripto y 1 en acciones
VENDE_CRIPTO = 10.0  # al vender se llega hasta el mínimo de Alpaca: una entrada de US$ 12 puede salir aunque caiga 16 %
LLENADO = 20  # segundos que espera a que una orden se llene
INTENTOS, DESCANSO = 3, timedelta(hours=6)  # tras tantas compras seguidas sin llenarse, un activo se reintenta cada tanto


# ---------------- conexión ----------------
def _cliente(clave: str, secreto: str):
    from alpaca.trading.client import TradingClient
    if not clave.startswith("PK"):
        raise RuntimeError("la clave no es de una cuenta paper: no se opera")
    cli = TradingClient(clave, secreto, paper=True)
    url = getattr(cli, "_base_url", "")
    if "paper-api" not in str(getattr(url, "value", url)):
        raise RuntimeError("el cliente no apunta a paper-api.alpaca.markets: no se opera")
    return cli


def cuenta_aparte():
    """La cuenta paper nueva. None si Rivera todavía no guardó sus claves."""
    clave, secreto = (os.getenv(f"ALPACA_MERCADOS_{x}") or "" for x in ("API_KEY", "SECRET_KEY"))
    if not clave or not secreto:
        return None
    cli = _cliente(clave, secreto)
    otra, otro_secreto = os.getenv("ALPACA_API_KEY") or "", os.getenv("ALPACA_SECRET_KEY") or ""
    if not otra or not otro_secreto:
        raise RuntimeError("faltan las claves de la cuenta de siempre: sin ellas no puedo comprobar que esta es otra")
    if clave == otra or cli.get_account().account_number == _cliente(otra, otro_secreto).get_account().account_number:
        raise RuntimeError("es la misma cuenta paper de siempre: hace falta una aparte, no se opera")
    return cli


def lista_cripto(cli) -> dict[str, dict]:
    from alpaca.trading.enums import AssetClass, AssetStatus
    from alpaca.trading.requests import GetAssetsRequest
    return {a.symbol: {"minimo": float(a.min_order_size or 0), "paso": float(a.min_trade_increment or 1e-9), "corto": bool(a.shortable),
                       "tic": float(a.price_increment or 0)}
            for a in cli.get_all_assets(GetAssetsRequest(asset_class=AssetClass.CRYPTO, status=AssetStatus.ACTIVE)) if a.tradable}


# ---------------- datos ----------------
def _clientes_datos():
    from alpaca.data.historical import CryptoHistoricalDataClient, StockHistoricalDataClient
    k, s = os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY")
    return StockHistoricalDataClient(k, s), CryptoHistoricalDataClient(k, s)


def velas(simbolos: list[str], desde: datetime, hasta: datetime) -> dict[str, pd.DataFrame]:
    """Velas de 30 minutos ya cerradas en `hasta`, por símbolo. En bolsa, solo la sesión regular."""
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.requests import CryptoBarsRequest, StockBarsRequest
    from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
    acc, cri = _clientes_datos()
    media, out = TimeFrame(30, TimeFrameUnit.Minute), {}
    for cripto in (False, True):
        ss = [s for s in simbolos if mk.es_cripto(s) is cripto]
        if not ss:
            continue
        if cripto:
            b = reintentar(lambda ss=ss: cri.get_crypto_bars(CryptoBarsRequest(symbol_or_symbols=ss, timeframe=media, start=desde, end=hasta))).df
        else:
            b = reintentar(lambda ss=ss: acc.get_stock_bars(StockBarsRequest(symbol_or_symbols=ss, timeframe=media, start=desde, end=hasta,
                                                                              feed=DataFeed.SIP, adjustment=Adjustment.ALL))).df
        if b.empty:
            continue
        b = b.reset_index()
        b = b.loc[b.timestamp + pd.Timedelta(minutes=30) <= pd.Timestamp(hasta)]
        if not cripto:
            t = b.timestamp.dt.tz_convert(NY)
            m = t.dt.hour * 60 + t.dt.minute
            b = b.loc[(m >= 570) & (m < 960)]
        out |= {s: g.sort_values("timestamp").reset_index(drop=True) for s, g in b.groupby("symbol")}
    return out


def cotizar(pares: list[str]) -> dict[str, tuple[float, float]]:
    """(compra, venta) de ahora en cripto. Si no responde, se sigue solo con las velas."""
    from alpaca.data.requests import CryptoLatestQuoteRequest
    try:
        q = reintentar(lambda: _clientes_datos()[1].get_crypto_latest_quote(CryptoLatestQuoteRequest(symbol_or_symbols=pares)))
        return {s: (float(x.bid_price), float(x.ask_price)) for s, x in q.items() if x.ask_price >= x.bid_price > 0}
    except Exception as e:  # noqa: BLE001
        print(f"::warning::sin cotizaciones de cripto: {str(e)[:120]}")
        return {}


def pensar_cerebro(simbolos: list[str], ahora: datetime) -> dict[str, tuple[int, str, str]]:
    """Qué dice hoy el cerebro de PROBABLE de cada activo: (hacia dónde se inclina, acción, fecha de salida)."""
    try:
        from herramientas import mente as hm
        from probable import mente, trader
        s = mente.conocer(estado=hm._estado_git())  # lo último que vio, aprendió y decidió, de sus ramas
        hm.sentir(s)
        votos = trader._votos(s, ahora)
        ds = {a: trader.decidir(s, a, ahora, votos) for a in simbolos}
        return {a: (d.inclina, d.accion, d.salida) for a, d in ds.items()}
    except Exception as e:  # noqa: BLE001 — sin cerebro se sigue con el gráfico y la memoria, y se dice
        print(f"::warning::el cerebro no respondió: {str(e)[:200]}")
        return {}


# ---------------- una pasada ----------------
def precio_ahora(vela: float, cotiza: tuple[float, float] | None) -> tuple[float, bool]:
    """El de la vela, o la cotización si la vela no se le parece (y True)."""
    medio = float(np.mean(cotiza)) if cotiza else vela
    return (medio, True) if abs(np.log(vela / medio)) > mk.LEJOS else (vela, False)


def _ya_toca_salir(sale_el: str, ny: datetime) -> bool:
    """Las señales del cerebro salen en la última hora de su fecha: dos pasadas antes del cierre, también si cierra temprano."""
    from probable import trader
    hoy = ny.date().isoformat()
    return hoy > sale_el or (hoy == sale_el and ny >= trader.cierre(ny.date()) - timedelta(hours=1))


def decidir(ops: list[dict], uni: dict[str, str], vs: dict[str, pd.DataFrame], cerebro: dict, medido: dict, capital: float,
            ahora: datetime, bolsa: bool, abrir: bool, cotiza: dict[str, tuple[float, float]] | None = None,
            pausa: frozenset[str] = frozenset(), clases: dict | None = None, tabla: dict | None = None,
            regla: vo.Regla | None = None) -> tuple[list[tuple[dict, str]], list[dict]]:
    """(operaciones por cerrar con su motivo, operaciones nuevas). Primero lo abierto, después lo nuevo. `cotiza`: compra y
    venta de ahora; si la vela no se le parece, se cuida lo abierto con la cotización y no se entra. `pausa`: sin compras. `tabla`: lo que
    dejó cada opción (LAB-CR2); con ella, una de cada tres entradas de bolsa la maneja `probable/opciones.py`.
    `regla`: cuándo salirse y volver (LAB-SV1); con ella, otra de cada tres la maneja `probable/volver.py`."""
    hora, ny = ahora.isoformat(timespec="seconds"), ahora.astimezone(NY)
    cierran, nuevas, mem = [], [], mk.memoria([o for o in ops if not o.get("control") and not o.get("opciones") and not o.get("idea")
                                   and not (o.get("por_que_cerro") or "").startswith(vo.DUDA)])  # sin las que dejaron su plan
    spy = float(vs["SPY"].close.iloc[-1]) if "SPY" in vs else None
    quieto, puesto = _puesto(ops, vs, relleno=True), _puesto(ops, vs, relleno=False)
    for s, grupo in uni.items():
        cripto, v = mk.es_cripto(s), vs.get(s)
        if v is None or not (cripto or bolsa) or ahora - (v.timestamp.iloc[-1] + pd.Timedelta(minutes=30)) > VIEJA[cripto]:
            continue  # cerrado o con datos viejos: ni entra ni sale a ciegas
        c, h, lado = v.close.to_numpy(float), v.high.to_numpy(float), mk.costo(s, grupo, medido)
        precio, vela = float(c[-1]), v.timestamp.iloc[-1].isoformat()
        precio, falsa = precio_ahora(precio, (cotiza or {}).get(s))
        ciego = falsa or mk.velas_rotas(c)  # las lecturas no valen; objetivo, freno y plazo sí, con la cotización
        inclina, accion, sale_el = cerebro.get(s, (0, "", ""))
        mias = [o for o in mk.abiertas(ops, reales=False) if o["simbolo"] == s]
        for o in mias:
            if o["lectura"] == "cerebro" and _ya_toca_salir(o["sale_el"], ny):
                cierran.append((o, "llegó la fecha de salida que fijó el cerebro"))

        def nueva(lectura: str, usd: float, porque: str, s=s, grupo=grupo, precio=precio, vela=vela, inclina=inclina, **mas) -> dict:
            return {"id": uuid.uuid4().hex[:10], "simbolo": s, "grupo": grupo, "lectura": lectura, "abierta": hora, "vela": vela,
                    "precio": precio, "usd_entrada": round(usd, 2), "cantidad": usd / precio, "porque": porque, "cerebro": inclina,
                    "cerrada": None, **mas}
        candidatas = []
        if not any(o["lectura"] == "presencia" for o in mias):
            candidatas.append(nueva("presencia", mk.monto("presencia", grupo, uni, capital), "estar siempre en este mercado"))
        if accion == "COMPRAR" and sale_el and not _ya_toca_salir(sale_el, ny) and not any(o["lectura"] == "cerebro" for o in mias):
            candidatas.append(nueva("cerebro", 3 * mk.monto("cerebro", grupo, uni, capital), "señal que ganó su voto en el cerebro", sale_el=sale_el))
        for plazo, n in mk.PLAZOS.items() if len(c) >= mk.HISTORIA else ():
            x = mk.leer(h, c, n)
            normal, animo = float(x["normal"][-1]), int(tt.animo(x["normal"])[-1])
            for lectura in (*mk.LECTURAS, "moneda"):
                suyas = [o for o in mias if o["lectura"] == lectura and o.get("plazo") == plazo]
                rota = not ciego and bool(x["sale"][lectura][-1])
                for o in ops:  # las que ya vendió y su plan todavía tendría abiertas
                    if (o.get("maneja") and not o.get("idea") and o.get("cerrada") and not o.get("anulada") and "segun_plan" not in o
                            and (o["simbolo"], o["lectura"], o["plazo"]) == (s, lectura, plazo)):
                        _intentar(op.segun_plan, o, precio, int((v.timestamp > pd.Timestamp(o["vela"])).sum()), rota, spy, hora)
                for o in suyas:
                    velas_pasadas = int((v.timestamp > pd.Timestamp(o["vela"])).sum())
                    if o.get("maneja") == "volver":
                        raiz = next((z for z in ops if z["id"] == o.get("idea")), o)
                        de_idea = int((v.timestamp > pd.Timestamp(raiz["vela"])).sum())
                        if raiz is o:
                            _intentar(op.segun_plan, o, precio, velas_pasadas, rota, spy, hora)
                        duda = None if ciego or regla is None else _intentar(_fuerza, v, vs.get("SPY"), n)
                        motivo = _intentar(vo.decidir, o, precio, velas_pasadas, de_idea, rota, duda, regla, spy, hora,
                                           si_falla=lambda o=o, k=velas_pasadas, r=rota, p=precio: mk.salida(o, p, k, r))
                    elif o.get("maneja"):
                        fuerza = None if ciego else _intentar(_fuerza, v, vs.get("SPY"), n)
                        motivo = _intentar(op.decidir, o, precio, velas_pasadas, rota, fuerza, tabla or {}, spy, hora,
                                           si_falla=lambda o=o, k=velas_pasadas, r=rota, p=precio: mk.salida(o | (o.get("plan") or {}), p, k, r))
                    else:
                        motivo = mk.salida(o, precio, velas_pasadas, rota)
                    if motivo:
                        cierran.append((o, motivo))
                quedan = len(suyas) - sum(o is z for o in suyas for z, _ in cierran)
                for o in ops if regla is not None and not ciego and lectura != "moneda" else ():  # ideas que están fuera: ¿ya toca volver?
                    if (quedan < mk.POR_LECTURA and o.get("maneja") == "volver" and not o.get("idea") and o.get("cerrada") and not o.get("anulada")
                            and (o["simbolo"], o["lectura"], o["plazo"]) == (s, lectura, plazo)
                            and (de_idea := int((v.timestamp > pd.Timestamp(o["vela"])).sum())) < o["vence"]):
                        otra = _intentar(vo.volver, ops, o, precio, de_idea, rota, _intentar(_fuerza, v, vs.get("SPY"), n), regla, lado)
                        if otra:
                            quedan += 1
                            candidatas.append(nueva(lectura, o["usd_entrada"], "volví: el gráfico apoya otra vez la idea", plazo=plazo, confianza=o.get("confianza"),
                                                    entra_vela=precio, spy_entra=spy, **otra))
                ultima = max((o["vela"] for o in ops if (o["simbolo"], o["lectura"], o.get("plazo")) == (s, lectura, plazo)), default=None)
                lejos = ultima is None or int((v.timestamp > pd.Timestamp(ultima)).sum()) >= n // 2
                quiere = mk.moneda(s, plazo, vela) if lectura == "moneda" else bool(x["entra"][lectura][-1])
                if not (quiere and not ciego and lejos and quedan < mk.POR_LECTURA and mk.paga(normal, lado)):
                    continue
                obj, fre = mk.niveles(precio, normal)
                control = lectura == "moneda"
                f = 1.0 if control else mk.confianza(mem, lectura, plazo, grupo, inclina)
                entero = mk.monto(lectura, grupo, uni, capital)
                usd = max(f * entero, min(entero, 1.1 * MINIMO[cripto]))  # la razón que pierde sigue practicando, con lo mínimo
                if cripto:
                    usd = min(usd, mk.ENTRADA_CRIPTO)
                candidatas.append(nueva(lectura, usd, mk.PORQUE[lectura], plazo=plazo, objetivo=obj, freno=fre,
                                        vence=mk.VENCE * n, confianza=round(f, 2), **tt.plan(clases, lectura, plazo, animo, grupo),
                                        **({"control": True} if control else {})))
                if tabla is not None and op.le_toca(candidatas[-1]["id"], s, lectura):
                    candidatas[-1]["maneja"] = "opciones"
                elif regla is not None and vo.le_toca(candidatas[-1]["id"], s, lectura):
                    candidatas[-1] |= {"maneja": "volver", "entra_vela": precio, "spy_entra": spy,
                                       "costo_vuelta": 2 * (lado + mk.costo("SPY", "EE. UU.", medido))}
        for o in candidatas:
            if o.get("control"):
                nuevas.append(o)
            elif (abrir and s not in pausa and not falsa and puesto + o["usd_entrada"] <= mk.TOPE * capital
                  and (bolsa or quieto + puesto + o["usd_entrada"] <= mk.LLENO * capital)):  # de noche no se puede vender el relleno
                nuevas.append(o)
                puesto += o["usd_entrada"]
    return cierran, nuevas


def _intentar(f, *a, si_falla=lambda: None):
    """Escoger es un añadido: si falla se avisa y la cuenta sigue con el plan, sin perder la pasada."""
    try:
        return f(*a)
    except Exception as e:  # noqa: BLE001
        print(f"::warning::escoger la mejor opción falló ({f.__name__}): {type(e).__name__}: {str(e)[:160]}")
        return si_falla()


def _fuerza(v: pd.DataFrame, spy: pd.DataFrame | None, n: int) -> int | None:
    """Cuántas de las seis señales del criterio están a favor en la última vela. None si falta SPY para comparar."""
    if spy is None or spy.timestamp.iloc[-1] < v.timestamp.iloc[-1]:
        return None
    guia = pd.Series(cr.va_arriba(spy.close.to_numpy(float), n), index=spy.timestamp).reindex(v.timestamp).fillna(False).to_numpy(bool)
    return int(cr.senales(*(v[k].to_numpy(float) for k in ("high", "low", "close", "volume")), n, guia)[-1].sum())


def _puesto(ops: list[dict], vs: dict[str, pd.DataFrame], relleno: bool) -> float:
    return sum(o["cantidad"] * float(vs[o["simbolo"]].close.iloc[-1]) if o["simbolo"] in vs else o["usd_entrada"]
               for o in mk.abiertas(ops) if (o["lectura"] == "relleno") is relleno)


def rellenar(ops: list[dict], uni: dict[str, str], vs: dict[str, pd.DataFrame], cierran: list[tuple[dict, str]], nuevas: list[dict],
             capital: float, ahora: datetime, abrir: bool) -> tuple[list[tuple[dict, str]], list[dict]]:
    """El dinero que ninguna operación usa va a los destinos del relleno, y sale de ahí cuando otra entrada lo pide. Solo con
    la bolsa abierta. Lo que se cierra ahora vuelve a entrar en esta misma pasada. Cambia `ops` al partir una compra."""
    def fresca(s: str) -> bool:
        return s in vs and ahora - (vs[s].timestamp.iloc[-1] + pd.Timedelta(minutes=30)) <= VIEJA[False]
    precio = {s: float(vs[s].close.iloc[-1]) for s in uni if not mk.es_cripto(s) and fresca(s)}
    usa = _puesto(ops, vs, relleno=False) + sum(o["usd_entrada"] for o in nuevas if not o.get("control"))
    usa -= sum(o["cantidad"] * float(vs[o["simbolo"]].close.iloc[-1]) for o, _ in cierran if not o.get("control") and o["simbolo"] in vs)
    libre = max(mk.TOPE * capital - usa, 0.0)
    fuerzas = {} if mk.RELLENO == "SPY" else {s: mk.fuerza(vs[s].high.to_numpy(float), vs[s].close.to_numpy(float)) for s in precio}
    meta = {s: w * libre for s, w in mk.destinos(fuerzas).items()}
    hora, fuera, dentro = ahora.isoformat(timespec="seconds"), [], []
    for s in sorted(set(meta) | {o["simbolo"] for o in mk.abiertas(ops) if o["lectura"] == "relleno"}):
        if s not in precio:
            continue
        mios = [o for o in mk.abiertas(ops) if o["simbolo"] == s and o["lectura"] == "relleno"]
        falta = meta.get(s, 0.0) - sum(o["cantidad"] for o in mios) * precio[s]
        if abs(falta) <= mk.MUEVE * capital and meta.get(s):
            continue
        if falta > 0 and abrir:
            dentro.append({"id": uuid.uuid4().hex[:10], "simbolo": s, "grupo": uni[s], "lectura": "relleno", "abierta": hora,
                           "vela": vs[s].timestamp.iloc[-1].isoformat(), "precio": precio[s], "usd_entrada": round(falta, 2),
                           "cantidad": falta / precio[s], "porque": "nadie más usa este dinero ahora", "cerebro": 0, "cerrada": None})
        vende = -falta / precio[s]
        for o in mios:  # primero lo más antiguo
            if vende <= 1e-6:
                break
            if o["cantidad"] > vende + 1e-6:
                o = mk.partir(o, vende, uuid.uuid4().hex[:10])
                ops.append(o)
            fuera.append((o, "otra operación pidió este dinero" if meta.get(s) else "dejó de ser de los que más suben"))
            vende -= o["cantidad"]
    return fuera, dentro


def _redondear(q: float, paso: float) -> float:
    return round(int(q / paso + 1e-6) * paso, 9)


def _llena(o) -> bool:
    """¿Se llenó entera? `filled_at` no sirve: Alpaca lo pone con la primera parte (29-dic-2026: 12 de 86 acciones de SPY)."""
    return float(o.filled_qty or 0) >= float(o.qty) * (1 - 1e-9)


def _esperar_llenado(cli, r, segundos: int):
    """La orden ya terminada: llena, o cancelada con lo que alcanzó a llenarse."""
    o = r
    for _ in range(segundos):
        o = cli.get_order_by_id(r.id)
        if _llena(o):
            return o
        time.sleep(1)
    try:
        cli.cancel_order_by_id(r.id)
    except Exception as e:  # noqa: BLE001 — se llenó justo antes de cancelarla
        print(f"::warning::no se pudo cancelar: {str(e)[:120]}")
    for _ in range(5):  # la cancelación tarda: lo que se llene mientras tanto también cuenta
        time.sleep(1)
        o = cli.get_order_by_id(r.id)
        if _llena(o) or o.canceled_at:
            break
    return o


def mandar(cli, s: str, delta: float, paso: float, limite: float | None = None) -> tuple[float, float]:
    """Una orden a mercado por el neto. Devuelve (cantidad llenada con signo, precio medio). En cripto, si no se llena nada,
    prueba una vez con precio `limite`: Alpaca acepta algunas monedas a mercado y nunca las llena."""
    from alpaca.trading.enums import OrderSide, TimeInForce
    from alpaca.trading.requests import LimitOrderRequest, MarketOrderRequest

    def orden(clase, **mas):
        return clase(symbol=s, qty=_redondear(abs(delta), paso), side=OrderSide.BUY if delta > 0 else OrderSide.SELL,
                     time_in_force=TimeInForce.GTC if mk.es_cripto(s) else TimeInForce.DAY,
                     client_order_id=f"mercados-{uuid.uuid4().hex[:16]}", **mas)
    o = _esperar_llenado(cli, cli.submit_order(orden(MarketOrderRequest)), LLENADO)
    if limite and o.canceled_at and not float(o.filled_qty or 0):
        try:
            o = _esperar_llenado(cli, cli.submit_order(orden(LimitOrderRequest, limit_price=limite)), LLENADO)
            print(f"{s}: a mercado no se llenó; con precio límite, {o.filled_qty or 0} de {o.qty}")
        except Exception as e:  # noqa: BLE001 — cuenta como no llenada
            print(f"::warning::{s}: Alpaca rechazó el precio límite ({str(e)[:120]})")
    q = float(o.filled_qty or 0)
    return (q if delta > 0 else -q), float(o.filled_avg_price or 0)


def _limite(s: str, delta: float, cotiza: dict[str, tuple[float, float]], tic: float) -> float | None:
    """1 % peor que la punta de enfrente, para que cruce. Redondeado al paso de precio de Alpaca."""
    if s not in cotiza or not tic:
        return None
    p = cotiza[s][1] * 1.01 if delta > 0 else cotiza[s][0] * 0.99
    return float(round(round(p / tic) * tic, 12)) or None


def en_pausa(fallas: dict[str, dict], ahora: datetime) -> frozenset[str]:
    return frozenset(s for s, f in fallas.items() if f["seguidas"] >= INTENTOS and ahora - datetime.fromisoformat(f["ultima"]) < DESCANSO)


def ejecutar(cli, ops: list[dict], cierran: list[tuple[dict, str]], nuevas: list[dict], sobra: dict[str, float], uni: dict[str, str],
             reglas: dict[str, dict], medido: dict, precios: dict[str, float], ahora: datetime,
             cotiza: dict[str, tuple[float, float]] | None = None, fallas: dict[str, dict] | None = None,
             caja: float = float("inf")) -> list[str]:
    """Junta lo de cada activo en una sola orden: Alpaca rechaza comprar y vender lo mismo a la vez. Lo que no se llenó no
    se anota como hecho: queda para la próxima pasada. `caja`: efectivo de la cuenta; una compra que no cabe espera."""
    hora, hecho, fallas = ahora.isoformat(timespec="seconds"), [], {} if fallas is None else fallas
    lado = {s: mk.costo(s, g, medido) for s, g in uni.items()}
    for o, motivo in cierran:
        if o.get("control"):
            mk.cerrar(o, precios[o["simbolo"]], hora, motivo, lado[o["simbolo"]])
    ops += [o for o in nuevas if o.get("control")]
    def neto(s: str) -> float:
        return precios[s] * (sum(o["cantidad"] for o in nuevas if o["simbolo"] == s and not o.get("control"))
                             - sum(o["cantidad"] for o, _ in cierran if o["simbolo"] == s and not o.get("control")) - sobra.get(s, 0.0))
    # Primero lo que se vende: con ese dinero se compra lo demás, sin deuda.
    for s in sorted({o["simbolo"] for o, _ in cierran} | {o["simbolo"] for o in nuevas} | (set(sobra) & set(precios)), key=lambda s: (neto(s) >= 0, s)):
        fuera = [(o, m) for o, m in cierran if o["simbolo"] == s and not o.get("control")]
        dentro = [o for o in nuevas if o["simbolo"] == s and not o.get("control")]
        vende = sum(o["cantidad"] for o, _ in fuera) + sobra.get(s, 0.0)
        delta = sum(o["cantidad"] for o in dentro) - vende
        if not fuera and not dentro and s not in sobra:
            continue
        r = reglas.get(s) or {"minimo": 0.0, "paso": 1e-6}
        q = _redondear(abs(delta), r["paso"])
        if delta and (q * precios[s] < (VENDE_CRIPTO if delta < 0 and mk.es_cripto(s) else MINIMO[mk.es_cripto(s)]) or q < r["minimo"]):
            continue  # muy chica: se juntará con la próxima
        if delta > 0 and q * precios[s] > caja:
            hecho.append(f"{s}: no alcanza el efectivo; espera a la próxima pasada")
            continue
        try:
            lleno, precio = mandar(cli, s, delta, r["paso"], _limite(s, delta, cotiza or {}, r.get("tic", 0.0))) if delta else (0.0, precios[s])
        except Exception as e:  # noqa: BLE001 — se dice y se reintenta en la próxima pasada
            hecho.append(f"{s}: Alpaca rechazó la orden ({str(e)[:120]})")
            continue
        caja -= lleno * precio
        parte = min(abs(lleno) / q, 1.0) if delta else 1.0
        if parte:
            fallas.pop(s, None)
        else:
            fallas[s] = {"seguidas": fallas.get(s, {}).get("seguidas", 0) + 1, "ultima": hora}
            hecho.append(f"{s}: la orden no se llenó; queda para la próxima pasada")
            continue
        # Llenado a medias: el lado que empuja la orden se achica para que el libro siga igual a la cuenta.
        if delta > 0:
            total = sum(o["cantidad"] for o in dentro)
            for o in dentro:
                o["cantidad"] *= (abs(lleno) + vende) / total
        elif delta and parte < 0.999:  # se cierra solo lo vendido, a su precio; el resto sigue abierto
            salio = (abs(lleno) + sum(o["cantidad"] for o in dentro)) / vende
            partes = []
            for o, m in fuera:
                partes.append((o | {"id": uuid.uuid4().hex[:10], "cantidad": o["cantidad"] * salio, "usd_entrada": round(o["usd_entrada"] * salio, 2)}, m))
                o |= {"cantidad": o["cantidad"] * (1 - salio), "usd_entrada": round(o["usd_entrada"] * (1 - salio), 2)}
            ops += [o for o, _ in partes]
            fuera = partes
            hecho.append(f"{s}: se vendió solo una parte; el resto sigue abierto")
        for o in dentro:
            o |= {"precio": precio, "usd_entrada": round(o["cantidad"] * precio, 2)} | (
                {"objetivo": o["objetivo"] * (1 if o.get("idea") else precio / o["precio"]), "freno": o["freno"] * precio / o["precio"]} if "objetivo" in o else {})
            ops.append(o)
        for o, m in fuera:
            mk.cerrar(o, precio, hora, m, lado[s])
        hecho.append(f"{s}: abrí {len(dentro)} y cerré {len(fuera)}")
    return hecho


# ---------------- estado e informe ----------------
def leer_libro() -> dict:
    d = json.loads(LIBRO.read_text(encoding="utf-8")) if LIBRO.exists() else {"inicio": None, "ops": [], "valor": []}
    for o in d["ops"]:  # hasta el 29-dic-2026 las de verdad pagaban dos veces la diferencia entre compra y venta
        if o.get("precio_salida") and not o.get("control"):
            mk.calificar(o, mk.comision(o["simbolo"]))
    return d


def guardar(d: dict) -> None:
    LIBRO.parent.mkdir(parents=True, exist_ok=True)
    tmp = LIBRO.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=0, allow_nan=False), encoding="utf-8")
    tmp.replace(LIBRO)


def _tabla(ops: list[dict], clave) -> list[str]:
    filas = []
    for k in sorted({clave(o) for o in ops}):
        x = [o for o in ops if clave(o) == k]
        c = [o["neto_pb"] for o in x if o.get("neto_pb") is not None]
        filas.append(f"| {k} | {sum(o['cerrada'] is None for o in x)} | {len(c)} | " + (f"{100 * np.mean(np.array(c) > 0):.0f} % | {np.mean(c) / 100:+.2f} % |" if c else "– | – |"))
    return filas


def informe(d: dict, uni: dict[str, str], valor: float, spy: float | None, hecho: list[str], ahora: datetime) -> str:
    ops = [o for o in d["ops"] if not o.get("anulada")]
    reales, ini = [o for o in ops if not o.get("control")], d["inicio"]
    gano = valor - ini["valor"]
    contra = f" SPY con el mismo dinero: US$ {ini['valor'] * (spy / ini['spy'] - 1):+,.2f}." if spy and ini.get("spy") else ""
    cab = "| {} | abiertas | cerradas | ganadoras | ganancia media tras costos |\n|---|---:|---:|---:|---:|"
    monedas = [o for o in ops if o.get("control")]
    return "\n".join([
        "# PROBABLE en todos los mercados", "",
        f"Cuenta paper aparte: **dinero simulado**. Última pasada: {ahora.astimezone(LIMA):%d-%m-%Y %H:%M} Lima ({ahora:%H:%M} UTC).", "",
        f"- **Va {'perdiendo' if gano < 0 else 'ganando'} US$ {abs(gano):,.2f}** desde el {ini['fecha'][:10]}, con US$ {ini['valor']:,.0f}.{contra}",
        f"- {len(mk.abiertas(ops))} operaciones abiertas en {len({o['simbolo'] for o in mk.abiertas(ops)})} de {len(uni)} activos.",
        (f"- Dinero trabajando: {100 * sum(o['usd_entrada'] for o in mk.abiertas(ops)) / valor:.0f} %"
        f" (de eso, {100 * sum(o['usd_entrada'] for o in mk.abiertas(ops) if o['lectura'] == 'relleno') / valor:.0f} % espera en el relleno a que otra operación lo pida)."),
        "- La ganancia de la cuenta la dice Alpaca, que en práctica puede no cobrar todas las comisiones. La de cada operación ya las descuenta.", "",
        "## Por mercado", "", cab.format("mercado"), *_tabla(reales, lambda o: o["grupo"]), "",
        "## Por razón", "", cab.format("razón"), *_tabla(reales, lambda o: mk.razon(o["lectura"], o.get("plazo", "")).strip()),
        *_tabla(monedas, lambda o: "moneda al aire (control, sin órdenes)"), "",
        *(["## Escoger la mejor opción en cada revisión", "", *(f"- {x}" for x in escoge), ""] if (escoge := _intentar(op.contar, ops)) else []),
        *(["## Salirse sin miedo y volver a entrar", "", *(f"- {x}" for x in vuelve), ""] if (vuelve := _intentar(vo.contar, ops)) else []),
        "Si una razón no le gana a la moneda, lo que gana es suerte o el mercado entero subiendo.", "",
        "## Última pasada", "", *([f"- {x}" for x in hecho] or ["- Nada que cambiar."]), ""])


def _reparto(cli, uni: dict[str, str]) -> tuple[float, dict[str, tuple[float, float]]]:
    """(patrimonio, mercado → (dólares puestos, ganancia sin cerrar)). Un corto cuenta en negativo. Solo lee."""
    valor, out = float(cli.get_account().equity), {}
    grupo = {s.replace("/", ""): g for s, g in uni.items()} | {"VOO": "EE. UU."}
    for p in cli.get_all_positions():
        g = grupo.get(p.symbol.replace("/", ""), "otros")
        usd, gana = out.get(g, (0.0, 0.0))
        out[g] = (usd + float(p.market_value or 0), gana + float(p.unrealized_pl or 0))
    return valor, out


def comparar(d: dict, nueva, siempre, uni: dict[str, str], spy: float | None, ahora: datetime) -> list[str]:
    """Las dos cuentas paper lado a lado, contadas desde la misma hora. No manda órdenes en ninguna."""
    (a, ra), (b, rb) = _reparto(nueva, uni), _reparto(siempre, uni)
    ini = d.setdefault("duelo", {"fecha": ahora.isoformat(timespec="seconds"), "nueva": a, "siempre": b, "spy": spy})
    pa, pb = 100 * (a / ini["nueva"] - 1), 100 * (b / ini["siempre"] - 1)
    ps = 100 * (spy / ini["spy"] - 1) if spy and ini.get("spy") else None
    va = "Van iguales" if abs(pa - pb) < 0.005 else f"Va ganando **la {'nueva' if pa > pb else 'de siempre'}** por {abs(pa - pb):.2f} puntos"
    desde = datetime.fromisoformat(ini["fecha"]).astimezone(LIMA)
    filas = [f"| {g} | {100 * ra.get(g, (0, 0))[0] / a:.0f} % | {ra.get(g, (0, 0))[1]:+,.0f} | {100 * rb.get(g, (0, 0))[0] / b:.0f} % | {rb.get(g, (0, 0))[1]:+,.0f} |"
             for g in sorted(set(ra) | set(rb))]
    return ["## Las dos cuentas, desde la misma hora", "",
            f"{va}, desde el {desde:%d-%m-%Y %H:%M} Lima: nueva {pa:+.2f} %, de siempre {pb:+.2f} %" + (f", SPY {ps:+.2f} %." if ps is not None else "."), "",
            "Dónde tiene el dinero cada una y cuánto gana o pierde lo que sigue abierto (US$):", "",
            "| mercado | nueva | gana | de siempre | gana |", "|---|---:|---:|---:|---:|", *filas, "",
            "La nueva lee el gráfico de cada activo cada media hora. La de siempre reparte el dinero entre sus libros, cada uno con su regla.", ""]


def pasada(cli, enviar: bool, cuenta_es_aparte: bool = True) -> None:
    ahora, d = datetime.now(UTC), leer_libro()
    medido = json.loads(MEDIDO.read_text(encoding="utf-8"))["activos"] if MEDIDO.exists() else {}
    clases = json.loads(TIEMPOS.read_text(encoding="utf-8"))["clases"] if TIEMPOS.exists() else {}
    reglas = lista_cripto(cli)
    uni = mk.universo(list(reglas))
    bolsa = bool(cli.get_clock().is_open)
    cuenta = cli.get_account()
    valor = float(cuenta.equity)
    # Alpaca escribe la posición de cripto sin barra (BTCUSD) y el par con barra (BTC/USD).
    con_barra = {s.replace("/", ""): s for s in uni}
    if enviar and cli.get_orders():  # las de una pasada cortada: toda orden de esta cuenta es mía
        cli.cancel_orders()
        time.sleep(3)
    posiciones = {con_barra.get(p.symbol, p.symbol): float(p.qty) for p in cli.get_all_positions()}
    propia = enviar or cuenta_es_aparte
    if not propia:
        posiciones = {}  # plan sin cuenta nueva: se cuenta como si empezara vacía
    ajenas = set(posiciones) - set(uni) - set(mk.en_libro(d["ops"]))
    if ajenas:
        raise RuntimeError(f"hay posiciones que no abrí yo ({', '.join(sorted(ajenas)[:5])}): no se opera")
    if d["inicio"] is None and posiciones:
        raise RuntimeError("la cuenta nueva ya tenía posiciones que no son mías: no se opera")
    avisos, sobra = mk.conciliar(d["ops"], posiciones)
    todos = sorted(set(uni) | set(mk.en_libro(d["ops"])))
    vs = velas([s for s in todos if mk.es_cripto(s)], ahora - timedelta(days=31), ahora) | velas(
        [s for s in todos if not mk.es_cripto(s)], ahora - timedelta(days=160), ahora - RETRASO)
    spy = float(vs["SPY"].close.iloc[-1]) if "SPY" in vs else None
    if d["inicio"] is None:
        d["inicio"] = {"fecha": ahora.isoformat(timespec="seconds"), "valor": valor, "spy": spy}
    hoy = ahora.astimezone(NY).date().isoformat()
    primero = next((v for f, v in d["valor"] if f == hoy), valor)
    frenado = valor <= primero * (1 - PERDIDA_DIA)
    cotiza, fallas = cotizar([s for s in uni if mk.es_cripto(s)]), d.setdefault("fallas", {})
    pausa = en_pausa(fallas, ahora)
    cierran, nuevas = decidir(d["ops"], uni, vs, pensar_cerebro(list(uni), ahora), medido, valor, ahora, bolsa, not frenado, cotiza, pausa,
                              clases, json.loads(OPCIONES.read_text(encoding="utf-8"))["tabla"] if OPCIONES.exists() else None,
                              vo.Regla(**json.loads(VOLVER.read_text(encoding="utf-8"))["regla"]) if VOLVER.exists() else None)
    if bolsa:
        fuera, dentro = rellenar(d["ops"], uni, vs, cierran, nuevas, valor, ahora, not frenado)
        cierran, nuevas = cierran + fuera, nuevas + dentro
    if not enviar:
        for o, m in cierran:
            print(f"cerraría {o['simbolo']} ({o['lectura']}): {m}")
        for o in nuevas:
            if not o.get("control"):
                print(f"abriría {o['simbolo']} US$ {o['usd_entrada']:,.2f} · {o['lectura']} {o.get('plazo', '')}: {o['porque']}")
        return
    if hoy not in {f for f, _ in d["valor"]}:
        d["valor"].append([hoy, valor])
    precios = {s: precio_ahora(float(v.close.iloc[-1]), cotiza.get(s))[0] for s, v in vs.items() if mk.es_cripto(s) or bolsa}
    guardar(d)
    hecho = avisos + (["perdió 2 % en el día: hoy no abre nada más"] if frenado else [])
    if pausa:
        hecho.append(f"Alpaca acepta la orden y no la llena en {', '.join(sorted(pausa))}: reintento cada {DESCANSO.seconds // 3600} horas")
    rotas = [s for s, v in vs.items() if s in cotiza and (mk.velas_rotas(v.close.to_numpy(float)) or precio_ahora(float(v.close.iloc[-1]), cotiza[s])[1])]
    if rotas:
        hecho.append(f"velas que no cuadran en {', '.join(sorted(rotas))}: ahí no leo el gráfico")
    try:
        hecho += ejecutar(cli, d["ops"], cierran, nuevas, sobra, uni | {s: "EE. UU." for s in todos if s not in uni}, reglas, medido, precios, ahora,
                          cotiza, fallas, float(cli.get_account().cash))
    finally:
        guardar(d)  # lo que sí se llenó queda anotado aunque algo falle
    texto = informe(d, uni, float(cli.get_account().equity), spy, hecho, ahora)
    try:
        duelo = comparar(d, cli, _cliente(os.getenv("ALPACA_API_KEY") or "", os.getenv("ALPACA_SECRET_KEY") or ""), uni, spy, ahora)
        texto = texto.replace("## Por mercado", "\n".join([*duelo, "## Por mercado"]), 1)
        guardar(d)
    except Exception as e:  # noqa: BLE001 — la comparación solo informa: no frena la pasada
        print(f"::warning::no pude comparar las dos cuentas: {str(e)[:200]}")
    INFORME.write_text(texto, encoding="utf-8")
    print("\n".join(hecho) or "Nada que cambiar.")


def esperar(minutos: int) -> bool:
    """Duerme hasta la próxima media hora. False si ya no cabe en el turno."""
    ahora = datetime.now(UTC)
    base = ahora.replace(second=0, microsecond=0)
    sig = min(t for t in (base.replace(minute=m) + timedelta(hours=h) for h in (0, 1) for m in MINUTOS) if t > ahora)
    if sig - ahora > timedelta(minutes=minutos):
        return False
    time.sleep((sig - ahora).total_seconds())
    return True


# ---------------- cuánto cuesta cada mercado ----------------
def sondeo() -> None:
    """Lista de cripto operable y media diferencia entre compra y venta, en puntos básicos. No guarda precios."""
    from alpaca.data.enums import DataFeed
    from alpaca.data.requests import CryptoLatestOrderbookRequest, StockQuotesRequest
    cli = _cliente(os.getenv("ALPACA_API_KEY") or "", os.getenv("ALPACA_SECRET_KEY") or "")
    reglas = lista_cripto(cli)
    uni, (acc, cri) = mk.universo(list(reglas)), _clientes_datos()
    activos = {s: {"mercado": g, **(reglas.get(s) or {})} for s, g in uni.items()}
    pares = [s for s in uni if mk.es_cripto(s)]
    tomas: dict[str, list[float]] = {s: [] for s in pares}
    for i in range(10):
        for s, b in cri.get_crypto_latest_orderbook(CryptoLatestOrderbookRequest(symbol_or_symbols=pares)).items():
            if b.asks and b.bids:
                tomas[s].append(1e4 * (b.asks[0].price - b.bids[0].price) / (b.asks[0].price + b.bids[0].price))
        if i < 9:
            time.sleep(20)
    for s, x in tomas.items():
        activos[s]["media_dif_pb"] = round(float(np.median(x)), 2) if x else None
    dia = max(pd.Timestamp(c.date) for c in _sesiones(cli))
    for s in (s for s in uni if not mk.es_cripto(s)):
        x = []
        for h in (10, 11, 12):  # tres momentos de la última sesión terminada
            t = datetime(dia.year, dia.month, dia.day, h, 45, tzinfo=NY)
            q = reintentar(lambda s=s, t=t: acc.get_stock_quotes(StockQuotesRequest(symbol_or_symbols=s, start=t, end=t + timedelta(minutes=2),
                                                                                       feed=DataFeed.SIP, limit=300))).data.get(s, [])
            x += [1e4 * (a.ask_price - a.bid_price) / (a.ask_price + a.bid_price) for a in q if a.ask_price > a.bid_price > 0]
            time.sleep(0.4)
        activos[s]["media_dif_pb"] = round(float(np.median(x)), 2) if x else None
    MEDIDO.write_text(json.dumps({"medido": datetime.now(UTC).isoformat(timespec="minutes"), "sesion": str(dia.date()),
                                  "comision_cripto_pb": mk.COMISION_CRIPTO, "activos": activos}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(MEDIDO.read_text(encoding="utf-8"))


def _sesiones(cli):
    from alpaca.trading.requests import GetCalendarRequest
    hoy = datetime.now(NY).date()
    return cli.get_calendar(GetCalendarRequest(start=hoy - timedelta(days=10), end=hoy - timedelta(days=1)))


def main(argv: list[str] | None = None) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("que", choices=["plan", "operar", "esperar", "sondeo"])
    ap.add_argument("--minutos", type=int, default=60)
    a = ap.parse_args(argv)
    if a.que == "esperar":
        sys.exit(0 if esperar(a.minutos) else 1)
    if a.que == "sondeo":
        return sondeo()
    if a.que == "operar" and (APAGAR.exists() or _apagado_en_main()):
        return print("Apagado, o sin poder comprobarlo: esta pasada no opera.")
    cli = cuenta_aparte()
    aparte = cli is not None
    if not aparte:
        if a.que == "operar":
            return print("Faltan las claves de la cuenta paper nueva: no se hace nada.")
        cli = _cliente(os.getenv("ALPACA_API_KEY") or "", os.getenv("ALPACA_SECRET_KEY") or "")  # el plan solo lee
    return pasada(cli, a.que == "operar", aparte)


def _apagado_en_main() -> bool:
    """Un turno dura horas: mira main en cada pasada para que el apagado valga enseguida. Si no puede mirar, no opera."""
    if subprocess.run(["git", "fetch", "-q", "--depth", "1", "origin", "main"], cwd=RAIZ, check=False).returncode:
        print("::warning::no pude comprobar si me apagaron: esta pasada no opera")
        return True
    r = subprocess.run(["git", "ls-tree", "--name-only", "FETCH_HEAD", "coordinacion/APAGAR_MERCADOS"], cwd=RAIZ, check=False,
                       capture_output=True, text=True)
    return bool(r.returncode or r.stdout.strip())


if __name__ == "__main__":
    main()
