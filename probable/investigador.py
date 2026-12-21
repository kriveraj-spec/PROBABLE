"""Investigador autónomo de PROBABLE: la mente elige sola qué leer, lo lee y lo cruza con lo que ya sabe.

Pedido de Rivera (21-dic-2026): que PROBABLE «navegue solo», con curiosidad propia, y analice lo que encuentra. Se hace
dentro de la ley y sin gasto:

- **Solo fuentes abiertas que permiten acceso automático** (por ahora la API pública de arXiv, con su pausa de 3 s
  entre consultas). Nada de entrar donde no hay permiso ni de saltarse las reglas de un sitio.
- **Por tandas programadas** (una corrida nocturna gratis en GitHub Actions), no un proceso 24/7 de pago.
- **Nunca decide ni opera**: un hallazgo solo puede convertirse en propuesta; probarlo sigue el pre-registro de siempre.

Ciclo de cada tanda:

1. `temas` saca preguntas de su propia memoria: los mecanismos de las señales que pasaron (buscar literatura que las
   explique o las contradiga), los flujos obligados que aún no probó y las causas por las que más falla.
2. `curiosidad` puntúa cada tema: C = α·novedad + β·ganancia de información + γ·relevancia − δ·costo. La novedad baja
   cada vez que lo lee; la ganancia de información es la incertidumbre de una Beta sobre «este tema me da hallazgos
   útiles»; la relevancia es mayor para mecanismos de flujos con fecha conocida (lo único que ha funcionado).
3. Lee los mejores temas (`lector`), evalúa cada documento (`evaluar`): ¿habla de algo que ya probé y falló? ¿es nuevo?
   ¿trae un mecanismo con fecha conocida?
4. Guarda hallazgos con fuente y fecha, actualiza lo que aprendió de cada tema y deja un informe."""

from __future__ import annotations

import math
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass, field

from probable import mente

ARXIV = "https://export.arxiv.org/api/query"
ATOM = "{http://www.w3.org/2005/Atom}"
VERSION = 3  # sube cuando cambia cómo se evalúa: el estado viejo se descarta
PESOS = {"novedad": 1.0, "informacion": 1.0, "relevancia": 1.5, "costo": 0.3}

# Las memorias están en español y los artículos en inglés: un glosario de mecanismos permite que `ya_probado` los cruce.
GLOSARIO = {
    "auction": "subasta", "treasury": "tesoro", "fomc": "fed", "federal reserve": "fed", "pre-announcement": "víspera",
    "rebalancing": "rebalanceo", "month-end": "fin de mes", "turn of the month": "cambio de mes", "pension": "pensiones",
    "momentum": "impulso", "trend": "tendencia", "reversal": "reversión", "mean reversion": "reversión",
    "volatility": "volatilidad", "options expiration": "vencimiento opciones", "expiration": "vencimiento",
    "candlestick": "velas", "technical analysis": "gráficos figuras", "fibonacci": "fibonacci", "rsi": "rsi",
    "support and resistance": "soportes resistencias", "order flow": "flujos", "flows": "flujos", "dividend": "dividendos",
    "buyback": "recompras", "repurchase": "recompras", "tax-loss": "pérdidas fiscales", "holiday": "feriados",
    "earnings": "resultados", "short interest": "venta corto", "short selling": "venta corto", "intraday": "intradía",
    "machine learning": "aprendizaje automático", "deep learning": "aprendizaje automático", "sentiment": "noticias",
    "news": "noticias", "leveraged etf": "etf apalancados", "index reconstitution": "russell", "russell": "russell",
    "s&p 500 index": "rebalanceo s&p", "futures roll": "roll futuros", "vix": "vix", "liquidity": "liquidez",
    "opening range": "rango apertura", "retirement": "jubilación", "payday": "quincenal", "401(k)": "401k",
    "coupon": "cupones", "repatriation": "repatriación", "fiscal year": "año fiscal", "january effect": "enero", "breakout": "ruptura", "trend following": "tendencia",
}


@dataclass
class Tema:
    id: str
    consulta: str  # consulta para la fuente (inglés)
    porque: str
    relevancia: float  # 0–1
    evidencia: list[str] = field(default_factory=list)
    requerido: str = ""  # expresión que el artículo tiene que contener para hablar de este tema


@dataclass
class Documento:
    id: str
    titulo: str
    resumen: str
    publicado: str
    enlace: str
    fuente: str = "arXiv"


@dataclass
class Hallazgo:
    doc: Documento
    tema: str
    veredicto: str  # «ya probado», «nuevo con mecanismo», «nuevo», «poco útil»
    relacion: str  # id de mi memoria con el que se cruza
    util: bool
    visto: str


# ---------------------------------------------------------------- qué investigar
MECANISMOS = {
    "LAB-44": ("FOMC pre-announcement drift stock returns", "Entender por qué sube la víspera de la Fed y cuándo dejaría de pasar",
               r"fomc|federal reserve|monetary policy announcement"),
    "LAB-50": ("Treasury auction cycle yields supply", "Entender por qué TLT baja antes de las subastas y si es estable",
               r"auction"),
    "LAB-74": ("month-end rebalancing pension funds equity bond returns", "Entender el rebalanceo de fin de mes y sus riesgos",
               r"rebalanc"),
}
CONSULTAS_FLUJO = {
    "reinversión de cupones e intereses del Tesoro a mitad y fin de mes": "Treasury coupon payment reinvestment bond returns",
    "aportes quincenales de planes de jubilación 401k": "retirement contributions payday flows stock returns",
    "reinversión de dividendos trimestrales del SPY tras la fecha ex-dividendo": "dividend reinvestment flows index returns",
    "ventana de silencio de recompras de acciones antes de resultados": "share repurchase blackout window returns",
    "repatriación por cierre del año fiscal japonés en marzo": "Japanese fiscal year end repatriation currency flows",
    "ventas por pérdidas fiscales en diciembre y rebote de enero": "tax-loss selling January effect",
    "vencimiento trimestral de opciones y futuros": "options expiration week returns hedging flows",
}


def temas(s: mente.Saber) -> list[Tema]:
    out = []
    for k in mente.pasaron(s):
        if k in MECANISMOS:
            q, p, req = MECANISMOS[k]
            out.append(Tema(f"mecanismo:{k}", q, p, 1.0, [k], req))
    for idea, q in CONSULTAS_FLUJO.items():
        ya = mente.ya_probado(s, idea)
        out.append(Tema(f"flujo:{idea[:40]}", q, f"Flujo obligado aún no probado: {idea}" if not ya else
                        f"Flujo que ya falló ({ya}); buscar si alguien lo encontró de otra forma", 0.8 if not ya else 0.3,
                        [ya] if ya else []))
    for causa, _ in mente.causas_raiz(s)[:2]:
        if causa in ("costos", "ruido"):
            out.append(Tema(f"causa:{causa}", "transaction costs predictability stock returns out-of-sample"
                            if causa == "costos" else "return predictability out-of-sample failure",
                            f"Mi causa de fallo más común es «{causa}»: buscar quién la resolvió", 0.5))
    return out


def curiosidad(t: Tema, estado: dict, pesos: dict = PESOS) -> float:
    """C = α·N + β·I + γ·R − δ·K con lo que ya sabe de ese tema (`estado['temas'][id]`)."""
    e = estado.get("temas", {}).get(t.id, {})
    lecturas, utiles = e.get("lecturas", 0), e.get("utiles", 0)
    novedad = 1.0 / (1.0 + lecturas)
    a, b = 1 + utiles, 1 + lecturas - utiles
    informacion = math.sqrt(a * b / ((a + b) ** 2 * (a + b + 1))) / math.sqrt(1 / 12)  # 1 sin datos, baja al aprender
    costo = e.get("consultas", 0) / 10
    return round(pesos["novedad"] * novedad + pesos["informacion"] * informacion + pesos["relevancia"] * t.relevancia
                 - pesos["costo"] * costo, 4)


# ---------------------------------------------------------------- leer
CATEGORIAS = "(" + " OR ".join(f"cat:q-fin.{c}" for c in ("CP", "EC", "GN", "MF", "PM", "PR", "RM", "ST", "TR")) + \
    " OR cat:econ.GN OR cat:econ.EM)"
VACIAS_EN = {"and", "or", "the", "of", "in", "on", "for", "to", "a", "an", "with", "stock", "returns", "return"}


def consultas_arxiv(consulta: str) -> list[str]:
    """De la más estricta a la más amplia: todas las palabras, las 3 y las 2 primeras, y cualquiera en el título;
    siempre dentro de finanzas y economía (arXiv no acepta comodines en las categorías)."""
    w = [x for x in re.findall(r"[A-Za-z0-9\-]+", consulta) if x.lower() not in VACIAS_EN][:6]
    if not w:
        return []

    def y(ps: list[str]) -> str:
        return "(" + " AND ".join(f"abs:{x}" for x in ps) + ")"
    out = [y(w), y(w[:3]) if len(w) > 3 else None, y(w[:2]) if len(w) > 2 else None,
           "(" + " OR ".join(f"ti:{x}" for x in w) + ")"]
    return [f"{q} AND {CATEGORIAS}" for q in dict.fromkeys(x for x in out if x)]


def leer_arxiv(consulta: str, n: int = 8, pausa: float = 3.0) -> list[Documento]:
    """API pública de arXiv (Atom). Respeta la pausa de 3 s que pide arXiv entre consultas y va ampliando la
    búsqueda hasta encontrar algo."""
    for q in consultas_arxiv(consulta):
        url = ARXIV + "?" + urllib.parse.urlencode({"search_query": q, "max_results": n, "sortBy": "relevance"})
        req = urllib.request.Request(url, headers={"User-Agent": "PROBABLE-investigador/1.0 (proyecto de investigación)"})
        with urllib.request.urlopen(req, timeout=60) as r:
            xml = r.read()
        time.sleep(pausa)
        docs = parsear_atom(xml)
        if docs:
            return docs
    return []


def parsear_atom(xml: bytes) -> list[Documento]:
    raiz = ET.fromstring(xml)
    out = []
    for e in raiz.findall(f"{ATOM}entry"):
        def txt(tag: str, e: ET.Element = e) -> str:
            x = e.find(f"{ATOM}{tag}")
            return " ".join((x.text or "").split()) if x is not None else ""
        out.append(Documento(txt("id").rsplit("/", 1)[-1], txt("title"), txt("summary"), txt("published")[:10], txt("id")))
    return out


# ---------------------------------------------------------------- evaluar
def traducir(texto: str) -> str:
    t = texto.lower()
    return " ".join(v for k, v in GLOSARIO.items() if k in t)


FECHA_CONOCIDA = re.compile(r"auction|announcement|fomc|month-end|turn of the month|rebalanc|expiration|calendar|"
                            r"schedul|payday|fiscal year|index inclusion|reconstitution|dividend", re.IGNORECASE)
FUERA_DE_MUESTRA = re.compile(r"out-of-sample|out of sample|transaction cost|robust", re.IGNORECASE)


def evaluar(d: Documento, t: Tema, s: mente.Saber, vistos: set[str], cuando: str) -> Hallazgo | None:
    if d.id in vistos:
        return None
    es = traducir(d.titulo + " " + d.resumen)
    ya = mente.ya_probado(s, es) if len(mente.fichas(es)) >= 2 else None  # con una sola palabra no basta
    texto = (d.titulo + " " + d.resumen).lower()
    claves = [w.lower() for w in re.findall(r"[A-Za-z0-9\-]+", t.consulta) if w.lower() not in VACIAS_EN]
    pertinencia = sum(w in texto for w in claves) / max(len(claves), 1)
    requerido = t.requerido or (claves[0] if claves else "")
    del_tema = pertinencia >= 0.5 and bool(re.search(requerido, texto))  # que hable del tema, no solo de fechas
    mecanismo = bool(FECHA_CONOCIDA.search(texto)) and del_tema
    serio = bool(FUERA_DE_MUESTRA.search(d.resumen)) and del_tema
    if ya:
        veredicto, util, relacion = "ya probado", False, ya
    elif t.id.startswith("mecanismo:") and mecanismo:
        veredicto, util, relacion = "explica o contradice una señal que pasó", True, t.evidencia[0]
    elif ya:
        veredicto, util, relacion = "ya probado", False, ya
    elif mecanismo:
        veredicto, util, relacion = "nuevo con mecanismo de fecha conocida", True, ""
    elif serio:
        veredicto, util, relacion = "nuevo (con prueba fuera de muestra o costos)", True, ""
    else:
        veredicto, util, relacion = "poco útil", False, ""
    return Hallazgo(d, t.id, veredicto, relacion, util, cuando)


# ---------------------------------------------------------------- ciclo
def ciclo(s: mente.Saber, estado: dict, lector=leer_arxiv, cuando: str = "", presupuesto: int = 3,
          por_tema: int = 8) -> list[Hallazgo]:
    """Una tanda: elige `presupuesto` temas por curiosidad, los lee, guarda hallazgos y aprende de cada tema.
    Modifica `estado` in situ: {'temas': {id: {lecturas, utiles, consultas, ultima}}, 'vistos': [...]}."""
    ts = sorted(temas(s), key=lambda t: -curiosidad(t, estado))[:presupuesto]
    vistos = set(estado.setdefault("vistos", []))
    nuevos: list[Hallazgo] = []
    for t in ts:
        e = estado.setdefault("temas", {}).setdefault(t.id, {"lecturas": 0, "utiles": 0, "consultas": 0})
        e["consultas"] += 1
        e["ultima"] = cuando
        e["curiosidad"] = curiosidad(t, estado)
        try:
            docs = lector(t.consulta, por_tema)
            e["encontrados"] = len(docs)
        except (OSError, ET.ParseError) as err:
            e["error"] = str(err)[:200]
            continue
        for d in docs:
            h = evaluar(d, t, s, vistos, cuando)
            if h is None:
                continue
            vistos.add(d.id)
            e["lecturas"] += 1
            e["utiles"] += h.util
            nuevos.append(h)
    estado["vistos"] = sorted(vistos)[-5000:]
    return nuevos


def a_dict(h: Hallazgo) -> dict:
    return asdict(h)


def informe(hallazgos: list[dict], estado: dict, s: mente.Saber, cuando: str) -> str:
    t = [f"# Investigador de PROBABLE · {cuando}", "",
         ("Lee solo fuentes abiertas que permiten acceso automático (arXiv por ahora), por tandas nocturnas. Elige qué leer "
         "por curiosidad (novedad + lo que aprendería + relevancia − costo). Nunca decide ni opera."), "",
         "## Qué quiero investigar y por qué", "", "| Tema | Curiosidad | Leídos | Útiles | Por qué |", "|---|---|---|---|---|"]
    for x in sorted(temas(s), key=lambda x: -curiosidad(x, estado)):
        e = estado.get("temas", {}).get(x.id, {})
        t.append(f"| {x.id} | {curiosidad(x, estado):.2f} | {e.get('lecturas', 0)} | {e.get('utiles', 0)} | {x.porque} |")
    utiles = [h for h in hallazgos if h.get("util")]
    t += ["", f"## Hallazgos útiles (últimos {min(len(utiles), 15)} de {len(utiles)})", ""]
    for h in utiles[-15:]:
        d = h["doc"]
        rel = f" · se cruza con {h['relacion']}" if h.get("relacion") else ""
        t.append(f"- **{d['titulo']}** ({d['publicado']}, [{d['fuente']}]({d['enlace']})) — {h['veredicto']}{rel}. "
                 f"Tema {h['tema']}; visto {h['visto']}.")
    descartes = [h for h in hallazgos if h.get("veredicto") == "ya probado"]
    if descartes:
        t += ["", f"## Leído y descartado porque ya lo probé ({len(descartes)})", ""]
        t += [f"- {h['doc']['titulo']} → {h['relacion']}" for h in descartes[-10:]]
    t += ["", "## Límites", "", "Solo fuentes abiertas y legales, con sus pausas. " + mente.LIMITES, ""]
    return "\n".join(t)
