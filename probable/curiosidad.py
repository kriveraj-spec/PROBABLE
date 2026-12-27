"""PROBABLE se hace preguntas, busca la respuesta y recuerda lo que averiguó, con su fuente.

Pedido de Rivera (27-dic-2026): «seguir averiguando y informándose como una persona … que no pare». Funciones puras: quien sale
a internet es `herramientas/curiosidad.py`, dentro de cada lectura de novedades.

- ¿Por qué se movió fuerte un activo? Separa mercado, grupo y lo propio, y busca qué se publicó. Dice «coincide con», no «porque».
  Si no encuentra nada, la pregunta queda abierta y vuelve a mirar durante 5 sesiones.
- ¿Qué es esto que no entiendo? Lo que Rivera le pregunta y no sabe, y conceptos de los titulares oficiales.
- ¿Cómo le fue? Ganancia por acción de cada informe trimestral contra un año antes, del dato oficial de la SEC.

Averiguar no da votos ni abre operaciones. Lo que trae de afuera es texto ajeno: se cita, no se obedece."""

from __future__ import annotations

import hashlib
import re
from datetime import date, datetime

import numpy as np
import pandas as pd

from probable import novedades as nv

SERIAS = {"resultados", "anuncio", "acuerdo", "directivos", "recorte", "grave", "deuda", "informe", "otro 8-K"}
RARO, MITAD, INSISTE, POR_DIA = 2.0, 0.5, 5, 6
GRUPOS = {"chips": ("SMH", "NVDA", "AMD", "INTC"), "tecnología": ("XLK", "QQQ", "AAPL", "MSFT", "GOOGL", "ORCL", "IBM", "CSCO"), "bancos": ("KRE", "XLF", "JPM", "BAC", "WFC", "C", "GS", "MS"),
          "pagos": ("V", "MA"), "energía": ("XLE", "USO", "XOM", "CVX"), "salud": ("XLV", "XBI", "JNJ", "PFE", "UNH", "MRK"),
          "consumo básico": ("XLP", "PG", "KO", "PEP", "WMT", "COST"), "consumo": ("XLY", "HD", "MCD", "NKE", "SBUX", "AMZN", "DIS", "NFLX"), "telefonía": ("T", "VZ"),
          "industria": ("XLI", "CAT", "DE", "BA", "GE", "MMM"), "autos": ("F", "GM", "TSLA"), "cobre": ("CPER", "FCX", "SCCO"),
          "oro y plata": ("GLD", "SLV", "GDX", "NEM"), "bonos": ("TLT", "IEF", "LQD", "HYG"), "países": ("EEM", "EFA", "FXI", "EWZ")}


def grupo(a: str) -> tuple[str, list[str]]:
    return next(((g, [x for x in xs if x != a]) for g, xs in GRUPOS.items() if a in xs), ("", []))


def descomponer(c: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """(lo propio de cada día, cuántas volatilidades fue, beta con SPY). Beta y volatilidad se conocían el día anterior."""
    r = c.pct_change(fill_method=None)
    m = r["SPY"]
    beta = r.rolling(120, min_periods=60).cov(m).div(m.rolling(120, min_periods=60).var(), axis=0).shift(1)
    propio = r - beta.mul(m, axis=0)
    vol = np.sqrt((propio**2).ewm(halflife=nv.VIDA, min_periods=60).mean()).shift(1)
    return propio, propio / vol.replace(0, np.nan), beta


def _id(*x: str) -> str:
    return "Q-" + hashlib.sha256("|".join(x).encode()).hexdigest()[:8]


# ---------------------------------------------------------------- ¿por qué se movió?
def raros(c: pd.DataFrame) -> list[dict]:
    """Los movimientos que más llaman la atención en la última sesión, como preguntas abiertas."""
    if len(c) < 130 or "SPY" not in c:
        return []
    r = c.pct_change(fill_method=None)
    vol = np.sqrt((r**2).ewm(halflife=nv.VIDA, min_periods=60).mean()).shift(1)
    z = (r / vol).iloc[-1].dropna()
    d = str(c.index[-1])
    z = z.loc[z.abs() >= RARO]
    orden = z.abs().sort_values(ascending=False).index[:POR_DIA]
    return [{"id": _id("por que", a, d), "tipo": "por_que", "activo": a, "sesion": d, "movio": round(float(r[a].iloc[-1]), 5), "veces": round(float(abs(z[a])), 1),
             "pregunta": f"¿Por qué {a} {'subió' if r[a].iloc[-1] > 0 else 'bajó'} {abs(r[a].iloc[-1]):.1%} el {date.fromisoformat(d):%d/%m}?", "estado": "abierta"} for a in orden]


def publicado_ese_dia(novedades: list[dict], a: str, sesion: date, anterior: date) -> list[dict]:
    """Lo publicado sobre el activo entre el cierre anterior y el cierre de esa sesión."""
    from probable import mente
    lo, hi = (datetime(d.year, d.month, d.day, 16, tzinfo=mente.NY) for d in (anterior, sesion))
    return [n for n in novedades if a in n["activos"] and lo <= datetime.fromisoformat(n["publicado"]) < hi]


def responder_por_que(q: dict, c: pd.DataFrame, novedades: list[dict], ahora: datetime) -> dict:
    """La pregunta con lo que se encontró. Queda abierta si nada lo explica y todavía vale la pena volver a mirar."""
    ses, d, a = list(c.index), date.fromisoformat(q["sesion"]), q["activo"]
    if d not in ses or a not in c or ses.index(d) == 0:
        return q
    i = ses.index(d)
    propio, _, beta = descomponer(c)
    r = c.pct_change(fill_method=None).loc[d]
    causas, prueba = [], []
    del_mercado = float(beta.at[d, a] * r["SPY"]) if a != "SPY" else 0.0
    if np.isfinite(del_mercado) and del_mercado * q["movio"] > 0 and abs(del_mercado) >= MITAD * abs(q["movio"]):
        causas.append("mercado")
        prueba.append(f"la bolsa entera se movió {r['SPY']:+.1%} y eso explica {min(del_mercado / q['movio'], 1):.0%} de su movimiento")
    nombre, vecinos = grupo(a)
    suyos = propio.loc[d, [x for x in vecinos if x in c]].dropna()
    if len(suyos) and (med := float(suyos.median())) * q["movio"] > 0 and abs(med) >= MITAD * abs(q["movio"] - (del_mercado if np.isfinite(del_mercado) else 0)):
        causas.append("grupo")
        prueba.append(f"se movió con su grupo ({nombre}: {', '.join(f'{x} {r[x]:+.1%}' for x in suyos.index[:3])})")
    pub = publicado_ese_dia(novedades, a, d, ses[i - 1])
    serias = [n for n in pub if set(n["clases"]) & (SERIAS | {"oficial"})]
    if serias:
        causas.append("publicación")
        prueba.append("coincide con " + "; ".join(n["titulo"] for n in serias[:2]))
    if macro := nv.agenda(d):
        causas.append("dato oficial")
        prueba.append("ese día hubo " + " y ".join(nv.NOMBRES[k] for k in macro))
    prensa = sum("prensa" in n["clases"] for n in pub)
    pasaron = len(ses) - 1 - i
    out = {**q, "causas": causas, "prueba": prueba, "prensa": prensa, "miradas": q.get("miradas", 0) + 1, "revisada": ahora.isoformat(timespec="seconds"),
           "fuentes": [n["url"] for n in serias[:2]] + [n["url"] for n in pub if "prensa" in n["clases"] and n["url"]][:2 if not causas else 0]}
    out["estado"] = "respondida" if causas else "sin respuesta" if pasaron >= INSISTE else "abierta"
    return out


def en_palabras(q: dict) -> str:
    if q["tipo"] != "por_que":
        return f"{q['pregunta']} {q.get('respuesta') or 'Todavía no lo encuentro.'}"
    if q.get("prueba"):
        return f"{q['pregunta']} " + ". Además, ".join(q["prueba"]) + ". Que coincidan no prueba que sea la causa."
    nota = f" Hay {q['prensa']} notas de prensa ese día que no puedo leer enteras." if q.get("prensa") else ""
    cierre = "No lo encontré y dejé de buscar" if q["estado"] == "sin respuesta" else "Todavía no sé, sigo buscando"
    return f"{q['pregunta']} {cierre}: no fue la bolsa ni su grupo, y no vi nada publicado que lo explique.{nota}"


# ---------------------------------------------------------------- ¿qué es esto?
_QUE_ES = re.compile(r"\bque (?:es|son|significa)(?: (?:el|la|los|las|un|una|lo de))? ([a-z0-9&\- ]{3,40}?)(?: en (?:la bolsa|trading|finanzas))?\W*$")
_COMUNES = {"the", "and", "for", "its", "with", "from", "new", "of", "in", "to", "on", "a", "an", "by", "at", "as", "will", "until", "through", "president"}


def termino(pregunta: str) -> str | None:
    """«¿Qué es el gamma squeeze?» → «gamma squeeze». Solo un término corto: nunca se manda afuera la frase entera."""
    from probable import mente
    m = _QUE_ES.search(mente._norm(pregunta).strip())
    t = m[1].strip() if m else ""
    return t if t and len(t.split()) <= 4 and not re.search(r"\d{4,}|\b(mi|tu|su|esto|eso|yo)\b", t) else None


def frases_de(titulo: str) -> list[str]:
    """Grupos de 2 y 3 palabras de un titular oficial en inglés que podrían ser un concepto."""
    w = re.findall(r"[A-Za-z][A-Za-z\-]+", titulo)
    out = []
    for n in (3, 2):
        for i in range(len(w) - n + 1):
            g = w[i:i + n]
            if g[0].lower() not in _COMUNES and g[-1].lower() not in _COMUNES:
                out.append(" ".join(g).capitalize())
    return list(dict.fromkeys(out))


DE_ECONOMIA = re.compile(r"econom|financ|bank|monetary|tax|trade|inflation|price|market|labor|labour|employment|invest|econ[oó]m|banc|monetari|impuest|comerci|inflaci|precio|mercado|empleo|inversi|bolsa|acci[oó]n|bono|interes|interés", re.IGNORECASE)


def nota(tema: str, resumen: str, enlace: str, por: str, ahora: datetime) -> dict:
    """Una entrada de su cuaderno: dos frases y la fuente."""
    frases = re.split(r"(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÑ¿])", re.sub(r"\s+", " ", re.sub(r"\[\w+\]", "", resumen)).strip())
    corto = " ".join(frases[:2])
    return {"tema": tema, "dice": corto if len(corto) <= 420 else corto[:417].rsplit(" ", 1)[0] + "…", "enlace": enlace, "por": por, "cuando": ahora.isoformat(timespec="seconds")}


def en_cuaderno(cuaderno: list[dict], t: str) -> dict | None:
    from probable import mente
    q = mente._norm(t).strip()
    return next((n for n in reversed(cuaderno) if q in (mente._norm(n["tema"]), mente._norm(n["por"]))), None)


# ---------------------------------------------------------------- ¿cómo le fue?
def ganancia(datos: dict, acc: str) -> dict | None:
    """Ganancia por acción del documento `acc` contra el mismo periodo un año antes (EarningsPerShareDiluted de la SEC)."""
    filas = [x for v in (datos.get("units") or {}).values() for x in v if x.get("start") and x.get("end")]
    largo = lambda x: (date.fromisoformat(x["end"]) - date.fromisoformat(x["start"])).days
    mias = [x for x in filas if x["accn"] == acc]
    if not mias:
        return None
    fin = max(x["end"] for x in mias)
    hoy = min((x for x in mias if x["end"] == fin), key=largo)  # el trimestre antes que el acumulado
    antes = [x for x in filas if abs((date.fromisoformat(fin) - date.fromisoformat(x["end"])).days - 365) <= 15 and abs(largo(x) - largo(hoy)) <= 15]
    if not antes:
        return None
    a = max(antes, key=lambda x: x.get("filed", ""))  # la última versión, por si hubo división de acciones
    return {"fin": fin, "dias": largo(hoy), "ahora": float(hoy["val"]), "antes": float(a["val"])}


def frase_ganancia(a: str, g: dict) -> str:
    dif = g["ahora"] - g["antes"]
    como = "igual que" if abs(dif) < 0.005 else "más que" if dif > 0 else "menos que"
    plazo = "el trimestre" if g["dias"] < 120 else "el año" if g["dias"] > 300 else f"los {round(g['dias'] / 30)} meses"
    verbo = "ganó" if g["ahora"] >= 0 else "perdió"
    return f"En {plazo} que terminó el {date.fromisoformat(g['fin']):%d/%m/%Y}, {a} {verbo} US${abs(g['ahora']):.2f} por acción, {como} un año antes (US${g['antes']:.2f})."
