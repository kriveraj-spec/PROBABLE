"""Cuenta paper de Alpaca: muchas maneras de operar a la vez, cada una con su libro virtual.

Rivera autorizó el 2026-12-10 mandar órdenes de práctica a su cuenta **paper** de Alpaca (dinero
simulado). Este módulo nunca toca una cuenta real:

- usa `TradingClient(paper=True)`, que solo habla con paper-api.alpaca.markets;
- se niega a operar si la clave no es de paper (las de paper empiezan con «PK»), sin mostrarla;
- se detiene si existe `salidas/PARAR_PAPER`;
- solo opera los símbolos de `PERMITIDOS`, con un tope por orden y un tope de exposición total.

Cada estrategia («libro») recibe el mismo capital virtual y fija pesos objetivo con datos desde el
2026-12-09 (nunca del bloque sellado). La cuenta paper lleva la suma neta de todos los libros; cada
libro lleva su propia contabilidad para compararlos contra solo mantener SPY y contra el azar. Las
órdenes se mandan después del cierre y se ejecutan a la apertura siguiente (LAB-23): la decisión se anota
al cierre y `poner_al_dia` la corrige en la corrida siguiente con la apertura a la que de verdad se compró,
y suma los dividendos y divisiones de acciones que hubo entretanto.

Uso: uv run python -m herramientas.cuenta_paper            (solo muestra el plan)
     uv run python -m herramientas.cuenta_paper --enviar   (manda las órdenes a la cuenta paper)"""

from __future__ import annotations

import argparse
import json
import os
import sys
import uuid
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ

ETF = ["SPY", "QQQ", "IWM", "DIA", "XLE", "XLF", "XLK", "XLV", "TLT", "GLD"]
PERMITIDOS = set(ETF)
CAPITAL_LIBRO = 6_000.0  # 13 libros diarios (78 %) más 6 de horas de 5.000 USD que no se superponen del todo
COSTO = 0.0002  # 2 pb por lado, para la contabilidad virtual
TOPE_ORDEN = 30_000.0  # dólares por orden
TOPE_EXPOSICION = 0.95  # fracción del patrimonio paper que puede quedar invertida (bruto)
LIBROS_JSON = RAIZ / "salidas" / "paper_libros.json"
BITACORA = RAIZ / "salidas" / "paper_ordenes.jsonl"
CORRECCION = RAIZ / "calibraciones" / "libros_correccion_2026-12.json"  # de `labaud1`: del 9 al 24-dic-2026
PARAR = RAIZ / "salidas" / "PARAR_PAPER"
RESUMEN = RAIZ / "coordinacion" / "Cuenta_paper.md"
VOL_OBJETIVO = 15.0  # % anual
TOM_ANTES, TOM_DESPUES = 4, 3


@dataclass
class Contexto:
    """Lo que se sabe al cierre de `hoy`, solo desde el inicio de la vigilancia."""
    hoy: pd.Timestamp
    cierres: pd.DataFrame  # sesiones × ETF, ajustados por dividendos y divisiones
    vix: float | None
    siguiente: pd.Timestamp | None  # próxima sesión (la de ejecución)
    sesiones: list[pd.Timestamp] = field(default_factory=list)  # calendario de la bolsa alrededor de hoy
    agente: dict[str, float] = field(default_factory=dict)  # tamaño del pronóstico diario (5 sesiones)
    reportes: dict[str, int] = field(default_factory=dict)  # señales vivas de LAB-28: +1 / −1
    aperturas: pd.DataFrame | None = None  # misma tabla que `cierres`, con la apertura


# ---------------- estrategias: cada una devuelve pesos objetivo (bruto ≤ 1) ----------------

def mantener_spy(c: Contexto) -> dict[str, float]:
    return {"SPY": 1.0}


def sesenta_cuarenta(c: Contexto) -> dict[str, float]:
    return {"SPY": 0.6, "TLT": 0.4}


def igual_peso(c: Contexto) -> dict[str, float]:
    return {a: 1 / len(ETF) for a in ETF}


def vol_objetivo(c: Contexto) -> dict[str, float]:
    """LAB-17: SPY con tamaño inverso al VIX (15 % / VIX, máximo 1)."""
    return {"SPY": float(min(1.0, VOL_OBJETIVO / c.vix))} if c.vix else {}


def cambio_de_mes(c: Contexto) -> dict[str, float]:
    """LAB-5/6: SPY solo en las 4 últimas y 3 primeras sesiones del mes."""
    return {"SPY": 1.0} if en_ventana_tom(c.siguiente, c.sesiones) else {}


def agente(c: Contexto) -> dict[str, float]:
    """El tamaño que decide el pronóstico diario (riesgo, freno y confianza) en sus activos."""
    w = {a: max(0.0, t) for a, t in c.agente.items() if a in PERMITIDOS}
    total = sum(w.values())
    return {a: v / max(total, 1.0) for a, v in w.items() if v > 0}


def reportes(c: Contexto) -> dict[str, float]:
    """LAB-28: deriva tras reportes, solo largos y solo en símbolos permitidos (hoy los reportes son de
    empresas fuera de la lista, así que este libro queda en efectivo hasta ampliarla)."""
    s = {t: v for t, v in c.reportes.items() if t in PERMITIDOS and v > 0}
    return {t: 1 / max(len(s), 5) for t in s}


def momento_vivo(c: Contexto) -> dict[str, float]:
    """Los 3 ETF que más subieron en las últimas 20 sesiones vivas (efectivo hasta tener 21)."""
    if len(c.cierres) < 21:
        return {}
    r = (c.cierres.iloc[-1] / c.cierres.iloc[-21] - 1).dropna().nlargest(3)
    return {a: 1 / 3 for a in r.index}


def tendencia_viva(c: Contexto) -> dict[str, float]:
    """Cada ETF con cierre sobre su media de 50 sesiones vivas (efectivo hasta tener 50)."""
    if len(c.cierres) < 50:
        return {}
    arriba = [a for a in ETF if a in c.cierres and c.cierres[a].iloc[-1] > c.cierres[a].iloc[-50:].mean()]
    return {a: 1 / len(ETF) for a in arriba}


def _uno_dia(c: Contexto) -> pd.Series:
    return (c.cierres.iloc[-1] / c.cierres.iloc[-2] - 1).dropna() if len(c.cierres) >= 2 else pd.Series(dtype=float)


def rebote_1d(c: Contexto) -> dict[str, float]:
    """Corto plazo (1 día): compra el ETF que más cayó hoy y lo cambia mañana."""
    r = _uno_dia(c)
    return {str(r.idxmin()): 1.0} if len(r) else {}


def impulso_1d(c: Contexto) -> dict[str, float]:
    """Corto plazo (1 día): compra el ETF que más subió hoy."""
    r = _uno_dia(c)
    return {str(r.idxmax()): 1.0} if len(r) else {}


def azar_1d(c: Contexto) -> dict[str, float]:
    """Control de suerte de 1 día: un ETF al azar cada día (semilla = la fecha)."""
    rng = np.random.default_rng(int(c.hoy.strftime("%Y%m%d")))
    return {str(rng.choice(ETF)): 1.0}


def aleatorio(c: Contexto) -> dict[str, float]:
    """Control de suerte: 3 ETF al azar cada semana (semilla = la semana). Si una estrategia no le gana
    a esta, lo que gana es suerte."""
    semana = c.hoy.isocalendar()
    rng = np.random.default_rng(semana.year * 100 + semana.week)
    return {str(a): 1 / 3 for a in rng.choice(ETF, 3, replace=False)}


ESTRATEGIAS = {f.__name__: f for f in (mantener_spy, sesenta_cuarenta, igual_peso, vol_objetivo, cambio_de_mes,
                                        agente, reportes, momento_vivo, tendencia_viva, aleatorio,
                                        rebote_1d, impulso_1d, azar_1d)}


def en_ventana_tom(dia: pd.Timestamp | None, sesiones: list[pd.Timestamp]) -> bool:
    if dia is None or dia not in sesiones:
        return False
    mes = [s for s in sesiones if s.year == dia.year and s.month == dia.month]
    i = mes.index(dia)
    return i >= len(mes) - TOM_ANTES or i < TOM_DESPUES


# ---------------- libros virtuales ----------------

def fraccion(x: float) -> float:
    """Redondea hacia cero a milésimas de acción (lo mínimo que acepta Alpaca en fracciones)."""
    return float(np.trunc(x * 1000) / 1000)


def leer_libros() -> dict:
    return json.loads(LIBROS_JSON.read_text(encoding="utf-8")) if LIBROS_JSON.exists() else {}


def valor(libro: dict, precios: pd.Series) -> float:
    return libro["efectivo"] + sum(q * float(precios[a]) for a, q in libro["acciones"].items())


def corregir_historia(libros: dict, correccion: dict) -> dict:
    """Una sola vez: rehace el marcador del 9 al 24-dic-2026, cuando se anotaba el cierre en vez de la apertura y no se
    contaban dividendos. Guarda lo que se publicó en `historia_publicada`. No toca las acciones ni manda órdenes."""
    for n, dif in correccion["libros"].items():
        lb = libros.get(n)
        if not lb or not dif or "historia_publicada" in lb or max(dif) not in dict(lb["historia"]):
            continue  # ya corregido, o un libro nuevo que no operó en esas fechas
        ultimo = dif[max(dif)]
        lb["historia_publicada"] = [list(x) for x in lb["historia"]]
        lb["historia"] = [[d, round(v + dif.get(d, ultimo if d > max(dif) else 0.0), 2)] for d, v in lb["historia"]]
        lb["efectivo"] += ultimo
    return libros


def _marca_antigua(lb: dict, cierres: pd.DataFrame) -> dict | None:
    """La última decisión de un libro guardado antes de que existiera `marca`: lo que cambió entre `previas` y ahora."""
    if not lb.get("historia") or "previas" not in lb or pd.Timestamp(lb["historia"][-1][0]) not in cierres.index:
        return None
    hoy, ahora, antes = lb["historia"][-1][0], lb["acciones"], lb["previas"]
    simbolos = set(ahora) | set(antes)
    return {"fecha": hoy, "ordenes": {a: ahora.get(a, 0.0) - antes.get(a, 0.0) for a in simbolos},
            "precios": {a: float(cierres.at[pd.Timestamp(hoy), a]) for a in simbolos}}


def poner_al_dia(libros: dict, cierres: pd.DataFrame, aperturas: pd.DataFrame) -> dict:
    """Corrige cada libro con lo que pasó después de decidir (hasta el 24-dic-2026 no se hacía):

    1. Lo comprado o vendido se anotó al cierre con el que se decidió, pero se ejecutó a la apertura siguiente. Sin esto,
       los libros que rotan a diario cobraban el salto de la noche que nadie pudo cobrar.
    2. Alpaca devuelve la historia ajustada: tras un dividendo, el cierre guardado baja. Esa diferencia es el dividendo de
       lo que ya se tenía. Un cambio de más del 20 % es una división de acciones: cambia la cantidad, no el efectivo.

    Se puede llamar varias veces: lo ya corregido no se repite."""
    for lb in libros.values():
        m = lb.get("marca") or _marca_antigua(lb, cierres)
        t = pd.Timestamp(m["fecha"]) if m and not m.get("corregida") else None
        if t is None or t not in cierres.index or cierres.index.get_loc(t) + 1 >= len(cierres):
            continue
        sig = cierres.index[cierres.index.get_loc(t) + 1]
        if any(pd.isna(aperturas.at[sig, a]) or pd.isna(cierres.at[t, a]) for a in m["precios"]):
            continue  # falta un precio: se corrige en la próxima corrida
        for a, viejo in m["precios"].items():
            f, dq = viejo / float(cierres.at[t, a]), m["ordenes"].get(a, 0.0)
            if not 0.8 < f < 1.2:  # división: el doble de acciones a mitad de precio
                viejo, dq = viejo / f, dq * f
                if a in lb["acciones"]:
                    lb["acciones"][a] = lb["acciones"][a] * f
            elif abs(f - 1) > 2e-4:  # dividendo, solo por lo que ya se tenía antes de la orden (menos: redondeo)
                lb["efectivo"] += (lb["acciones"].get(a, 0.0) - dq) * (viejo - float(cierres.at[t, a]))
            lb["efectivo"] -= dq * (float(aperturas.at[sig, a]) - viejo)
        lb["marca"] = {**m, "corregida": True}
    return libros


def rebalancear(libros: dict, objetivos: dict[str, dict[str, float]], precios: pd.Series, hoy: str) -> dict:
    """Lleva cada libro a sus pesos objetivo (fracciones de 0,001 acciones) al precio de hoy, pagando COSTO."""
    for nombre, w in objetivos.items():
        lb = libros.setdefault(nombre, {"efectivo": CAPITAL_LIBRO, "acciones": {}, "historia": []})
        v = valor(lb, precios)
        nuevo = {a: fraccion(v * p / float(precios[a]) / (1 + COSTO)) for a, p in w.items()
                 if p > 0 and a in precios and pd.notna(precios[a])}
        hechas: dict[str, float] = {}
        for a in set(lb["acciones"]) | set(nuevo):
            dq = nuevo.get(a, 0) - lb["acciones"].get(a, 0)
            lb["efectivo"] -= dq * float(precios[a]) + abs(dq) * float(precios[a]) * COSTO
            hechas[a] = dq
        if not (lb["historia"] and lb["historia"][-1][0] == hoy):  # lo que tenía antes de decidir hoy (para explicar el cambio)
            lb["previas"] = dict(lb["acciones"])
        lb["acciones"] = {a: q for a, q in nuevo.items() if q}
        lb["marca"] = {"fecha": hoy, "ordenes": {a: q for a, q in hechas.items() if q},  # para `poner_al_dia`
                       "precios": {a: float(precios[a]) for a in hechas}}
        punto = [hoy, round(valor(lb, precios), 2)]
        if lb["historia"] and lb["historia"][-1][0] == hoy:
            lb["historia"][-1] = punto
        else:
            lb["historia"].append(punto)
    return libros


def neto(libros: dict) -> dict[str, float]:
    total: dict[str, float] = {}
    for lb in libros.values():
        for a, q in lb["acciones"].items():
            total[a] = fraccion(total.get(a, 0) + q)
    return total


def ordenes(objetivo: dict[str, float], actual: dict[str, float], precios: pd.Series, patrimonio: float) -> list[dict]:
    """Diferencias entre la suma de libros y la cuenta paper, con los topes de seguridad."""
    for a in objetivo:
        if a not in PERMITIDOS:
            raise RuntimeError(f"{a} no está en la lista permitida: no se opera")
    bruto = sum(abs(q) * float(precios[a]) for a, q in objetivo.items())
    if bruto > TOPE_EXPOSICION * patrimonio:
        raise RuntimeError(f"exposición objetivo {bruto:,.0f} USD supera el {TOPE_EXPOSICION:.0%} del patrimonio paper")
    salida = []
    for a in sorted(set(objetivo) | set(actual)):
        dq = fraccion(objetivo.get(a, 0) - actual.get(a, 0))
        if abs(dq) < 0.001 or abs(dq) * float(precios[a]) < 1:  # Alpaca no acepta órdenes de menos de 1 USD
            continue
        if abs(dq) * float(precios[a]) > TOPE_ORDEN:
            raise RuntimeError(f"la orden de {a} ({abs(dq) * float(precios[a]):,.0f} USD) supera el tope por orden")
        salida.append({"simbolo": a, "lado": "buy" if dq > 0 else "sell", "cantidad": round(abs(dq), 3)})
    return salida


# ---------------- conexión (solo paper) ----------------

def nube_activa() -> bool:
    """La cuenta paper la opera la nube (GitHub Actions) desde que existe la rama `estado-paper`.
    En la laptop, si la nube ya opera, no se manda nada para no duplicar órdenes."""
    if os.getenv("GITHUB_ACTIONS") == "true":
        return False
    import subprocess
    try:
        r = subprocess.run(["git", "ls-remote", "--heads", "origin", "estado-paper"], capture_output=True, text=True, check=False,
                           timeout=30, cwd=RAIZ)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return bool(r.stdout.strip())


def cliente_paper():
    from alpaca.trading.client import TradingClient
    from dotenv import load_dotenv
    load_dotenv(RAIZ / ".env")
    clave, secreto = os.getenv("ALPACA_API_KEY") or "", os.getenv("ALPACA_SECRET_KEY") or ""
    if not clave.startswith("PK"):
        raise RuntimeError("la clave de Alpaca no es de una cuenta paper: no se opera")
    cli = TradingClient(clave, secreto, paper=True)
    url = getattr(cli, "_base_url", "")
    if "paper-api" not in str(getattr(url, "value", url)):
        raise RuntimeError("el cliente no apunta a paper-api.alpaca.markets: no se opera")
    return cli


def contexto(cli) -> Contexto:
    from alpaca.trading.requests import GetCalendarRequest

    from herramientas import pronostico_diario as pdx
    from herramientas import vigilar_reportes, vigilar_tom
    cierres = vigilar_tom.descargar(ETF)
    if cierres.empty:
        raise RuntimeError("sin cierres desde el inicio de la vigilancia")
    hoy = cierres.index[-1]
    try:
        vix = pdx.vix_vivo()
    except (OSError, ValueError):  # sin VIX el libro vol_objetivo queda en efectivo
        vix = pd.Series(dtype=float)
    cal = cli.get_calendar(GetCalendarRequest(start=(hoy - pd.Timedelta(days=45)).date(),
                                              end=(hoy + pd.Timedelta(days=45)).date()))
    sesiones = sorted(pd.Timestamp(d.date) for d in cal)
    siguiente = next((d for d in sesiones if d > hoy), None)
    ult = {p["activo"]: p for p in pdx.leer_diario() if p.get("h") == 5 and p["fecha"] <= str(hoy.date())}
    vivas = vigilar_reportes.activas(vigilar_reportes.leer())
    return Contexto(hoy=hoy, cierres=cierres, vix=float(vix.iloc[-1]) if len(vix) else None, siguiente=siguiente,
                    sesiones=sesiones, agente={a: float(p.get("tamano", 0)) for a, p in ult.items()},
                    reportes={t: int(np.sign(e["senal"])) for t, e in vivas.items()},
                    aperturas=vigilar_tom.descargar(ETF, campo="open"))


def incompletos(cierres: pd.DataFrame) -> list[str]:
    """Activos sin cierre en la última sesión ya terminada (Alpaca aún no publica su barra diaria)."""
    return [] if cierres.empty else sorted(cierres.columns[cierres.iloc[-1].isna()])


def resumen(libros: dict) -> str:
    base = libros.get("mantener_spy", {}).get("historia", [])
    v_spy = base[-1][1] if base else CAPITAL_LIBRO
    filas = [f"| {n} | {lb['historia'][-1][1]:,.2f} | {100 * (lb['historia'][-1][1] / CAPITAL_LIBRO - 1):+.2f} % | "
             f"{100 * (lb['historia'][-1][1] - v_spy) / CAPITAL_LIBRO:+.2f} pp | "
             f"{100 * (lb['historia'][-1][1] / lb['historia'][-2][1] - 1) if len(lb['historia']) > 1 else 0:+.2f} % | {len(lb['historia'])} |"
             for n, lb in sorted(libros.items(), key=lambda x: -x[1]["historia"][-1][1])]
    return "\n".join(["# Cuenta paper: muchas maneras a la vez", "",
                      ("Generado por `herramientas/cuenta_paper.py`. Dinero simulado (cuenta paper de Alpaca). "
                      f"Cada libro arrancó con {CAPITAL_LIBRO:,.0f} USD virtuales."), "",
                      ("Nada de esto está validado: se juzga en vivo contra `mantener_spy` y contra `aleatorio` "
                      "(si una estrategia no le gana al azar, lo que gana es suerte)."), "",
                      "| libro | valor USD | rendimiento | frente a SPY | último día | días |", "|---|---:|---:|---:|---:|---:|", *filas, ""])


def main(argv: list[str] | None = None) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--enviar", action="store_true", help="mandar las órdenes a la cuenta paper")
    args = ap.parse_args(argv if argv is not None else sys.argv[1:])
    if PARAR.exists():
        print(f"Detenido: existe {PARAR}")
        return
    if args.enviar and nube_activa():
        print("La cuenta paper la opera la nube (rama estado-paper): la laptop no manda órdenes.")
        return
    cli = cliente_paper()
    c = contexto(cli)
    hoy = str(c.hoy.date())
    faltan = incompletos(c.cierres)
    if faltan:
        # Alpaca publica la barra diaria SIP un rato después del cierre (el 11-dic aún no estaba a las 17:00 NY).
        # Rebalancear con el cierre anterior marcaría el día como hecho con precios viejos: se espera.
        print(f"Cierres de {hoy} aún sin publicar ({', '.join(faltan)}); no se rebalancea. Se reintenta en la próxima corrida.")
        return
    precios = c.cierres.ffill().iloc[-1]
    libros = leer_libros()
    if args.enviar and any(lb["historia"] and lb["historia"][-1][0] == hoy for lb in libros.values()):
        print(f"Los libros ya se rebalancearon con el cierre de {hoy}; no se repite.")
        return
    if CORRECCION.exists():
        libros = corregir_historia(libros, json.loads(CORRECCION.read_text(encoding="utf-8")))
    libros = poner_al_dia(libros, c.cierres, c.aperturas)
    libros = rebalancear(libros, {n: f(c) for n, f in ESTRATEGIAS.items()}, precios, hoy)
    cuenta = cli.get_account()
    # Posiciones de otros símbolos (si Rivera opera a mano en la cuenta paper) no se tocan.
    from herramientas import (
        paper_base,  # la base de PROBABLE real (SPY siempre invertido)
        paper_fomc,  # la deriva previa a la Fed tampoco (LAB-44)
        paper_intradia,  # lo intradía aún abierto no es de los libros diarios
        paper_rebalanceo,  # ni el par SPY–TLT de fin de mes (LAB-74, con signo)
        paper_subastas,  # ni el corto de TLT antes de las subastas (LAB-50, en negativo)
    )
    intradia = paper_intradia.abiertas()
    for s, q in (*paper_fomc.abiertas().items(), *paper_subastas.abiertas().items(),
                 *paper_rebalanceo.abiertas().items(), *paper_base.abiertas().items()):
        intradia[s] = intradia.get(s, 0.0) + q
    actual = {p.symbol: fraccion(float(p.qty) - intradia.get(p.symbol, 0.0))
              for p in cli.get_all_positions() if p.symbol in PERMITIDOS}
    plan = ordenes(neto(libros), actual, precios, float(cuenta.equity))
    for o in plan:
        print(f"{o['lado']:4} {o['cantidad']:>9.3f} {o['simbolo']}")
    if not args.enviar:
        print(f"Plan con el cierre de {hoy}: {len(plan)} orden(es). Sin --enviar no se manda nada.")
        return
    from alpaca.trading.enums import OrderSide, TimeInForce
    from alpaca.trading.requests import MarketOrderRequest
    for o in cli.get_orders():  # órdenes propias viejas sin ejecutar: se cancelan para no duplicar
        cid = str(o.client_order_id or "")  # las de horas («probable-h-») no son de los libros: no se tocan
        if cid.startswith("probable-") and not cid.startswith("probable-h-"):
            cli.cancel_order_by_id(o.id)
    BITACORA.parent.mkdir(exist_ok=True)
    enviadas = 0
    with BITACORA.open("a", encoding="utf-8") as f:
        for o in plan:
            try:
                r = cli.submit_order(MarketOrderRequest(
                    symbol=o["simbolo"], qty=o["cantidad"], time_in_force=TimeInForce.DAY,
                    side=OrderSide.BUY if o["lado"] == "buy" else OrderSide.SELL,
                    client_order_id=f"probable-{hoy}-{o['simbolo']}-{uuid.uuid4().hex[:8]}"))
            except Exception as e:  # noqa: BLE001
                # El 17-dic-2026 un rechazo en SPY tumbó la corrida: los 13 libros se quedaron sin ese día. Ahora se
                # anota y se sigue; la próxima corrida concilia la cuenta con los libros y manda la diferencia.
                print(f"rechazada {o['lado']} {o['simbolo']}: {str(e)[:200]}")
                f.write(json.dumps({"fecha": hoy, **o, "error": str(e)[:300]}) + "\n")
                continue
            f.write(json.dumps({"fecha": hoy, **o, "id": str(r.id), "estado": str(r.status)}) + "\n")
            enviadas += 1
    LIBROS_JSON.write_text(json.dumps(libros, indent=1), encoding="utf-8")
    RESUMEN.write_text(resumen(libros), encoding="utf-8")
    print(f"{enviadas} de {len(plan)} orden(es) enviadas a la cuenta paper para la apertura de "
          f"{c.siguiente.date() if c.siguiente is not None else '?'}.")


if __name__ == "__main__":
    main()
