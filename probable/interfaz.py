"""Lo que la app de PROBABLE muestra en pantalla: la mente, puesta en datos simples (pedido de Rivera, 27-dic-2026).

No calcula nada nuevo ni decide: junta la decisión de `trader`, los plazos de `lectura`, el plan de `plan` y los rangos medidos.
La página (`app/`) solo dibuja esto. Todo es simulación y lectura: aquí no hay órdenes ni claves."""

from __future__ import annotations

from datetime import datetime, timedelta

import pandas as pd

from probable import lectura, mente, trader
from probable.observador import GRUPOS

NOMBRES = {
    "SPY": "S&P 500 (fondo)", "QQQ": "Nasdaq 100 (fondo)", "IWM": "Empresas pequeñas de EE. UU.", "DIA": "Dow Jones (fondo)", "XLE": "Sector energía",
    "XLF": "Sector financiero", "XLK": "Sector tecnología", "XLV": "Sector salud", "XLI": "Sector industria", "XLY": "Consumo no básico",
    "XLP": "Consumo básico", "XLU": "Servicios públicos", "XLB": "Materiales", "TLT": "Bonos largos de EE. UU.", "IEF": "Bonos a 7-10 años",
    "HYG": "Bonos de alto riesgo", "LQD": "Bonos de empresas sólidas", "GLD": "Oro", "SLV": "Plata", "USO": "Petróleo", "UNG": "Gas natural",
    "CPER": "Cobre", "GDX": "Mineras de oro", "SMH": "Semiconductores", "KRE": "Bancos regionales", "XBI": "Biotecnología", "VNQ": "Inmobiliarias",
    "EEM": "Países emergentes", "EFA": "Europa, Japón y Australia", "FXI": "China", "EWZ": "Brasil", "AAPL": "Apple", "MSFT": "Microsoft", "NVDA": "NVIDIA",
    "AMZN": "Amazon", "GOOGL": "Alphabet (Google)", "TSLA": "Tesla", "NFLX": "Netflix", "INTC": "Intel", "AMD": "AMD", "CSCO": "Cisco", "ORCL": "Oracle",
    "IBM": "IBM", "JPM": "JPMorgan", "BAC": "Bank of America", "WFC": "Wells Fargo", "GS": "Goldman Sachs", "MS": "Morgan Stanley", "C": "Citigroup",
    "V": "Visa", "MA": "Mastercard", "XOM": "ExxonMobil", "CVX": "Chevron", "JNJ": "Johnson & Johnson", "PFE": "Pfizer", "UNH": "UnitedHealth",
    "MRK": "Merck", "PG": "Procter & Gamble", "KO": "Coca-Cola", "PEP": "PepsiCo", "WMT": "Walmart", "HD": "Home Depot", "COST": "Costco",
    "MCD": "McDonald's", "NKE": "Nike", "SBUX": "Starbucks", "DIS": "Disney", "T": "AT&T", "VZ": "Verizon", "CAT": "Caterpillar", "DE": "John Deere",
    "BA": "Boeing", "GE": "GE Aerospace", "MMM": "3M", "F": "Ford", "GM": "General Motors", "FCX": "Freeport-McMoRan", "SCCO": "Southern Copper",
    "NEM": "Newmont",
}
MARCOS = {"15m": 15, "1H": 60, "4H": 240}  # minutos por vela
PLAN = ("fecha", "cierre", "lado", "figura", "soportes", "resistencias", "maximo", "minimo", "linea_soporte", "linea_resistencia", "entrada", "stop",
        "objetivos", "riesgo_pct", "beneficio_riesgo", "sesiones", "chances", "base", "sin_plan")


def _grupo(a: str) -> str:
    return next((g for g, xs in GRUPOS.items() if a in xs), "otros")


def activo(s: mente.Saber, d: trader.Decision, ahora: datetime) -> dict:
    """La ficha de un activo. Lo que falta va en None o vacío, nunca inventado."""
    a = d.activo
    m = (s.ojos.get("miradas") or {}).get(a) or {}
    lec = s.lectura.get(a) or {}
    al_dia = lec.get("fecha", "") >= trader._ultimo_cierre(ahora).isoformat()
    p = lec.get("plan") or {}
    ch = p.get("chances") or {}
    de_los_que_tocan = ch["objetivo"] / max(ch["objetivo"] + ch["stop"], 1e-9) if ch else None
    return {
        "a": a, "nombre": NOMBRES.get(a, a), "grupo": _grupo(a), "precio": d.precio, "dia": m.get("dia"), "accion": d.accion, "porque": d.porque,
        "inclina": d.inclina, "a_favor": d.a_favor, "opinan": d.opinan, "lado": d.lado, "salida": d.salida, "proxima": d.proxima,
        "extremo": d.al_extremo, "titulares": d.titulares,
        "voces": [{"familia": v.familia, "lado": v.lado, "texto": v.texto, "vieja": v.vieja, "fecha": v.fecha} for v in d.voces],
        "rangos": [{"h": h, "de": x["cierre"], "lo": x["cierre"] * (1 + x["p05"]), "hi": x["cierre"] * (1 + x["p95"]), "fecha": x["fecha"]}
                   for h, x in sorted((s.rangos.get(a) or {}).items())],
        "plazos": {n: {"lado": x["tendencia"], "media20": x["media20"], "macd": x["macd"]} for n, x in (lec.get("plazos") or {}).items()},
        "frases": lectura.frases(lec) if lec.get("plazos") else [],
        "plan": {k: p[k] for k in PLAN if k in p} | {"al_dia": al_dia, "gana": de_los_que_tocan} if p else None,
    }


def _cuentas(s: mente.Saber) -> dict | None:
    c = s.cuentas
    if not c:
        return None
    vivas = [x for x in c.get("cuentas") or [] if x.get("usd") is not None]
    vivas.sort(key=lambda x: -x["usd"])
    return {"cuando": c.get("cuando"), "sesiones": c.get("sesiones"), "n": len(vivas), "azar": c.get("azar_usd"),
            "lista": [{"cuenta": x["cuenta"], "usd": x["usd"], "spy": x.get("spy_usd"), "operaciones": x.get("operaciones"), "acierto": x.get("acierto")}
                      for x in vivas]}


def estado(s: mente.Saber, ahora: datetime) -> dict:
    """Todo lo que la página necesita, menos las velas."""
    ds = trader.todas(s, ahora)
    prox = next(iter(trader._votos(s, ahora)), None)
    return {
        "cuando": ahora.isoformat(timespec="seconds"), "cierre": max((x.get("fecha", "") for x in s.lectura.values()), default=""),
        "ojos": s.ojos.get("cierre_vela"), "resumen": trader.oportunidades(s, ahora),
        "abiertas": [{"nombre": z["nombre"], "entrada": z["entrada"], "salida": z["salida"], "lados": [[a, n] for a, n in dict(lados).items()]}
                     for z, lados in trader.abiertas(s, ahora)],
        "proxima": {"fecha": prox["entrada"], "nombre": prox["nombre"]} if prox else None,
        "marcador": {"inclina": trader.marcador(s.trader), "planes": trader.marcador_planes(s.planes)},
        "cuentas": _cuentas(s), "activos": [activo(s, d, ahora) for d in ds],
    }


def velas(d: pd.DataFrame, minutos: int | None = None) -> list[list]:
    """[tiempo, apertura, máximo, mínimo, cierre, volumen] por vela. Las diarias van con su fecha; las cortas (columna
    `timestamp`) se agrupan desde la apertura de Nueva York y llevan segundos UTC. Fuera del horario normal no cuenta."""
    if d.empty:
        return []
    if minutos is None:
        return [[str(f)[:10], *(round(float(x), 4) for x in (o, h, lo, c)), int(v)]
                for f, o, h, lo, c, v in d[["fecha", "open", "high", "low", "close", "volume"]].itertuples(index=False)]
    t = pd.to_datetime(d.timestamp, utc=True).dt.tz_convert(mente.NY)
    m = t.dt.hour * 60 + t.dt.minute - 570
    x = d.assign(t=t, dia=t.dt.date, k=m // minutos).loc[(m >= 0) & (m < 390)].sort_values("t")
    g = x.groupby(["dia", "k"]).agg(t=("t", "first"), o=("open", "first"), h=("high", "max"), lo=("low", "min"), c=("close", "last"), v=("volume", "sum"))
    return [[int(r.t.timestamp()), *(round(float(z), 4) for z in (r.o, r.h, r.lo, r.c)), int(r.v)] for r in g.itertuples()]


def desde(plazo: str, ahora: datetime) -> datetime:
    """Desde cuándo pedir velas para que cada plazo llene el gráfico."""
    return ahora - timedelta(days={"15m": 15, "1H": 60, "4H": 200}.get(plazo, 1500))
