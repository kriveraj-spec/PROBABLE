"""Capa de noticias (LAB-47, protocolo en investigacion/LAB47.md). Tres pasos, todos sin gasto:

  recolectar   (nube, en cada corrida intradía) titulares gratuitos: noticias de Alpaca (con las claves paper ya
               guardadas) y comunicados de la Fed (RSS). Guarda salidas/titulares.jsonl con la hora de publicación y
               la hora en que se vieron.
  pendientes   (sesión programada de Claude) muestra los titulares aún sin leer.
  rasgos       (sesión programada de Claude) registra la lectura de Claude como rasgos simples y mecánicos:
               {"id", "activo", "signo" 1|-1|0, "intensidad" 1–3, "tipo"} → salidas/rasgos_noticias.jsonl con
               `leido_en`. Claude no ve precios futuros: solo cuenta lo leído antes de cada decisión.

La regla congelada `noticias_v1` (competidor de la liga LAB-42) convierte esos rasgos en sube/baja/paso.

  uv run python -m herramientas.noticias recolectar
  uv run python -m herramientas.noticias pendientes TITULARES.jsonl RASGOS.jsonl
  uv run python -m herramientas.noticias rasgos LECTURA.json TITULARES.jsonl RASGOS.jsonl"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.parse
import urllib.request
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path

import pandas as pd

from probable import intradia

RAIZ = Path(__file__).resolve().parents[1]
TITULARES = RAIZ / "salidas" / "titulares.jsonl"
RASGOS = RAIZ / "salidas" / "rasgos_noticias.jsonl"
ACTIVOS = ("SPY", "QQQ", "IWM", "DIA", "XLE", "XLF", "XLK", "XLV", "TLT", "GLD", "CPER", "FCX", "SCCO", "NVDA",
           "AAPL", "MSFT")
INDICES = ("SPY", "QQQ", "IWM", "DIA")
TIPOS = ("resultados", "guia", "fed", "macro", "regulacion", "producto", "fusion", "legal", "mineria", "geopolitica",
         "analista", "otro")
FED_RSS = "https://www.federalreserve.gov/feeds/press_all.xml"
ALPACA_NEWS = "https://data.alpaca.markets/v1beta1/news"
# Regla congelada noticias-v1: suma de signo × intensidad de los rasgos del activo (los de «mercado» cuentan para
# los 4 índices) publicados en las 18 h previas al cierre de la vela de decisión y LEÍDOS antes de ese cierre.
VENTANA, UMBRAL = pd.Timedelta(hours=18), 2


def _get(url: str, cabeceras: dict | None = None) -> bytes:
    pedido = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (investigacion PROBABLE)", **(cabeceras or {})})
    with urllib.request.urlopen(pedido, timeout=30) as r:
        return r.read()


def _leer(ruta: Path) -> list[dict]:
    return [json.loads(x) for x in ruta.read_text(encoding="utf-8").splitlines() if x.strip()] if ruta.exists() else []


def de_alpaca(crudo: dict, visto: str) -> list[dict]:
    out = []
    for n in crudo.get("news", []):
        out.append({"id": f"alpaca-{n['id']}", "fuente": str(n.get("source") or "alpaca"), "titular": str(n.get("headline", ""))[:300],
                    "resumen": re.sub(r"\s+", " ", str(n.get("summary") or ""))[:400],
                    "simbolos": [s for s in n.get("symbols", []) if s in ACTIVOS], "publicado": n["created_at"],
                    "url": n.get("url"), "visto_en": visto})
    return out


def de_fed(crudo: str, visto: str) -> list[dict]:
    out = []
    for item in re.findall(r"<item>(.*?)</item>", crudo, re.DOTALL):
        def campo(k: str, x: str = item) -> str:
            m = re.search(rf"<{k}>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</{k}>", x, re.DOTALL)
            return m.group(1).strip() if m else ""
        enlace, fecha = campo("link"), campo("pubDate")
        if not enlace or not fecha:
            continue
        out.append({"id": "fed-" + enlace.rsplit("/", 1)[-1], "fuente": "federalreserve.gov", "titular": campo("title")[:300],
                    "resumen": re.sub(r"<[^>]+>|\s+", " ", campo("description"))[:400], "simbolos": [],
                    "publicado": parsedate_to_datetime(fecha).astimezone(UTC).isoformat(), "url": enlace, "visto_en": visto})
    return out


def recolectar(ruta: Path = TITULARES, ahora: datetime | None = None) -> int:
    ahora = ahora or datetime.now(UTC)
    visto = ahora.isoformat()
    previos = _leer(ruta)
    ids = {x["id"] for x in previos}
    nuevos: list[dict] = []
    clave, secreto = os.environ.get("ALPACA_API_KEY"), os.environ.get("ALPACA_SECRET_KEY")
    if clave and secreto:
        desde = max([x["publicado"] for x in previos if x["id"].startswith("alpaca-")],
                    default=(ahora - timedelta(days=2)).isoformat())
        q = urllib.parse.urlencode({"symbols": ",".join(ACTIVOS), "start": pd.Timestamp(desde).strftime("%Y-%m-%dT%H:%M:%SZ"),
                                    "limit": 50, "sort": "asc"})
        try:
            nuevos += de_alpaca(json.loads(_get(f"{ALPACA_NEWS}?{q}", {"APCA-API-KEY-ID": clave, "APCA-API-SECRET-KEY": secreto})), visto)
        except OSError as e:
            print(f"Alpaca noticias: {e}")
    try:
        nuevos += de_fed(_get(FED_RSS).decode("utf-8", "replace"), visto)
    except OSError as e:
        print(f"Fed RSS: {e}")
    nuevos = [x for x in nuevos if x["id"] not in ids and not ids.add(x["id"])]
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("a", encoding="utf-8") as h:
        for x in nuevos:
            h.write(json.dumps(x, ensure_ascii=False) + "\n")
    return len(nuevos)


def pendientes(titulares: list[dict], rasgos: list[dict], ahora: pd.Timestamp, horas: int = 24) -> list[dict]:
    leidos = {r["id"] for r in rasgos}
    corte = ahora - pd.Timedelta(hours=horas)
    return [x for x in titulares if x["id"] not in leidos and pd.Timestamp(x["publicado"]) >= corte]


def registrar(lectura: list[dict], titulares: list[dict], salida: Path, ahora: pd.Timestamp) -> tuple[int, list[str]]:
    """Valida y guarda la lectura de Claude. Un titular se lee una sola vez; varios rasgos por titular están permitidos
    (uno por activo afectado)."""
    por_id = {x["id"]: x for x in titulares}
    ya = {(r["id"], r["activo"]) for r in _leer(salida)}
    nuevos, rech = [], []
    for r in lectura:
        t = por_id.get(r.get("id"))
        activo = str(r.get("activo", ""))
        ok = (t is not None and (activo in ACTIVOS or activo == "mercado") and r.get("signo") in (1, -1, 0)
              and r.get("intensidad") in (1, 2, 3) and r.get("tipo") in TIPOS and (r["id"], activo) not in ya
              and pd.Timestamp(t["publicado"]) <= ahora)
        if not ok:
            rech.append(f"{r.get('id')} / {activo}: titular desconocido, campos inválidos o repetido")
            continue
        nuevos.append({"id": r["id"], "activo": activo, "signo": r["signo"], "intensidad": r["intensidad"], "tipo": r["tipo"],
                       "publicado": t["publicado"], "leido_en": ahora.isoformat(), "autor": "claude",
                       "nota": str(r.get("nota", ""))[:200]})
        ya.add((r["id"], activo))
    salida.parent.mkdir(parents=True, exist_ok=True)
    with salida.open("a", encoding="utf-8") as h:
        for n in nuevos:
            h.write(json.dumps(n, ensure_ascii=False) + "\n")
    return len(nuevos), rech


def noticias_v1(t: pd.DataFrame, rasgos: list[dict]) -> pd.Series:
    """Regla congelada (LAB-47): para cada decisión (cierre de la vela D), puntaje = Σ signo × intensidad de los rasgos
    del activo publicados en (D − 18 h, D] y leídos a más tardar en D. Apuesta el signo si |puntaje| ≥ 2; si no, pasa."""
    out = pd.Series(0.0, index=t.index)
    if not rasgos or t.empty:
        return out
    r = pd.DataFrame(rasgos)
    r["publicado"] = pd.to_datetime(r.publicado, utc=True)
    r["leido_en"] = pd.to_datetime(r.leido_en, utc=True)
    r["v"] = r.signo.astype(float) * r.intensidad.astype(float)
    for k, (a, i) in enumerate(zip(t.activo, t.inicio)):
        d = pd.Timestamp(i).tz_convert(UTC) + intradia.VELA
        sel = r.loc[((r.activo == a) | ((r.activo == "mercado") & (a in INDICES)))
                    & (r.publicado > d - VENTANA) & (r.publicado <= d) & (r.leido_en <= d)]
        p = sel.v.sum()
        if abs(p) >= UMBRAL:
            out.iloc[k] = 1.0 if p > 0 else -1.0
    return out


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ahora = pd.Timestamp(datetime.now(UTC))
    if sys.argv[1] == "recolectar":
        print(f"Titulares nuevos: {recolectar()}")
    elif sys.argv[1] == "pendientes":
        for x in pendientes(_leer(Path(sys.argv[2])), _leer(Path(sys.argv[3])), ahora):
            print(json.dumps({k: x[k] for k in ("id", "fuente", "publicado", "simbolos", "titular", "resumen")}, ensure_ascii=False))
    else:
        n, rech = registrar(json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")), _leer(Path(sys.argv[3])),
                            Path(sys.argv[4]), ahora)
        print(f"Registrados {n} rasgos." + "".join(f"\n  rechazado: {x}" for x in rech))


if __name__ == "__main__":
    main()
