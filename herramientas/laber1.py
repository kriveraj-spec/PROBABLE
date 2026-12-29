"""LAB-ER1: ¿suben las acciones en las cinco sesiones previas a su reporte de ganancias? (investigacion/LAB_ER1.md)

Uso: uv run python -m herramientas.laber1 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import lab39, lab76, lab81, lab83
from herramientas.lab27 import CIK
from herramientas.labnv1 import horas_ny
from herramientas.labok1 import avisos, cierre, empresas

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "calibraciones" / "laber1.json"
INFORME = RAIZ / "investigacion" / "LAB_ER1_resultados.md"
ENTRA, SALE, SEPARACION, MIN_CASOS = 6, 1, 30, 5000
TODO = (date(2016, 7, 1), date(2024, 12, 31))
TRAMOS = {"todo": TODO, "2016–21": (TODO[0], date(2021, 12, 31)), "2022–24": (date(2022, 1, 1), TODO[1])}


def reportes(a: pd.DataFrame, horas: pd.Series, e: pd.DataFrame, ses: list[date]) -> pd.DataFrame:
    """Empresa, sesión `i` que primero cierra después de cada reporte, y si la fecha era previsible (un año después de otro)."""
    desde, s = dict(zip(e.simbolo, e.desde, strict=True)), np.array(ses, dtype="datetime64[D]")
    por: dict[str, set] = {}
    for sim, h, items in zip(a.simbolo, horas, a["items"], strict=True):
        if "2.02" not in {x.strip() for x in (items or "").split(",")}:
            continue
        i = int(np.searchsorted(s, np.datetime64(h.date())))
        if i < len(ses) and ses[i] == h.date() and h.time() >= cierre(ses[i]):
            i += 1
        if i < len(ses):
            por.setdefault(sim, set()).add((i, h.date()))
    filas = []
    for sim, x in por.items():
        limpio: list[tuple[int, date]] = []
        for i, d in sorted(x):
            if not limpio or i - limpio[-1][0] >= SEPARACION:
                limpio.append((i, d))
        filas += [(sim, i, any(abs((d - timedelta(days=364) - q).days) <= 7 for _, q in limpio)) for i, d in limpio
                  if i >= ENTRA and ses[i - ENTRA] >= desde[sim]]
    return pd.DataFrame(filas, columns=["simbolo", "i", "previsible"])


def medir(ev: pd.DataFrame, c: pd.DataFrame, miembros: pd.DataFrame) -> pd.DataFrame:
    """Exceso sobre el promedio de las empresas que ya eran del índice, del cierre −6 al cierre −1."""
    cols, C, M, ses = {s: j for j, s in enumerate(c.columns)}, c.to_numpy(float), miembros.to_numpy(bool), list(c.index)
    filas, medias = [], {}
    for f in ev.itertuples():
        j, d0, d1 = cols.get(f.simbolo), f.i - ENTRA, f.i - SALE
        if j is None:
            continue
        if f.i not in medias:
            medias[f.i] = float(np.nanmean(np.where(M[d0], C[d1] / C[d0] - 1, np.nan)))
        r = C[d1, j] / C[d0, j] - 1 - medias[f.i]
        if np.isfinite(r):
            filas.append((f.simbolo, ses[d0], ses[d1], r, lab39.costo(f.simbolo) + lab39.costo("SPY"), f.previsible))
    return pd.DataFrame(filas, columns=["simbolo", "entrada", "salida", "exceso", "costo", "previsible"])


def resumen(t: pd.DataFrame, tramo: tuple[date, date] = TODO) -> dict:
    x = t.loc[(t.entrada >= tramo[0]) & (t.salida <= tramo[1])]
    if x.empty:
        return {"casos": 0, "bruto_pb": 0.0, "neto_pb": 0.0, "acierto_pct": 0.0, "p": 1.0}
    neto = x.exceso - x.costo
    return {"casos": len(x), "bruto_pb": round(1e4 * float(x.exceso.mean()), 1), "neto_pb": round(1e4 * float(neto.mean()), 1),
            "acierto_pct": round(100 * float((x.exceso > 0).mean()), 1), "p": round(lab76.permutacion(list(x.entrada), neto.to_numpy()), 5)}


def estudio(t: pd.DataFrame) -> dict:
    r = {k: resumen(t, v) for k, v in TRAMOS.items()}
    r["previsibles"] = resumen(t.loc[t.previsible])
    pasa = r["todo"]["casos"] >= MIN_CASOS and r["todo"]["p"] < 0.05 and all(x["neto_pb"] > 0 for x in r.values())
    return {"tablas": r, "pasa": bool(pasa)}


def texto(r: dict) -> str:
    L = ["# LAB-ER1 · resultados", "", "Generado por `herramientas/laber1.py`. Del cierre de la sesión −6 al de la −1, contra el promedio de las empresas del índice.", "",
         f"{r['empresas']} empresas que LAB-51 no miró.", "", "| Tramo | Casos | pb brutos | pb netos | Acierto | p |", "|---|---:|---:|---:|---:|---:|"]
    L += [f"| {k} | {x['casos']} | {x['bruto_pb']:+.1f} | {x['neto_pb']:+.1f} | {x['acierto_pct']:.1f} % | {x['p']:.4f} |" for k, x in r["tablas"].items()]
    return "\n".join([*L, "", f"**{'Pasa' if r['pasa'] else 'No pasa'}.**", ""])


def main(carpeta: str) -> None:
    import requests
    sys.stdout.reconfigure(encoding="utf-8")
    d = Path(carpeta)
    q = requests.get(lab83.LISTA, params={"action": "parse", "page": "List of S&P 500 companies", "prop": "wikitext", "format": "json",
                                          "formatversion": 2}, headers={"User-Agent": lab83.AGENTE}, timeout=60)
    q.raise_for_status()
    e = empresas(q.json()["parse"]["wikitext"])
    if len(e) < 400:
        raise SystemExit("La lista de empresas cambió de formato: no se juzga con una lista rota.")
    nuevas = e.loc[~e.simbolo.isin(CIK) & ~e.cik.isin(CIK.values())]
    a = avisos(d, nuevas)
    horas, _ = horas_ny(a.acepta)
    _, c, _ = lab81.matrices(lab81.precios(d, sorted(e.simbolo)))
    e = e.loc[e.simbolo.isin(c.columns)]
    c = c[list(e.simbolo)]
    dias = np.array(c.index, dtype="datetime64[D]")
    miembros = pd.DataFrame(dias[:, None] >= e.desde.to_numpy(dtype="datetime64[D]")[None, :], index=c.index, columns=c.columns)
    si = a.simbolo.isin(c.columns)
    t = medir(reportes(a[si], horas[si], e, list(c.index)), c, miembros)
    r = estudio(t) | {"empresas": int(t.simbolo.nunique())}
    SALIDA.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    INFORME.write_text(texto(r), encoding="utf-8")
    print(texto(r))


if __name__ == "__main__":
    main(sys.argv[1])
