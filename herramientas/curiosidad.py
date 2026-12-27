"""Sale a internet a buscar lo que PROBABLE se pregunta (probable/curiosidad.py). Corre dentro de cada lectura de novedades. No opera.

    uv run python -m herramientas.curiosidad          # opción de ensayo: hace preguntas con precios e internet reales y no guarda nada

Fuentes: lo ya leído, los datos por acción de la SEC y Wikipedia (gratis, con permiso de acceso automático, CC BY-SA). A Wikipedia solo
va el término suelto, nunca la pregunta de una persona. Pocas búsquedas por lectura para no cargar a nadie."""

from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.parse
from datetime import UTC, datetime, timedelta
from pathlib import Path

from probable import curiosidad as cu
from probable import mente

RAIZ = Path(__file__).resolve().parents[1]
DIALOGO = RAIZ / "coordinacion" / "contexto" / "dialogo_mente.jsonl"
WIKI = "https://{}.wikipedia.org/w/api.php"
BUSCA, GUARDA = 4, 400
ESPERA = 6  # horas sin volver a Wikipedia después de que diga «demasiadas consultas»


class Limite(Exception):
    """La fuente pidió ir más despacio: se le hace caso."""


def _wiki(idioma: str, **q) -> dict:
    from herramientas.novedades import _get
    try:
        return json.loads(_get(f"{WIKI.format(idioma)}?{urllib.parse.urlencode({'format': 'json', 'formatversion': 2, 'action': 'query', 'maxlag': 5, **q})}"))
    except urllib.error.HTTPError as e:
        if e.code in (403, 429):
            raise Limite(f"Wikipedia respondió {e.code}") from e
        raise


def _paginas(idioma: str, titulos: list[str]) -> list[dict]:
    """Artículos que existen con ese nombre exacto (o su redirección), sin páginas de desambiguación."""
    d = _wiki(idioma, titles="|".join(titulos[:20]), redirects=1, prop="extracts|langlinks|pageprops|info", exintro=1, explaintext=1, exlimit=20,
              lllang="es", lllimit=20, ppprop="disambiguation", inprop="url").get("query", {})
    return [p for p in d.get("pages", []) if not p.get("missing") and "disambiguation" not in p.get("pageprops", {}) and p.get("extract")]


def buscar_termino(t: str, ahora: datetime) -> dict | None:
    """Lo que Wikipedia en español (o en inglés) dice de un término, si trata de economía."""
    for idioma in ("es", "en"):
        x = _paginas(idioma, [t[0].upper() + t[1:]])
        if not x:  # el nombre no es exacto: el primer resultado sirve solo si contiene todas sus palabras
            r = _wiki(idioma, list="search", srsearch=t, srlimit=3).get("query", {}).get("search", [])
            palabras = set(mente._norm(t).split())
            x = _paginas(idioma, [z["title"] for z in r if palabras <= set(mente._norm(z["title"]).split())][:1]) if r else []
        if x and cu.DE_ECONOMIA.search(x[0]["extract"][:1500]):
            if idioma == "en" and (es := _en_espanol(x[0])):
                x = [es]
            return cu.nota(x[0]["title"], x[0]["extract"], x[0]["fullurl"], t, ahora)
    return None


def _en_espanol(p: dict) -> dict | None:
    """El mismo artículo en español, si existe."""
    t = next((x["title"] for x in p.get("langlinks", [])), None)
    return next(iter(_paginas("es", [t])), None) if t else None


def concepto_de(titulo: str, cuaderno: list[dict], ahora: datetime) -> dict | None:
    """Un concepto económico nuevo que aparezca con su nombre en un titular oficial, contado en español.

    Primero una consulta liviana (qué frases tienen artículo y de qué tratan); el texto se pide solo para el elegido."""
    frases = [f for f in cu.frases_de(titulo) if not cu.en_cuaderno(cuaderno, f)][:12]
    if not frases:
        return None
    d = _wiki("en", titles="|".join(frases), redirects=1, prop="description|langlinks|pageprops", lllang="es", lllimit=12, ppprop="disambiguation")
    for p in sorted(d.get("query", {}).get("pages", []), key=lambda p: -len(p["title"])):
        if p.get("missing") or "disambiguation" in p.get("pageprops", {}) or not cu.DE_ECONOMIA.search(f"{p['title']} {p.get('description', '')}"):
            continue
        if (q := _en_espanol(p)) and not cu.en_cuaderno(cuaderno, q["title"]):
            return cu.nota(q["title"], q["extract"], q["fullurl"], p["title"], ahora)
    return None


def _informes(novedades: list[dict], hechas: set[str]) -> list[dict]:
    return [{"id": cu._id("como le fue", n["id"]), "tipo": "como_le_fue", "activo": n["activos"][0], "doc": n["id"].removeprefix("SEC:"), "url": n["url"], "nacio": n["publicado"],
             "pregunta": f"¿Cómo le fue a {n['activos'][0]}?", "estado": "abierta"}
            for n in novedades if n["fuente"] == "SEC" and "informe" in n["clases"] and cu._id("como le fue", n["id"]) not in hechas]


def _como_le_fue(q: dict, ahora: datetime) -> dict:
    from herramientas.novedades import AGENTE_SEC, _get
    cik = q["url"].split("/data/")[1].split("/")[0]
    d = json.loads(_get(f"https://data.sec.gov/api/xbrl/companyconcept/CIK{int(cik):010d}/us-gaap/EarningsPerShareDiluted.json", {"User-Agent": AGENTE_SEC}))
    g = cu.ganancia(d, q["doc"])
    if g:
        return {**q, "estado": "respondida", "respuesta": cu.frase_ganancia(q["activo"], g), "fuentes": [q["url"]]}
    vieja = ahora - datetime.fromisoformat(q["nacio"]) > timedelta(days=5)
    return {**q, "estado": "sin respuesta" if vieja else "abierta"}


def dudas(dialogo: list[dict], hechas: set[str], ahora: datetime) -> list[dict]:
    """Lo que le preguntaron «¿qué es…?» y no supo."""
    from probable import conversacion
    out = {}
    for d in dialogo[-200:]:
        t = cu.termino(d.get("pregunta", ""))
        if t and not conversacion.explicar(d["pregunta"]) and (i := cu._id("que es", t)) not in hechas:
            out[i] = {"id": i, "tipo": "que_es", "termino": t, "pregunta": f"¿Qué es «{t}»?", "nacio": ahora.isoformat(timespec="seconds"), "estado": "abierta"}
    return list(out.values())


def averiguar(ahora: datetime, novedades: list[dict], c, previo: dict, dialogo: list[dict] | None = None, busca: int = BUSCA) -> dict:
    """Nuevas preguntas, otra mirada a las abiertas y hasta BUSCA salidas a internet. Un fallo deja la pregunta para la próxima."""
    preguntas = {q["id"]: q for q in previo.get("preguntas", [])}
    cuaderno, vistos, fallos = list(previo.get("cuaderno", [])), set(previo.get("vistos", [])), []
    nuevas = [{**q, "nacio": ahora.isoformat(timespec="seconds")} for q in (cu.raros(c) if c is not None else [])] + _informes(novedades, set(preguntas))
    nuevas += dudas(mente._leer_jsonl(DIALOGO) if dialogo is None else dialogo, set(preguntas), ahora)
    for q in nuevas:
        preguntas.setdefault(q["id"], q)
    salidas, pausa = 0, previo.get("pausa_wiki", "")

    def intenta(f, *x):
        nonlocal salidas, pausa
        salidas += 1
        try:
            return f(*x)
        except Limite as e:
            pausa = (ahora + timedelta(hours=ESPERA)).isoformat(timespec="seconds")
            fallos.append(f"{e}; no vuelvo antes de {ESPERA} horas")
            return None
        except Exception as e:  # noqa: BLE001 - internet falla; la pregunta sigue abierta y se avisa
            fallos.append(f"{f.__name__}: {type(e).__name__}: {str(e)[:100]}")
            return None
    for i, q in preguntas.items():
        if q["estado"] != "abierta":
            continue
        if q["tipo"] == "por_que":
            preguntas[i] = cu.responder_por_que(q, c, novedades, ahora) if c is not None else q
        elif salidas < busca and q["tipo"] == "como_le_fue":
            preguntas[i] = intenta(_como_le_fue, q, ahora) or q
        elif salidas < busca and q["tipo"] == "que_es" and ahora.isoformat() >= pausa:
            antes = len(fallos)
            n = cu.en_cuaderno(cuaderno, q["termino"]) or intenta(buscar_termino, q["termino"], ahora)
            if n:
                cuaderno = [*[x for x in cuaderno if x["enlace"] != n["enlace"]], n]
                preguntas[i] = {**q, "estado": "respondida", "respuesta": n["dice"], "fuentes": [n["enlace"]]}
            elif len(fallos) == antes:
                preguntas[i] = {**q, "estado": "sin respuesta"}
    for n in sorted((n for n in novedades if "oficial" in n["clases"] and n["id"] not in vistos), key=lambda n: n["publicado"], reverse=True):
        if salidas >= busca or ahora.isoformat() < pausa:
            break
        antes = len(fallos)
        x = intenta(concepto_de, n["titulo"], cuaderno, ahora)
        if len(fallos) == antes:
            vistos.add(n["id"])
        if x:
            cuaderno.append(x)
        break  # un titular por lectura: aprende de a poco y no carga a nadie
    corte = (ahora - timedelta(days=120)).isoformat()
    vivos = {n["id"] for n in novedades}
    return {"cuando": ahora.isoformat(timespec="seconds"), "preguntas": [q for q in preguntas.values() if q["nacio"] >= corte][-GUARDA:],
            "cuaderno": cuaderno[-GUARDA:], "vistos": sorted(vistos & vivos), "pausa_wiki": pausa, "fallos": fallos}


def main() -> None:
    """Ensayo: titulares reales, precios reales, internet real; nada se guarda."""
    from herramientas import novedades as hn
    from herramientas.rangos import cierres_alpaca
    sys.stdout.reconfigure(encoding="utf-8")
    ahora = datetime.now(UTC)
    ns = hn.recoger(ahora, [], {}, hn.fuentes(ahora - timedelta(days=hn.DIAS_ATRAS), True))
    canal = hn._canal("Fed", hn.OFICIALES["Fed"])  # más viejos, para tener de qué aprender en un fin de semana
    print("\nConceptos de titulares:")
    for t in ["The federal funds rate and quantitative tightening", *(n["titulo"] for n in canal[:3])]:
        try:
            x = concepto_de(t, [], ahora)
        except Limite as e:
            print(e)
            break
        print("-", t[:90], "→", x and (x["tema"], x["por"], x["dice"][:160]))
        time.sleep(8)
    r: dict = {}
    dialogo = [{"pregunta": "¿qué es el gamma squeeze?"}, {"pregunta": "¿qué es la curva de rendimiento?"}, {"pregunta": "¿qué significa asdfgh?"}]
    c = cierres_alpaca(ahora)
    for k in range(4):
        r = averiguar(ahora, ns + canal, c.iloc[:len(c) - 3 + k] if k < 3 else c, r, dialogo)
        time.sleep(5)
    # Un informe viejo conocido, para comprobar la lectura de la ganancia por acción.
    f = hn.edgar(f"CIK{hn.CIK['AAPL']:010d}.json")["filings"]["recent"]
    i = f["form"].index("10-Q")
    q = _informes([{"id": f"SEC:{f['accessionNumber'][i]}", "fuente": "SEC", "clases": ["informe"], "activos": ["AAPL"], "publicado": ahora.isoformat(),
                    "url": f"https://www.sec.gov/Archives/edgar/data/{hn.CIK['AAPL']}/x/y"}], set())[0]
    print(cu.en_palabras(_como_le_fue(q, ahora)))
    for q in r["preguntas"]:
        print("-", cu.en_palabras(q), q.get("fuentes"))
    print("\nCuaderno:")
    for n in r["cuaderno"]:
        print("-", n["tema"], "|", n["por"], "|", n["dice"], n["enlace"])
    print("Fallos:", r["fallos"])


if __name__ == "__main__":
    main()
