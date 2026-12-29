"""Descargas gratis de documentos oficiales: EDGAR (SEC) y la Cámara de Representantes de EE. UU.

Todo sale de la fuente original, no de las apps que la revenden. La SEC admite hasta 10 pedidos por segundo; aquí van
unos 8. Se identifica como programa de investigación, sin datos personales."""

from __future__ import annotations

import io
import json
import re
import threading
import time
import zipfile
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from urllib.parse import quote

import requests

from probable import movimientos as mv

AGENTE = "PROBABLE investigacion research@probable.invalid"
SEC = "https://www.sec.gov/"
EDGAR = SEC + "Archives/"  # los índices dan la ruta desde aquí
OGE = "https://extapps2.oge.gov/201/Presiden.nsf/"
HYPER, HYPER_TABLA = "https://api.hyperliquid.xyz/info", "https://stats-data.hyperliquid.xyz/Mainnet/leaderboard"
CAMARA = "https://disclosures-clerk.house.gov/public_disc/"
_turno, _ultimo = threading.Lock(), [0.0]


def bajar(url: str, limite: int | None = None, intentos: int = 4, estricto: bool = False) -> bytes | None:
    """Contenido o None si no existe (404/403). `limite`: solo los primeros bytes. Reintenta fallos pasajeros. `estricto`:
    un 403 es un bloqueo y se levanta como error (la SEC también contesta 403 cuando un índice diario no existe)."""
    for i in range(intentos):
        with _turno:
            espera = _ultimo[0] + 0.125 - time.monotonic()
            if espera > 0:
                time.sleep(espera)
            _ultimo[0] = time.monotonic()
        try:
            with requests.get(url, headers={"User-Agent": AGENTE}, timeout=60, stream=limite is not None) as r:
                if r.status_code == 404 or (r.status_code == 403 and not estricto):
                    return None
                r.raise_for_status()
                return r.raw.read(limite, decode_content=True) if limite else r.content
        except requests.RequestException:
            if i == intentos - 1:
                raise
            time.sleep(2 ** (i + 1))
    return None


def en_paralelo(f: Callable, cosas: Iterable, hilos: int = 8) -> list:
    with ThreadPoolExecutor(hilos) as pool:
        return list(pool.map(f, cosas))


def texto(url: str, limite: int | None = None) -> str:
    return (bajar(url, limite) or b"").decode("utf-8", "replace")


def documento(url: str, limite: int | None = None) -> str:
    """Texto de un documento que figura en un índice: si niegan el acceso, falla en vez de parecer vacío."""
    return (bajar(url, limite, estricto=True) or b"").decode("utf-8", "replace")


def indice_trimestral(anio: int, trimestre: int) -> list[tuple]:
    return mv.indice(texto(f"{EDGAR}edgar/full-index/{anio}/QTR{trimestre}/form.idx"))


def indice_diario(d: date) -> list[tuple]:
    """Vacío si ese día no hubo índice (fin de semana, feriado o todavía no sale)."""
    return mv.indice(texto(f"{EDGAR}edgar/daily-index/{d.year}/QTR{(d.month + 2) // 3}/form.{d:%Y%m%d}.idx"))


def camara(anio: int) -> list[dict]:
    b = bajar(f"{CAMARA}financial-pdfs/{anio}FD.zip")
    if not b:
        return []
    z = zipfile.ZipFile(io.BytesIO(b))
    return mv.indice_camara(z.read(next(n for n in z.namelist() if n.lower().endswith(".xml"))))


def url_camara(d: dict) -> str:
    return f"{CAMARA}ptr-pdfs/{d['anio']}/{d['doc']}.pdf"


def informes_oge(quien: str) -> list[dict]:
    """Informes de operaciones (278-T) de un funcionario en la Oficina de Ética del Gobierno de EE. UU., del último al primero."""
    url = f"{OGE}API.xsp/v3/rest?draw=1&start=0&length=100&search%5Bvalue%5D={quote(quien.split(',')[0])}&order%5B0%5D%5Bcolumn%5D=0&order%5B0%5D%5Bdir%5D=desc"
    return mv.indice_oge(json.loads(bajar(url, estricto=True) or b"{}", strict=False), quien)


def hyperliquid(cuerpo: dict | None = None):
    """Datos públicos y sin clave de Hyperliquid (futuros de cripto): con `cuerpo`, una consulta; sin él, su tabla de cuentas."""
    for i in range(4):
        try:
            r = requests.post(HYPER, json=cuerpo, timeout=60) if cuerpo else requests.get(HYPER_TABLA, timeout=120)
            r.raise_for_status()
            time.sleep(1.2 if cuerpo else 0)  # con esta pausa no corta
            return r.json()
        except requests.RequestException:
            if i == 3:
                raise
            time.sleep(10 * (i + 1))
    return None


def texto_pdf(url: str) -> str:
    b = bajar(url, estricto=True)
    if not b:
        return ""
    from pypdf import PdfReader
    try:
        return "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(b)).pages)
    except Exception as e:  # noqa: BLE001 — un PDF roto no debe tumbar los demás
        print(f"PDF ilegible {url}: {type(e).__name__}", flush=True)
        return ""


def nombres() -> mv.Nombres:
    """Nombre de empresa → símbolo, con la lista oficial de la SEC."""
    x = json.loads(bajar(f"{SEC}files/company_tickers.json", estricto=True) or b"{}")
    if not x:
        raise ValueError("la lista de empresas de la SEC llegó vacía")
    return mv.Nombres([(y["ticker"], y["title"]) for y in x.values()])


class Codigos:
    """CUSIP ↔ símbolo en cada fecha, de los informes quincenales de entregas fallidas de la SEC (gratis)."""

    def __init__(self, filas: Iterable[tuple[str, str, str]]):  # (AAAAMMDD, CUSIP, símbolo)
        self.por_cusip: dict[str, dict[str, str]] = {}
        self.por_simbolo: dict[str, dict[str, str]] = {}
        for dia, cusip, simbolo in filas:
            self.por_cusip.setdefault(cusip, {})[dia[:6]] = simbolo
            self.por_simbolo.setdefault(simbolo, {})[dia[:6]] = cusip

    def simbolo(self, cusip: str) -> str | None:
        """El último símbolo que tuvo. None si ese símbolo pasó después a otra empresa (sus precios serían ajenos)."""
        h = self.por_cusip.get(cusip)
        if not h:
            return None
        s = h[max(h)]
        de_quien = self.por_simbolo[s]
        return s if de_quien[max(de_quien)][:6] == cusip[:6] else None

    def cusip(self, simbolo: str, d: date) -> str | None:
        """De qué empresa era ese símbolo en esa fecha (el informe más cercano)."""
        h = self.por_simbolo.get(simbolo.replace(".", ""), {}) or self.por_simbolo.get(simbolo, {})
        if not h:
            return None
        m = d.year * 12 + d.month
        return h[min(h, key=lambda k: abs(int(k[:4]) * 12 + int(k[4:6]) - m))]


def codigos(desde: date, hasta: date) -> Codigos:
    enlaces: dict[str, str] = {}
    for pagina in ("data-research/sec-markets-data/fails-deliver-data", "data/foiadocsfailsdatahtm"):
        for ruta, clave in re.findall(r'href="([^"]*cnsfails(\d{6}[ab])[^"]*\.zip)"', texto(SEC + pagina)):
            enlaces.setdefault(clave, ruta if ruta.startswith("http") else SEC + ruta.lstrip("/"))
    claves = [k for k in sorted(enlaces) if f"{desde:%Y%m}" <= k[:6] <= f"{hasta:%Y%m}"]
    print(f"códigos: {len(enlaces)} archivos listados, {len(claves)} en el periodo", flush=True)

    def leer(k: str) -> list[tuple[str, str, str]]:
        b = bajar(enlaces[k])
        if not b:
            return []
        z = zipfile.ZipFile(io.BytesIO(b))
        filas = (x.split("|") for x in z.read(z.namelist()[0]).decode("latin-1").splitlines()[1:])
        return sorted({(f[0], f[1], f[2]) for f in filas if len(f) > 4 and f[0].isdigit() and len(f[1]) == 9 and f[2]})
    return Codigos(x for filas in en_paralelo(leer, claves, 4) for x in filas)


CLASES = {"BRKB": "BRK.B", "BRKA": "BRK.A", "BFB": "BF.B", "BFA": "BF.A", "HEIA": "HEI.A", "LENB": "LEN.B",
          "LGFA": "LGF.A", "LGFB": "LGF.B", "MOGA": "MOG.A"}


def en_alpaca(simbolo: str) -> str:
    """La SEC escribe BRKB y Alpaca BRK.B."""
    return CLASES.get(simbolo, simbolo)
