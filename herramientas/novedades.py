"""Lector de internet de PROBABLE: qué se publicó, a quién toca y qué espera (probable/novedades.py). Solo lee: no manda órdenes.

    uv run python -m herramientas.novedades leer    # lee lo nuevo, anota lo que espera de la próxima sesión y califica lo vencido
    uv run python -m herramientas.novedades datos   # opción `novedades` del laboratorio: lectura completa sin guardar nada

Fuentes gratis: SEC (lo que presentan las 48 empresas), Fed, empleo e inflación (BLS), PIB (BEA), Banco Central Europeo, energía
(EIA), Casa Blanca y noticias de Alpaca. De las noticias se guarda activo, hora y enlace, sin el texto: el repositorio es público.
Deja en la rama `novedades`: salidas/novedades.jsonl, salidas/expectativas.jsonl y salidas/novedades_resumen.json, que lee la mente.
"""

from __future__ import annotations

import html
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path

from herramientas.labnv1 import AGENTE as AGENTE_SEC
from herramientas.labnv1 import CIK, edgar
from probable import dias, mente
from probable import novedades as nv

RAIZ = Path(__file__).resolve().parents[1]
SALIDAS = RAIZ / "salidas"
MEDIDAS = RAIZ / "calibraciones" / "novedades.json"
MACRO = RAIZ / "calibraciones" / "novedades_macro.json"
AGENTE = "PROBABLE-investigacion/1.0 (research bot)"
DIAS_ATRAS, DIAS_GUARDA = 4, 45
OFICIALES = {
    "Fed": "https://www.federalreserve.gov/feeds/press_all.xml",
    "Empleo": "https://www.bls.gov/feed/empsit.rss",
    "Inflación": "https://www.bls.gov/feed/cpi.rss",
    "Precios al productor": "https://www.bls.gov/feed/ppi.rss",
    "PIB e ingresos": "https://apps.bea.gov/rss/rss.xml",
    "Banco Central Europeo": "https://www.ecb.europa.eu/rss/press.html",
    "Energía": "https://www.eia.gov/rss/todayinenergy.xml",
    "Energía, prensa": "https://www.eia.gov/rss/press_rss.xml",
    "Casa Blanca": "https://www.whitehouse.gov/presidential-actions/feed/",
}
ALPACA = "https://data.alpaca.markets/v1beta1/news"


def _get(url: str, cabeceras: dict | None = None) -> bytes:
    pedido = urllib.request.Request(url, headers={"User-Agent": AGENTE, **(cabeceras or {})})
    with urllib.request.urlopen(pedido, timeout=30) as r:
        return r.read()


def _hora(x: str) -> datetime:
    try:
        d = datetime.fromisoformat(x.strip())
    except ValueError:
        d = parsedate_to_datetime(x.strip())
    return (d if d.tzinfo else d.replace(tzinfo=UTC)).astimezone(UTC)


def leer_canal(crudo: str, fuente: str, base: str = "") -> list[dict]:
    """RSS o Atom → novedades. Una entrada sin fecha o sin enlace no cuenta."""
    out = []
    for x in re.findall(r"<(?:item|entry)\b.*?</(?:item|entry)>", crudo, re.DOTALL):
        def campo(*nombres: str, x: str = x) -> str:
            for n in nombres:
                if m := re.search(rf"<{n}(?:\s[^>]*)?>(.*?)</{n}>", x, re.DOTALL):
                    t = re.sub(r"^\s*<!\[CDATA\[(.*?)\]\]>\s*$", r"\1", m[1], flags=re.DOTALL)
                    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()
            return ""
        enlace = campo("link") or next(iter(re.findall(r"<link[^>]*href=\"([^\"]+)\"", x)), "")
        enlace = urllib.parse.urljoin(base, enlace)
        cuando = campo("pubDate", "published", "updated", "dc:date")
        try:
            hora = _hora(cuando)
        except (ValueError, TypeError):
            continue
        if enlace.startswith("http"):
            out.append({"id": f"{fuente}:{enlace}", "fuente": fuente, "clases": ["oficial"], "titulo": campo("title")[:200],
                        "activos": nv.toca_oficial(fuente, campo("title"), campo("category")), "publicado": hora.isoformat(timespec="seconds"), "url": enlace})
    return out


def cik_vigentes() -> dict[str, int]:
    """Número de cada empresa según la SEC hoy: cambia cuando una se reorganiza (Disney en 2019, Exxon después de 2024)."""
    d = json.loads(_get("https://www.sec.gov/files/company_tickers.json", {"User-Agent": AGENTE_SEC}))
    return {**CIK, **{x["ticker"]: x["cik_str"] for x in d.values() if x["ticker"] in CIK}}


def leer_sec(activo: str, cik: int, desde: datetime, utc: bool = True) -> list[dict]:
    d = edgar(f"CIK{cik:010d}.json")["filings"]["recent"]
    out = []
    for n, acepta, forma, items, doc in zip(d["accessionNumber"], d["acceptanceDateTime"], d["form"], d["items"], d["primaryDocument"], strict=True):
        hora = datetime.fromisoformat(acepta[:19]).replace(tzinfo=UTC if utc else mente.NY).astimezone(UTC)
        clases = nv.clases_sec(forma, items or "")
        if hora >= desde and clases:
            out.append({"id": f"SEC:{n}", "fuente": "SEC", "clases": clases, "titulo": f"{activo}: {', '.join(nv.NOMBRES[k] for k in clases)} ({forma})",
                        "activos": [activo], "publicado": hora.isoformat(timespec="seconds"),
                        "url": f"https://www.sec.gov/Archives/edgar/data/{cik}/{n.replace('-', '')}/{doc}"})
    return out


def leer_noticias(desde: datetime) -> list[dict]:
    """Noticias de los 79 activos. Sin el texto (licencia); el enlace lleva a la fuente."""
    cab = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
    out, pagina = [], None
    for _ in range(6):  # como mucho 300: la clave la comparte la cuenta paper
        q = {"symbols": ",".join(dias.UNIVERSO), "start": f"{desde:%Y-%m-%dT%H:%M:%SZ}", "limit": 50, "sort": "desc"}
        d = json.loads(_get(f"{ALPACA}?{urllib.parse.urlencode(q | ({'page_token': pagina} if pagina else {}))}", cab))
        for n in d.get("news") or []:
            mios = [a for a in n.get("symbols", []) if a in dias.UNIVERSO]
            if mios:
                out.append({"id": f"alpaca:{n['id']}", "fuente": "Noticias", "clases": ["prensa"], "titulo": "", "activos": mios,
                            "publicado": _hora(n["created_at"]).isoformat(timespec="seconds"), "url": n.get("url") or ""})
        pagina = d.get("next_page_token")
        if not pagina:
            break
    return out


def fuentes(desde: datetime, utc: bool) -> dict:
    """nombre → función que la lee."""
    def sec() -> list[dict]:
        out, malas = [], []
        try:
            numeros = cik_vigentes()
        except (OSError, ValueError) as e:
            print(f"::warning::sin la lista de la SEC ({e}): uso los números guardados", flush=True)
            numeros = CIK
        for a, k in numeros.items():
            try:
                out += leer_sec(a, k, desde, utc)
            except (OSError, KeyError, ValueError):
                malas.append(a)
        if len(malas) > len(CIK) // 4:
            raise OSError(f"no respondió para {len(malas)} de {len(CIK)} empresas")
        return out
    return {"SEC": sec, "Noticias": lambda: leer_noticias(desde),
            **{n: (lambda n=n, u=u: _canal(n, u)) for n, u in OFICIALES.items()}}


def _canal(nombre: str, url: str) -> list[dict]:
    crudo = _get(url).decode("utf-8", "replace")
    x = leer_canal(crudo, nombre, url)
    if not x:
        raise ValueError(f"respondió, pero sin ninguna entrada legible: {re.sub(r'\s+', ' ', crudo[:4000])[-900:]!r}")
    return x


def recoger(ahora: datetime, previas: list[dict], salud: dict, lectores: dict) -> list[dict]:
    """Lee cada fuente por separado: si una falla, las demás siguen y queda anotado cuál y desde cuándo."""
    ids, nuevas, corte = {x["id"] for x in previas}, [], (ahora - timedelta(days=DIAS_ATRAS)).isoformat()
    for nombre, leer in lectores.items():
        f = salud.setdefault(nombre, {})
        try:
            x = leer()
        except Exception as e:  # noqa: BLE001 - se anota y se avisa; una fuente caída no apaga a las otras
            f.update(fallas=f.get("fallas", 0) + 1, error=f"{type(e).__name__}: {str(e)[:160]}")
            print(f"::warning::{nombre} falló: {f['error']}", flush=True)
            continue
        f.update(ultimo_ok=ahora.isoformat(timespec="seconds"), fallas=0, error="", ultima=max([f.get("ultima", ""), *(n["publicado"] for n in x)]))
        buenas = [{**n, "visto": ahora.isoformat(timespec="seconds")} for n in x if n["id"] not in ids and corte <= n["publicado"] <= ahora.isoformat()]
        nuevas += buenas
        ids |= {n["id"] for n in buenas}
        print(f"{nombre}: {len(x)} leídas, {len(buenas)} nuevas", flush=True)
    return sorted(nuevas, key=lambda n: n["publicado"])


def _guardar(ruta: Path, filas: list[dict]) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text("".join(json.dumps(f, ensure_ascii=False) + "\n" for f in filas), encoding="utf-8")


def leer(ahora: datetime, carpeta: Path = SALIDAS, lectores: dict | None = None, cierres=None, salir: bool = True) -> dict:
    medido = mente._leer_json(MEDIDAS, {})
    medidas, usan = nv.con_numero(medido, mente._leer_json(MACRO, {}))
    resumen = mente._leer_json(carpeta / "novedades_resumen.json", {})
    previas, esperadas = (mente._leer_jsonl(carpeta / f"{n}.jsonl") for n in ("novedades", "expectativas"))
    salud = {k: v for k, v in resumen.get("fuentes", {}).items() if k == "precios" or k in {"SEC", "Noticias", *OFICIALES}}
    lectores = lectores or fuentes(ahora - timedelta(days=DIAS_ATRAS), medido.get("hora_edgar", "utc") == "utc")
    nuevas = recoger(ahora, previas, salud, lectores)
    hoy = ahora.astimezone(mente.NY).date()
    ses = mente.sesiones(hoy - timedelta(days=10), hoy + timedelta(days=15))
    for n in nuevas:
        d = nv.sesion_que_juzga(datetime.fromisoformat(n["publicado"]).astimezone(mente.NY), ses)
        n["juzga"] = d.isoformat() if d else None
    todas = [n for n in previas if n["publicado"] >= (ahora - timedelta(days=DIAS_GUARDA)).isoformat()] + nuevas
    proxima = nv.sesion_que_juzga(ahora.astimezone(mente.NY), ses)
    f, c = salud.setdefault("precios", {}), None
    try:
        if cierres is None:
            from herramientas.rangos import cierres_alpaca as cierres
        c = cierres(ahora)
        nv.calificar(esperadas, c, ahora)
        esperadas += nv.esperar(todas, proxima, c, nv.sumar_vivo(medidas, nv.validas(esperadas)), usan, esperadas, ahora)
        f.update(ultimo_ok=ahora.isoformat(timespec="seconds"), fallas=0, error="")
    except Exception as e:  # noqa: BLE001 - sin precios igual se guarda lo leído y se avisa
        f.update(fallas=f.get("fallas", 0) + 1, error=f"{type(e).__name__}: {str(e)[:160]}")
        print(f"::warning::precios: {f['error']}", flush=True)
    lecturas = [*resumen.get("lecturas", []), ahora.isoformat(timespec="seconds")][-500:]
    out = {"cuando": ahora.isoformat(timespec="seconds"), "fuentes": salud, "lecturas": lecturas,
           "novedades": [n for n in todas if n["publicado"] >= (ahora - timedelta(days=DIAS_ATRAS)).isoformat()][-600:],
           "expectativas": [e for e in esperadas if "fuerte" not in e] + [e for e in esperadas if "fuerte" in e][-300:],
           "marcador": nv.marcador(esperadas)}
    _guardar(carpeta / "novedades.jsonl", todas)
    _guardar(carpeta / "expectativas.jsonl", esperadas)
    (carpeta / "novedades_resumen.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    _curiosear(ahora, todas, c, carpeta, salir)
    caidas = [k for k, v in salud.items() if v.get("fallas")]
    print(f"{len(nuevas)} novedades nuevas; {sum('fuerte' not in e for e in esperadas)} expectativas abiertas; fallaron: {', '.join(caidas) or 'ninguna'}")
    return out


def _curiosear(ahora: datetime, novedades: list[dict], c, carpeta: Path, salir: bool) -> None:
    """Se hace preguntas y busca respuestas. Si algo falla queda dicho y lo ya averiguado se conserva; la lectura no se pierde."""
    from herramientas import curiosidad
    archivo = carpeta / "curiosidad.json"
    previo = mente._leer_json(archivo, {})
    try:
        r = curiosidad.averiguar(ahora, novedades, c, previo, busca=curiosidad.BUSCA if salir else 0)
    except Exception as e:  # noqa: BLE001 - pensar mal no debe tumbar la lectura
        r = {**previo, "fallos": [f"{type(e).__name__}: {str(e)[:160]}"]}
    for x in r.get("fallos", []):
        print(f"::warning::curiosidad: {x}", flush=True)
    archivo.write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")


def ensayar(ahora: datetime) -> None:
    """Una lectura completa con internet y precios reales en una carpeta que se borra, y cómo la contaría PROBABLE."""
    import tempfile

    from probable import mundo
    with tempfile.TemporaryDirectory() as t:
        r = leer(ahora, Path(t))
        leer(ahora, Path(t))  # la segunda no debe encontrar nada nuevo
    for n, f in r["fuentes"].items():
        print(f"{n}: última {f.get('ultima') or '-'} {f.get('error', '')}")
    print(f"Espera algo de {len(r['expectativas'])} activos.\n" + "\n".join(mundo.contar(mente.Saber(mundo=r), ahora)))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ahora = datetime.now(UTC)
    if sys.argv[1:] == ["leer"]:
        r = leer(ahora)
        malas = [k for k, v in r["fuentes"].items() if v.get("fallas")]
        if len(malas) >= 3 or "SEC" in malas or "precios" in malas:  # se guarda igual; la corrida avisa en rojo
            (SALIDAS / "novedades_fallo").write_text(", ".join(malas), encoding="utf-8")
    else:
        ensayar(ahora)


if __name__ == "__main__":
    main()
