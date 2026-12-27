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
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from probable import novedades as nv

NY = ZoneInfo("America/New_York")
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
    lo, hi = (datetime(d.year, d.month, d.day, 16, tzinfo=NY) for d in (anterior, sesion))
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
    mio = q["movio"] - (del_mercado if np.isfinite(del_mercado) else 0)
    juntos = suyos.loc[suyos * mio >= MITAD * mio**2]  # se movieron hacia el mismo lado al menos la mitad que él
    pista = ""
    if len(suyos) >= 2 and len(juntos) >= 0.6 * len(suyos):
        causas.append("grupo")
        prueba.append(f"se movió con su grupo ({nombre}: {', '.join(f'{x} {r[x]:+.1%}' for x in juntos.index[:3])})")
    elif len(juntos):
        pista = f"{juntos.abs().idxmax()} hizo algo parecido ({r[juntos.abs().idxmax()]:+.1%}), pero no todo su grupo"
    pub = publicado_ese_dia(novedades, a, d, ses[i - 1])
    serias = [n for n in pub if set(n["clases"]) & (SERIAS | {"oficial"})]
    if serias:
        causas.append("publicación")
        prueba.append("coincide con " + "; ".join(n["titulo"] for n in serias[:2]))
    elif not causas:  # la empresa tiene hasta cuatro días hábiles para contar algunos hechos
        fin = datetime(*ses[min(i + INSISTE, len(ses) - 1)].timetuple()[:3], 16, tzinfo=NY)
        serias = [n for n in novedades if a in n["activos"] and set(n["clases"]) & (SERIAS - {"resultados", "informe"})
                  and datetime(d.year, d.month, d.day, 16, tzinfo=NY) <= datetime.fromisoformat(n["publicado"]) <= fin]
        if serias:
            causas.append("publicación posterior")
            prueba.append(f"días después la empresa publicó {'; '.join(n['titulo'] for n in serias[:2])}, y podría tratarse de lo mismo")
    if macro := nv.agenda(d):
        causas.append("dato oficial")
        prueba.append("ese día hubo " + " y ".join(nv.NOMBRES[k] for k in macro))
    prensa = sum("prensa" in n["clases"] for n in pub)
    pasaron = len(ses) - 1 - i
    out = {**q, "causas": causas, "prueba": prueba, "pista": pista, "prensa": prensa, "miradas": q.get("miradas", 0) + 1, "revisada": ahora.isoformat(timespec="seconds"),
           "fuentes": [n["url"] for n in serias[:2]] + [n["url"] for n in pub if "prensa" in n["clases"] and n["url"]][:2 if not causas else 0]}
    out["estado"] = "respondida" if causas else "sin respuesta" if pasaron >= INSISTE else "abierta"
    return out


def en_palabras(q: dict) -> str:
    if q["tipo"] != "por_que":
        return f"{q['pregunta']} {q.get('respuesta') or 'Todavía no lo encuentro.'}"
    if q.get("prueba"):
        return f"{q['pregunta']} " + ". Además, ".join(q["prueba"]) + ". Que coincidan no prueba que sea la causa."
    nota = f" Hay {q['prensa']} notas de prensa de ese día, pero de ellas solo guardo el enlace." if q.get("prensa") else ""
    cierre = "No lo encontré y dejé de buscar" if q["estado"] == "sin respuesta" else "Todavía no sé, sigo buscando"
    if q.get("pista"):
        nota = f" Una pista: {q['pista']}.{nota}"
    return f"{q['pregunta']} {cierre}: {'no fue la bolsa ni su grupo' if grupo(q['activo'])[0] else 'no fue la bolsa'}, y no vi nada publicado que lo explique.{nota}"


# ---------------------------------------------------------------- ¿qué es esto?
_QUE_ES = re.compile(r"\bque (?:es|son|significa)(?: (?:el|la|los|las|un|una|lo de))? ([a-z0-9&\- ]{3,40}?)(?: en (?:la bolsa|trading|finanzas))?\W*$")
_COMUNES = {"the", "and", "for", "its", "with", "from", "new", "of", "in", "to", "on", "a", "an", "by", "at", "as", "will", "until", "through", "president"}


def termino(pregunta: str) -> str | None:
    """«¿Qué es el gamma squeeze?» → «gamma squeeze». Solo un término corto: nunca se manda afuera la frase entera."""
    from probable import mente
    m = _QUE_ES.search(mente._norm(pregunta).strip())
    t = m[1].strip() if m else ""
    return t if t and len(t.split()) <= 4 and not re.search(r"\d{4,}|\b(mi|tu|su|esto|eso|yo|me|te|lo|que|mejor|peor|hacer|hoy|nuevo|probable)\b", t) else None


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
    frases = re.split(r"(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÑ¿])", re.sub(r"\s+", " ", re.sub(r"\[\w+\]|[\u200b\u200e\ufeff]", "", resumen)).strip())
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
    # El año anterior sale del mismo documento: así las dos cifras cuentan las mismas acciones aunque después haya una división.
    antes = [x for x in mias if abs((date.fromisoformat(fin) - date.fromisoformat(x["end"])).days - 365) <= 15 and abs(largo(x) - largo(hoy)) <= 15]
    if not antes:
        return None
    return {"fin": fin, "dias": largo(hoy), "ahora": float(hoy["val"]), "antes": float(antes[0]["val"])}


def frase_ganancia(a: str, g: dict) -> str:
    y, x = g["ahora"], g["antes"]
    if y * x < 0:
        como = f"cuando un año antes había {'perdido' if x < 0 else 'ganado'} US${abs(x):.2f}"
    else:
        como = f"{'igual que' if abs(y - x) < 0.005 else 'más que' if abs(y) > abs(x) else 'menos que'} un año antes (US${abs(x):.2f})"
    plazo = "el trimestre" if g["dias"] < 120 else "el año" if g["dias"] > 300 else f"los {round(g['dias'] / 30)} meses"
    verbo = "ganó" if g["ahora"] >= 0 else "perdió"
    return f"En {plazo} que terminó el {date.fromisoformat(g['fin']):%d/%m/%Y}, {a} {verbo} US${abs(g['ahora']):.2f} por acción, {como}."


# ---------------------------------------------------------------- lo que cuenta
PREGUNTAN = re.compile(r"que te (preguntas|intriga|da curiosidad|llama la atencion)|que (estas )?(averiguando|investigando|averiguaste|buscando)|tu(s)? (dudas?|preguntas|curiosidad|cuaderno)\b|"
                       r"que (aprendiste|has aprendido) (hoy|ayer|esta semana|de internet|afuera|leyendo)|que no entiendes|tienes (dudas|preguntas)|que leiste")
POR_QUE = re.compile(r"por ?que .*\b(movio|mueve|subio|sube|subiendo|bajo|baja|bajando|cayo|cae|cayendo|salto|desplomo|disparo|exploto)\b|que (le )?paso (a|con) ")


def _recientes(s, tipo: str, ahora: datetime, dias: int) -> list[dict]:
    lim = (ahora - pd.Timedelta(days=dias)).isoformat()
    return sorted((q for q in s.curiosidad.get("preguntas", []) if q["tipo"] == tipo and q["nacio"] >= lim), key=lambda q: q["nacio"], reverse=True)


def contar(s, ahora: datetime) -> list[str]:
    """Lo que se pregunta, lo que encontró y lo que sigue sin saber."""
    if not s.curiosidad:
        return ["Todavía no tengo preguntas guardadas: empiezo a anotarlas en mi próxima lectura de internet."]
    out = []
    movs = _recientes(s, "por_que", ahora, 7)
    if movs:
        out += ["Movimientos que me llamaron la atención:", *(f"- {en_palabras(q)}" for q in sorted(movs, key=lambda q: (q["sesion"], q["veces"]), reverse=True)[:4])]
    if inf := [q for q in _recientes(s, "como_le_fue", ahora, 14) if q.get("respuesta")]:
        out += ["Leí informes de empresas:", *(f"- {q['respuesta']}" for q in inf[:3])]
    if c := s.curiosidad.get("cuaderno"):
        out += ["Lo último que aprendí de una fuente abierta:", *(f"- {n['tema']}: {n['dice']} ({n['enlace']})" for n in c[-2:][::-1])]
    abiertas = [q["pregunta"] for q in s.curiosidad.get("preguntas", []) if q["estado"] == "abierta"]
    out.append(f"Me quedan {len(abiertas)} preguntas sin respuesta y sigo buscando." if len(abiertas) > 1 else
               f"Me queda una pregunta sin respuesta: {abiertas[0]}" if abiertas else "No me queda ninguna pregunta abierta por ahora.")
    out.append("Entender por qué algo se movió me sirve para medir riesgo; no abro operaciones por eso.")
    return out


def por_que(s, a: str, ahora: datetime) -> list[str]:
    from probable import mundo
    mias = [q for q in _recientes(s, "por_que", ahora, 30) if q["activo"] == a]
    out = [en_palabras(q) + (f" ({', '.join(q['fuentes'])})" if q.get("fuentes") else "") for q in sorted(mias, key=lambda q: q["sesion"], reverse=True)[:2]]
    if not out:
        out = [f"No me llamó la atención ningún movimiento de {a} en los últimos 30 días que tengo anotados: solo me pregunto por los que salen de lo normal en él."]
    return [*out, *(mundo.de_activo(s, a, ahora) if s.mundo else [])]


def que_es(s, pregunta: str) -> list[str]:
    from probable import mente
    t = termino(pregunta) or ""
    if n := en_cuaderno(s.curiosidad.get("cuaderno", []), t):
        otro = [] if mente._norm(n["tema"]) == t else [f"No encontré un artículo propio de «{t}». Wikipedia me lleva a «{n['tema']}», que puede ser algo cercano y no lo mismo:"]
        return [*otro, f"{n['dice']}", f"Lo leí en Wikipedia, «{n['tema']}» ({n['enlace']}, texto CC BY-SA)."]
    if any(q["estado"] == "sin respuesta" and q.get("termino") == t for q in s.curiosidad.get("preguntas", [])):
        return [f"Busqué «{t}» y no encontré una explicación de economía en la que confíe. Si me cuentas en qué contexto lo viste, lo miro mejor."]
    return [f"No sé qué es «{t}». Lo anoto y lo busco en una de mis próximas lecturas de internet."]


def pensamientos(s, ahora: datetime) -> list:
    """Lo que le intriga sin que nadie pregunte: el movimiento más raro que sigue sin explicación."""
    from probable import mente
    x = [q for q in _recientes(s, "por_que", ahora, 7) if q["estado"] != "respondida" and q.get("miradas")]
    return [mente.Pensamiento("observo", en_palabras(max(x, key=lambda q: q["veces"])), ["salidas/curiosidad.json (rama novedades)"])] if x else []
