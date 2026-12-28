"""Lo que la app de PROBABLE muestra en pantalla: la mente, puesta en datos simples (pedido de Rivera, 27-dic-2026).

No calcula nada nuevo ni decide: junta la decisión de `trader`, los plazos de `lectura`, el plan de `plan` y los rangos medidos.
La página (`app/`) solo dibuja esto. Todo es simulación y lectura: aquí no hay órdenes ni claves."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from functools import lru_cache

import pandas as pd

from probable import cot, lectura, mente, movimientos, mundo, trader
from probable.dibujante import CAUSAS
from probable.estrategias_diarias import ESTRATEGIAS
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
INDICADORES = {  # grupo en pantalla → indicador diario → nombre corto
    "Tendencia": {"precio_media_200": "Media de 200", "medias_50_200": "Medias 50 y 200", "medias_10_30": "Medias 10 y 30", "macd": "MACD",
                  "supertrend": "Supertrend", "adx_dmi": "ADX", "ichimoku_nube": "Nube Ichimoku", "ichimoku_tenkan_kijun": "Cruce Ichimoku",
                  "sar_parabolico": "SAR parabólico", "heikin_ashi": "Heikin-Ashi", "impulso_20": "Impulso 20 días"},
    "Fuerza y rebote": {"rsi_tendencia": "RSI tendencia", "rsi_reversion": "RSI extremos", "estocastico": "Estocástico",
                        "bollinger_ruptura": "Bollinger ruptura", "bollinger_reversion": "Bollinger rebote", "reversion_5": "Rebote 5 días"},
    "Precio y volumen": {"soporte_resistencia": "Soporte y resist.", "fibonacci": "Fibonacci", "donchian_20": "Canal 20 días", "volumen_ruptura": "Volumen",
                         "velas_envolvente": "Vela envolvente", "hueco": "Hueco", "gann_cuadrado9": "Gann"},
}
TRADINGVIEW = {"supertrend": "Supertrend", "ut_bot": "UT Bot", "chandelier": "Chandelier", "squeeze": "Squeeze", "wavetrend": "WaveTrend", "hull": "Hull"}
MARCOS = {"15m": 15, "1H": 60, "4H": 240}  # minutos por vela
PLAN = ("fecha", "cierre", "lado", "figura", "soportes", "resistencias", "maximo", "minimo", "linea_soporte", "linea_resistencia", "entrada", "stop",
        "objetivos", "riesgo_pct", "beneficio_riesgo", "sesiones", "chances", "base", "sin_plan")


def _grupo(a: str) -> str:
    return next((g for g, xs in GRUPOS.items() if a in xs), "otros")


def indicadores(s: mente.Saber, a: str) -> list[dict]:
    """Lo que dice cada indicador en su último cierre, por grupo. `que` explica su regla. El que no se midió no aparece."""
    x = (s.graficos.get(a) or {}).get("senales") or {}
    out = [{"grupo": g, "fecha": s.graficos[a]["fecha"], "lista": [{"id": k, "n": n, "lado": x[k], "que": ESTRATEGIAS[k]} for k, n in ns.items() if k in x]}
           for g, ns in INDICADORES.items() if any(k in x for k in ns)]
    tv = (s.indicadores.get("lectura") or {}).get(a) or {}
    que = s.indicadores.get("que_hace") or {}
    if tv:
        out.append({"grupo": "TradingView", "fecha": s.indicadores.get("cierre", ""),
                    "lista": [{"id": "tv_" + k, "n": n, "lado": tv[k].get("lado") or 0, "que": que.get(k, "")} for k, n in TRADINGVIEW.items() if k in tv]})
    return out


def noticias(s: mente.Saber, a: str, ahora: datetime, dias: int = 7) -> list[dict]:
    """Lo publicado la última semana sobre el activo (titulares y lector de novedades, sin trámites), del más nuevo al más viejo.
    Es contexto: no vota."""
    desde_ = (ahora.astimezone(UTC) - timedelta(days=dias)).isoformat()
    xs = {t["titular"]: t["publicado"] for t in s.titulares if a in (t.get("simbolos") or []) and (t.get("publicado") or "") >= desde_}
    xs |= {n["titulo"]: datetime.fromisoformat(n["publicado"]).astimezone(UTC).isoformat() for n in s.mundo.get("novedades", [])
           if a in n["activos"] and n["titulo"] and (n["fuente"] == "Noticias" or set(n["clases"]) - mundo.TRAMITE)
           and datetime.fromisoformat(n["publicado"]) >= ahora - timedelta(days=dias)}
    return [{"titulo": t, "cuando": c} for t, c in sorted(xs.items(), key=lambda x: x[1], reverse=True)[:4]]


def grandes(s: mente.Saber, a: str) -> list[str]:
    """Lo último que fondos, activistas, directivos y congresistas hicieron público sobre el activo. Contexto: copiarlos no pasó las pruebas."""
    xs = [x for x in s.movimientos.get("recientes") or [] if x.get("activo") == a]
    return [movimientos.frase(x) for x in sorted(xs, key=lambda x: x["publicado"], reverse=True)[:4]]


def futuro(s: mente.Saber, a: str) -> dict | None:
    """Cómo cree que seguirá el gráfico, por plazo, y sus últimos dibujos junto a lo que pasó."""
    xs = {x["plazo"]: {k: x[k] for k in ("sesion", "desde", "vence", "sube", "normal_pct", "porque", "dibujos")} for x in s.dibujos.get("previsiones") or [] if x["activo"] == a}
    notas = [{k: n[k] for k in ("plazo", "sesion", "k", "parecido", "quieto", "acerto", "dijo", "salio", "causa", "dijo_pct", "real_pct")}
             | {"causa": CAUSAS.get(n["causa"], "")} for n in s.dibujos.get("ultimas_notas") or [] if n["activo"] == a]
    return {"plazos": xs, "notas": notas[-3:][::-1]} if xs or notas else None


def analisis(s: mente.Saber, a: str) -> dict | None:
    """Su lectura del gráfico, de lo grande a lo chico: tendencia, tramo parecido, objetivo, 15 minutos y conclusión; y qué
    paso acertó o falló en las anteriores."""
    x = (s.analisis.get("activos") or {}).get(a)
    notas = [n for n in s.analisis.get("notas") or [] if n["activo"] == a]
    return {**(x or {}), "notas": notas[-3:][::-1]} if x or notas else None


def fechas(s: mente.Saber, ahora: datetime, dias: int = 35) -> list[dict]:
    """Lo que viene en el calendario y PROBABLE vigila: sus señales con evidencia y los anuncios de la Fed."""
    hoy = ahora.astimezone(mente.NY).date()
    xs = {(v["entrada"], v["nombre"]) for v in trader._votos(s, ahora)} | {(d.isoformat(), n) for d, n, _ in mente.proximos_eventos(s, hoy, dias)}
    xs |= {(d.isoformat(), "anuncio de la Fed") for d in s.fomc if hoy <= d <= hoy + timedelta(days=dias)}
    return [{"fecha": f, "nombre": n} for f, n in sorted(xs)]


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
        "extremo": d.al_extremo, "noticias": noticias(s, a, ahora), "futuro": futuro(s, a), "analisis": analisis(s, a),
        "espera": mundo.frase_esperado(e) if (e := mundo.esperado(s, a, ahora)) else "",
        "cot": cot.contar(s.cot, a, ahora.astimezone(mente.NY).date()) or "", "grandes": grandes(s, a),
        "voces": [{"familia": v.familia, "lado": v.lado, "texto": v.texto, "vieja": v.vieja, "fecha": v.fecha} for v in d.voces],
        "indicadores": indicadores(s, a),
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
        "fechas": fechas(s, ahora),
        "marcador": {"inclina": trader.marcador(s.trader), "planes": trader.marcador_planes(s.planes)},
        "dibujante": s.dibujos.get("marcador") or None, "lectura": s.analisis.get("marcador") or None,
        "cuentas": _cuentas(s), "activos": [activo(s, d, ahora) for d in ds],
    }


@lru_cache(maxsize=64)
def _minutos(desde_: date, hasta: date) -> dict[date, int]:
    """Minutos de cada sesión del NYSE: 390, o 210 en los días que cierran a las 13:00."""
    import pandas_market_calendars as mcal
    h = mcal.get_calendar("XNYS").schedule(desde_.isoformat(), hasta.isoformat())
    return {f.date(): int(m) for f, m in ((h.market_close - h.market_open).dt.total_seconds() // 60).items()}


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
    dia = t.dt.date
    abierto = dia.map(_minutos(dia.min(), dia.max())).fillna(0)
    x = d.assign(t=t, dia=dia, k=m // minutos).loc[(m >= 0) & (m < abierto)].sort_values("t")
    g = x.groupby(["dia", "k"]).agg(t=("t", "first"), o=("open", "first"), h=("high", "max"), lo=("low", "min"), c=("close", "last"), v=("volume", "sum"))
    return [[int(r.t.timestamp()), *(round(float(z), 4) for z in (r.o, r.h, r.lo, r.c)), int(r.v)] for r in g.itertuples()]


def desde(plazo: str, ahora: datetime) -> datetime:
    """Desde cuándo pedir velas para que cada plazo llene el gráfico."""
    return ahora - timedelta(days={"15m": 15, "1H": 60, "4H": 200}.get(plazo, 1500))
