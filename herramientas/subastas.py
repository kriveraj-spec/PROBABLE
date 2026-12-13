"""Subastas del Tesoro en vivo (LAB-50 → competidor `subastas-v1` de la liga). La nube guarda las subastas largas
anunciadas (fiscaldata.treasury.gov, gratis) con la hora en que se vieron; la regla congelada dice «TLT baja» en
las 5 sesiones que terminan en una subasta ya anunciada a la hora de decidir.
Uso: uv run python -m herramientas.subastas actualizar"""

from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from probable import intradia

RAIZ = Path(__file__).resolve().parents[1]
PROXIMAS = RAIZ / "salidas" / "subastas_proximas.jsonl"
BASE = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/"
# Dos fuentes: «upcoming_auctions» (a veces atrasada) y «auctions_query», que trae la subasta desde su anuncio.
FUENTES = ("upcoming_auctions", "auctions_query")
# Tercera fuente, en tiempo real: valores anunciados en TreasuryDirect.
TREASURYDIRECT = "https://www.treasurydirect.gov/TA_WS/securities/announced?format=json"
ANTES = 5
LARGAS = re.compile(r"^(9|10|19|20|29|30)-Year")  # nuevas y reaperturas («9-Year 10-Month») a 10, 20 y 30 años


def largas(filas: list[dict]) -> list[str]:
    return sorted({f["auction_date"] for f in filas
                   if LARGAS.match(str(f.get("security_term", ""))) and f.get("security_type") in ("Note", "Bond")})


def de_treasurydirect(filas: list[dict]) -> list[str]:
    return largas([{"auction_date": str(f.get("auctionDate", ""))[:10], "security_term": f.get("securityTerm", ""),
                    "security_type": f.get("securityType", f.get("type", ""))} for f in filas])


def actualizar(ruta: Path = PROXIMAS, ahora: datetime | None = None) -> int:
    ahora = ahora or datetime.now(UTC)
    # Solo subastas desde hoy, las más recientes primero (sin filtro, la API devuelve registros viejos).
    q = urllib.parse.urlencode({"fields": "auction_date,security_term,security_type", "page[size]": 200,
                                "filter": f"auction_date:gte:{ahora.date()}"}, safe=":,")
    fechas: set[str] = set()
    for fuente in FUENTES:
        pedido = urllib.request.Request(f"{BASE}{fuente}?{q}", headers={"User-Agent": "Mozilla/5.0 (investigacion PROBABLE)"})
        try:
            with urllib.request.urlopen(pedido, timeout=30) as r:
                fechas |= set(largas(json.loads(r.read())["data"]))
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
            print(f"fiscaldata {fuente}: {e}")
    try:
        pedido = urllib.request.Request(TREASURYDIRECT, headers={"User-Agent": "Mozilla/5.0 (investigacion PROBABLE)"})
        with urllib.request.urlopen(pedido, timeout=30) as r:
            fechas |= {f for f in de_treasurydirect(json.loads(r.read())) if f >= str(ahora.date())}
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, ValueError) as e:
        print(f"treasurydirect: {e}")
    vistas = {x["fecha"] for x in leer(ruta)}
    nuevas = [f for f in sorted(fechas) if f not in vistas]
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("a", encoding="utf-8") as h:
        for f in nuevas:
            h.write(json.dumps({"fecha": f, "visto_en": ahora.isoformat()}) + "\n")
    return len(nuevas)


def leer(ruta: Path = PROXIMAS) -> list[dict]:
    return [json.loads(x) for x in ruta.read_text(encoding="utf-8").splitlines() if x.strip()] if ruta.exists() else []


def subastas_v1(t: pd.DataFrame, proximas: list[dict]) -> pd.Series:
    """Regla congelada (LAB-50 H1): TLT −1 si la sesión de la decisión es una de las 5 que terminan en una subasta
    larga (sesiones hábiles de NY, con feriados) que ya estaba anunciada al cierre de la vela de decisión."""
    out = pd.Series(0.0, index=t.index)
    if not proximas or t.empty:
        return out
    from herramientas.lab45 import sesiones
    s = [str(d) for d in sesiones("2026-01-01", "2028-12-31")]
    pos = {d: i for i, d in enumerate(s)}
    sub = [(x["fecha"], pd.Timestamp(x["visto_en"])) for x in proximas if x["fecha"] in pos]
    for k, (a, i, fecha) in enumerate(zip(t.activo, t.inicio, t.fecha)):
        if a != "TLT" or fecha not in pos:
            continue
        decision = pd.Timestamp(i).tz_convert(UTC) + intradia.VELA
        if any(0 <= pos[f] - pos[fecha] < ANTES and visto <= decision for f, visto in sub):
            out.iloc[k] = -1.0
    return out


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Subastas largas nuevas anunciadas: {actualizar()}")


if __name__ == "__main__":
    main()
