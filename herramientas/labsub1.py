"""LAB-SUB1: ¿la subasta larga del Tesoro ya figuraba en un calendario tentativo público a T−5? (protocolo en
investigacion/LAB_SUB1.md). Prueba de fecha = primera captura de la Wayback Machine del PDF.

Uso (en la nube, flujo Laboratorio opción labsub1): uv run --with pypdf python -m herramientas.labsub1 CARPETA_SIP"""

from __future__ import annotations

import io
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import UTC, date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

from herramientas import lab39, lab50
from herramientas.lab45 import cierres, probar, sesiones

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_SUB1_resultados.md"
CALENDARIOS = RAIZ / "calibraciones" / "calendarios_tentativos.json"
CDX = "https://web.archive.org/cdx/search/cdx"
PREFIJOS = (  # dónde publicó el Tesoro los PDF a lo largo de los años
    "home.treasury.gov/system/files/",
    "www.treasury.gov/resource-center/data-chart-center/quotes/Documents/",
    "www.treasury.gov/resource-center/debt-management/Documents/",
    "www.treasury.gov/press-center/press-releases/Documents/",
    "treasury.gov/resource-center/",
)
DISENO, JUICIO = ("2016-01-01", "2022-01-01"), ("2022-01-01", "2025-01-01")
COBERTURA_MIN = 0.80
AGENTE = {"User-Agent": "Mozilla/5.0 (investigacion PROBABLE)"}
MESES = {m: i + 1 for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}
PLAZO = re.compile(r"\b(10|20|30)\s*[-‐–]?\s*(?:year|yr)\b", re.IGNORECASE)
F_NUM = re.compile(r"\b(\d{1,2})/(\d{1,2})/(\d{2,4})\b")
F_TXT = re.compile(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(\d{1,2})(?:st|nd|rd|th)?(?:,?\s+(\d{4}))?",
                   re.IGNORECASE)


def _get(url: str, intentos: int = 4) -> bytes:
    for i in range(intentos):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENTE), timeout=90) as r:
                return r.read()
        except Exception as e:
            if i == intentos - 1:
                raise
            print(f"reintento {url[:90]}: {e}", flush=True)
            time.sleep(5 * (i + 1))
    return b""


def capturas(prefijo: str) -> list[dict]:
    """Versiones distintas (por contenido) de PDF «tentative» bajo un prefijo, con su PRIMERA captura."""
    q = urllib.parse.urlencode({"url": prefijo, "matchType": "prefix", "output": "json",
                                "fl": "timestamp,original,digest,statuscode",
                                "filter": ["statuscode:200", "original:.*[Tt]entative.*"]}, doseq=True)
    filas = json.loads(_get(f"{CDX}?{q}") or b"[]")
    primera: dict[tuple[str, str], str] = {}
    for ts, orig, dig, _ in filas[1:]:
        if not orig.lower().split("?")[0].endswith(".pdf"):
            continue
        k = (orig, dig)
        primera[k] = min(primera.get(k, ts), ts)
    return [{"original": o, "digest": d, "timestamp": t} for (o, d), t in sorted(primera.items(), key=lambda x: x[1])]


def texto_pdf(contenido: bytes) -> str:
    from pypdf import PdfReader
    return "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(contenido)).pages)


def _anio(mes: int, dia: int, ref: date) -> date | None:
    """Fecha sin año en un calendario capturado en `ref`: la más cercana hacia adelante (máx. ~9 meses)."""
    for y in (ref.year, ref.year + 1, ref.year - 1):
        try:
            d = date(y, mes, dia)
        except ValueError:
            continue
        if -90 <= (d - ref).days <= 280:
            return d
    return None


def fechas_linea(linea: str, ref: date) -> list[date]:
    out = []
    for m, d, y in F_NUM.findall(linea):
        y = int(y) + (2000 if len(y) == 2 else 0)
        try:
            out.append(date(y, int(m), int(d)))
        except ValueError:
            pass
    for mes, d, y in F_TXT.findall(linea):
        try:
            out.append(date(int(y), MESES[mes[:3].lower()], int(d)) if y else _anio(MESES[mes[:3].lower()], int(d), ref))
        except ValueError:
            pass
    return [x for x in out if x is not None]


COLUMNAS = (("auction", re.compile(r"\bauction", re.IGNORECASE)), ("anuncio", re.compile(r"\bannounce", re.IGNORECASE)),
            ("liquida", re.compile(r"\b(?:settle|issue)", re.IGNORECASE)))


def _encabezado(linea: str) -> list[str] | None:
    """Orden de las columnas de fecha si la línea es un encabezado (anuncio/subasta/liquidación)."""
    pos = [(m.start(), k) for k, rx in COLUMNAS if (m := rx.search(linea))]
    return [k for _, k in sorted(pos)] if len(pos) >= 2 and any(k == "auction" for _, k in pos) else None


def fecha_subasta(fechas: list[date], columnas: list[str] | None) -> date | None:
    """La fecha de SUBASTA de una fila; None si no se puede saber sin adivinar (conservador)."""
    if columnas and len(fechas) == len(columnas):
        return fechas[columnas.index("auction")]
    if len(fechas) == 3 and not columnas:  # formato estándar del Tesoro: anuncio, subasta, liquidación
        return sorted(fechas)[1]
    if len(fechas) == 1 and (not columnas or columnas == ["auction"]):
        return fechas[0]
    return None


def extraer(texto: str, ref: date) -> tuple[set[date], set[date]]:
    """(fechas de SUBASTA en filas con plazo de 10/20/30 años, todas las fechas del documento).

    Solo cuenta la columna de subasta: una fecha de anuncio o liquidación en la misma fila no prueba nada."""
    con_plazo, todas = set(), set()
    columnas = None
    for linea in texto.splitlines():
        cab = _encabezado(linea)
        if cab:
            columnas = cab
        f = fechas_linea(linea, ref)
        todas.update(f)
        if f and PLAZO.search(linea) and (d := fecha_subasta(f, columnas)) is not None:
            con_plazo.add(d)
    return con_plazo, todas


def conocida(subasta: date, t5_cierre: datetime, docs: list[dict]) -> tuple[bool, bool]:
    """(figura con su plazo en un PDF capturado antes del cierre de T−5, figura suelta en alguno así)."""
    previos = [d for d in docs if d["capturado"] <= t5_cierre]
    return (any(subasta in d["con_plazo"] for d in previos), any(subasta in d["todas"] for d in previos))


def primeras_por_contenido(caps: list[dict]) -> list[dict]:
    """Una entrada por contenido (digest) con su captura MÁS TEMPRANA entre todas las direcciones y prefijos."""
    mejor: dict[str, dict] = {}
    for c in caps:
        if c["digest"] not in mejor or c["timestamp"] < mejor[c["digest"]]["timestamp"]:
            mejor[c["digest"]] = c
    return sorted(mejor.values(), key=lambda c: c["timestamp"])


def recolectar() -> list[dict]:
    todas = []
    for pref in PREFIJOS:
        try:
            caps = capturas(pref)
        except Exception as e:  # noqa: BLE001
            print(f"CDX {pref}: {e}", flush=True)
            continue
        print(f"CDX {pref}: {len(caps)} versiones", flush=True)
        todas.extend(caps)
    docs = []
    for c in primeras_por_contenido(todas):
        try:
            txt = texto_pdf(_get(f"https://web.archive.org/web/{c['timestamp']}id_/{c['original']}"))
        except Exception as e:  # noqa: BLE001 - un PDF roto no detiene el estudio; se registra
            print(f"PDF {c['original']} {c['timestamp']}: {e}", flush=True)
            continue
        cap = datetime.strptime(c["timestamp"], "%Y%m%d%H%M%S").replace(tzinfo=UTC)
        cp, td = extraer(txt, cap.date())
        docs.append({**c, "capturado": cap, "con_plazo": cp, "todas": td})
        time.sleep(1)
    return docs


def marcas_conocidas(ses: list[date], subastas: list[date], estado: dict[date, bool]) -> pd.DataFrame:
    """Días T−4..T de subastas conocidas (evento) y de las no conocidas (fuera de ambos grupos)."""
    idx = {d: i for i, d in enumerate(ses)}
    ev, fuera = set(), set()
    for s in subastas:
        i = idx.get(s)
        if i is None:
            continue
        dias = ses[max(0, i - lab50.ANTES + 1): i + 1]
        (ev if estado.get(s) else fuera).update(dias)
    fuera -= ev
    return pd.DataFrame({"evento": [d in ev for d in ses], "fuera": [d in fuera for d in ses]}, index=ses)


def tramos_corto(c: pd.Series, ses: list[date], subastas: list[date], estado: dict[date, bool]) -> pd.Series:
    """Neto por operación (corto TLT de cierre T−5 a cierre T, menos ida y vuelta); ventanas solapadas se unen."""
    idx = {d: i for i, d in enumerate(ses)}
    ventanas = sorted((ses[idx[s] - lab50.ANTES], s) for s in subastas if estado.get(s) and idx.get(s, 0) >= lab50.ANTES)
    unidas: list[list[date]] = []
    for a, b in ventanas:
        if unidas and a <= unidas[-1][1]:
            unidas[-1][1] = max(unidas[-1][1], b)
        else:
            unidas.append([a, b])
    out = {}
    for a, b in unidas:
        if a in c.index and b in c.index:
            out[b] = (1 - c[b] / c[a]) - lab39.costo("TLT")
    return pd.Series(out, dtype=float)


def _tramo(s: pd.Series, rango: tuple[str, str]) -> pd.Series:
    return s[(s.index >= date.fromisoformat(rango[0])) & (s.index < date.fromisoformat(rango[1]))]


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    subastas = [s for s in lab50.descargar() if date(2016, 1, 1) <= s < date(2025, 1, 1)]
    docs = recolectar()
    ses = sesiones()
    idx = {d: i for i, d in enumerate(ses)}
    ny = ZoneInfo("America/New_York")
    estado, suelta = {}, {}
    for s in subastas:
        i = idx.get(s)
        if i is None or i < lab50.ANTES:
            continue
        t5 = datetime.combine(ses[i - lab50.ANTES], datetime.min.time()).replace(hour=16, tzinfo=ny)
        estado[s], suelta[s] = conocida(s, t5, docs)
    CALENDARIOS.parent.mkdir(exist_ok=True)
    CALENDARIOS.write_text(json.dumps({
        "fuente": "Wayback Machine (CDX), PDF Tentative Auction Schedule del Tesoro",
        "documentos": [{"original": d["original"], "primera_captura": d["timestamp"], "fechas_con_plazo": len(d["con_plazo"])}
                       for d in docs],
        "subastas": {str(s): {"conocida_t5": estado[s], "fecha_suelta_t5": suelta[s]} for s in sorted(estado)}},
        indent=1), encoding="utf-8")

    cc = {}
    for f in sorted(Path(carpeta).glob("*_15m_sip_*.parquet")):
        b = pd.read_parquet(f, columns=["symbol", "timestamp", "close"])
        if b.symbol.iloc[0] == "TLT":
            cc["TLT"] = cierres(b)
    c = cc["TLT"].sort_index()
    r = c.pct_change().dropna()
    m = marcas_conocidas(ses, subastas, estado).reindex(r.index).fillna(False).astype(bool)
    neto = tramos_corto(c, ses, subastas, estado)

    def cob(rango):
        sel = [s for s in estado if rango[0] <= str(s) < rango[1]]
        return (sum(estado[s] for s in sel) / len(sel) if sel else 0.0, sum(suelta[s] for s in sel) / len(sel) if sel else 0.0,
                len(sel))

    texto = ["# LAB-SUB1 · resultados", "",
             "Generado por `herramientas/labsub1.py` con el protocolo de `investigacion/LAB_SUB1.md` (fusionado antes de la corrida).",
             (f"{len(docs)} versiones de PDF de calendario tentativo halladas en la Wayback Machine. "
             f"{len(estado)} subastas a 10, 20 y 30 años en 2016–2024."), "",
             "## Cobertura (¿había prueba pública a T−5?)", "",
             "| tramo | subastas | conocidas a T−5 (con plazo) | fecha suelta a T−5 |", "|---|---:|---:|---:|"]
    for nombre, rango in (("2016–21", DISENO), ("2022–24", JUICIO)):
        p, q, n = cob(rango)
        texto.append(f"| {nombre} | {n} | {100 * p:.0f} % | {100 * q:.0f} % |")
    texto += ["", "## Prueba (TLT, días T−4..T de subastas conocidas frente al resto; no conocidas fuera)", "",
              "| tramo | días evento | evento (pb/día) | resto (pb/día) | diferencia (pb/día) | p |", "|---|---:|---:|---:|---:|---:|"]
    res = {}
    for nombre, rango in (("2016–21", DISENO), ("2022–24", JUICIO)):
        rr = _tramo(r, rango)
        mm = m.reindex(rr.index)
        sel = ~mm.fuera
        if mm.evento[sel].sum() < 10:
            texto.append(f"| {nombre} | {int(mm.evento[sel].sum())} | – | – | – | – |")
            res[nombre] = None
            continue
        x = probar(rr[sel], mm.evento[sel], -1)
        res[nombre] = x
        texto.append(f"| {nombre} | {x['n']} | {x['evento_pb']:+.2f} | {x['resto_pb']:+.2f} | {x['dif_pb']:+.2f} | {x['p']:.3f} |")
    texto += ["", "Secundario (no decide): corto de TLT de cierre T−5 a cierre T, neto de ida y vuelta, por tramo unido.", ""]
    for nombre, rango in (("2016–21", DISENO), ("2022–24", JUICIO)):
        t = _tramo(neto, rango)
        if len(t):
            texto.append(f"- {nombre}: {len(t)} tramos, media {1e4 * t.mean():+.1f} pb, gana {100 * (t > 0).mean():.0f} %.")
    cobertura = cob(JUICIO)[0]
    j, d = res.get("2022–24"), res.get("2016–21")
    pasa = bool(j and d and j["p"] < 0.05 and j["dif_pb"] > 0 and d["dif_pb"] > 0)
    if cobertura < COBERTURA_MIN:
        dictamen = (f"**Sin datos suficientes** (cobertura 2022–24 {100 * cobertura:.0f} % < 80 %). Sin cambios: "
                    "subastas sigue en 1.500 USD.")
    elif pasa:
        dictamen = "**PASA**: la entrada a T−5 se podía hacer con información pública. Subastas vuelve a 3.000 USD y el vivo debe leer el calendario tentativo."
    else:
        dictamen = "**NO PASA** con cobertura suficiente: la señal de subastas queda debilitada (1.500 USD; proponer retirarla en enero)."
    texto += ["", "## Dictamen", "", dictamen, ""]
    RESULTADOS.write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main(sys.argv[1])
