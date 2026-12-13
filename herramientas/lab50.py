"""LAB-50: subastas del Tesoro y precio de los bonos largos (protocolo en investigacion/LAB50.md).
Uso: uv run python -m herramientas.lab50 CARPETA_PARQUETS_SIP"""

from __future__ import annotations

import json
import sys
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

import pandas as pd

from herramientas.lab45 import FIN, INICIO, cierres, holm, probar, sesiones

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB50_resultados.md"
FECHAS = RAIZ / "calibraciones" / "subastas_tesoro.json"
API = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query"
PLAZOS = ("10-Year", "20-Year", "30-Year")
ANTES, DESPUES = 5, 3  # días de bolsa: 5 rendimientos que terminan el día de la subasta; 3 siguientes
HIPOTESIS = {"antes": (-1, f"los {ANTES} días que terminan en la subasta (cierre del día de la subasta incluido)"),
             "despues": (1, f"los {DESPUES} días siguientes a la subasta")}


def descargar() -> list[date]:
    q = urllib.parse.urlencode({"fields": "auction_date,original_security_term,security_type",
                                "filter": "auction_date:gte:2015-11-01,auction_date:lte:2025-01-31",
                                "page[size]": 10000, "sort": "auction_date"}, safe=":,[]")
    pedido = urllib.request.Request(f"{API}?{q}", headers={"User-Agent": "Mozilla/5.0 (investigacion PROBABLE)"})
    with urllib.request.urlopen(pedido, timeout=60) as r:
        filas = json.loads(r.read())["data"]
    return filtrar(filas)


def filtrar(filas: list[dict]) -> list[date]:
    """Subastas de notas y bonos a 10, 20 y 30 años (incluidas las reaperturas: el plazo original lo dice)."""
    return sorted({date.fromisoformat(f["auction_date"]) for f in filas
                   if any(str(f.get("original_security_term", "")).startswith(p) for p in PLAZOS)
                   and f.get("security_type") in ("Note", "Bond")})


def marcas(ses: list[date], subastas: list[date]) -> pd.DataFrame:
    idx = {d: i for i, d in enumerate(ses)}
    antes, despues = set(), set()
    for s in subastas:
        i = idx.get(s)
        if i is None:
            continue
        antes.update(ses[max(0, i - ANTES + 1): i + 1])
        despues.update(ses[i + 1: i + 1 + DESPUES])
    return pd.DataFrame({"antes": [d in antes for d in ses], "despues": [d in despues for d in ses]}, index=ses)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    subastas = descargar()
    FECHAS.parent.mkdir(exist_ok=True)
    FECHAS.write_text(json.dumps({"fuente": API, "plazos": PLAZOS, "fechas": [str(d) for d in subastas]}, indent=1),
                      encoding="utf-8")
    if len(subastas) < 250:
        raise SystemExit(f"Solo {len(subastas)} subastas: no se corre (protocolo).")
    cc = {}
    for f in sorted(Path(sys.argv[1]).glob("*_15m_sip_*.parquet")):
        b = pd.read_parquet(f, columns=["symbol", "timestamp", "close"])
        if b.symbol.iloc[0] in ("TLT", "SPY"):
            cc[b.symbol.iloc[0]] = cierres(b)
    r_all = pd.DataFrame(cc).sort_index().pct_change()
    m = marcas(sesiones(), subastas)
    texto = ["# LAB-50 · resultados", "",
             "Generado por `herramientas/lab50.py` con el protocolo de `investigacion/LAB50.md` (fusionado antes de la corrida).",
             f"{len(subastas)} subastas a 10, 20 y 30 años (fiscaldata.treasury.gov), 2016–2024. Holm sobre las 2 hipótesis de TLT.", "",
             "| activo | ventana | días | media ventana (pb) | resto (pb) | diferencia esperada (pb) | sube | p | ¿pasa? | 2016–19 | 2020–21 | 2022–24 |",
             "|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|"]
    bloques = (("2016-01-01", "2020-01-01"), ("2020-01-01", "2022-01-01"), ("2022-01-01", "2025-01-01"))
    for activo in ("TLT", "SPY"):
        r = r_all[activo]
        r = r[(r.index >= date.fromisoformat(INICIO)) & (r.index < date.fromisoformat(FIN))].dropna()
        mm = m.reindex(r.index).fillna(False).astype(bool)
        res = {h: probar(r, mm[h], s) for h, (s, _) in HIPOTESIS.items()}
        pasa = holm({h: x["p"] for h, x in res.items()}) if activo == "TLT" else {h: False for h in res}
        for h, x in res.items():
            por = []
            for i, f in bloques:
                sel = (r.index >= date.fromisoformat(i)) & (r.index < date.fromisoformat(f))
                rb, mb = r[sel], mm.loc[sel, h]
                por.append(f"{1e4 * HIPOTESIS[h][0] * (rb[mb].mean() - rb[~mb].mean()):+.1f}")
            texto.append(f"| {activo} | {HIPOTESIS[h][1]} | {x['n']} | {x['evento_pb']:+.1f} | {x['resto_pb']:+.1f} | "
                         f"{x['dif_pb']:+.1f} | {x['sube_%']:.0f} % | {x['p']:.4f} | "
                         f"{('sí' if pasa[h] else 'no') if activo == 'TLT' else 'descriptivo'} | {' | '.join(por)} |")
    texto += ["", "Diferencia esperada positiva = el bono baja antes y sube después, como predice la hipótesis. SPY es solo descriptivo.", ""]
    RESULTADOS.write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
