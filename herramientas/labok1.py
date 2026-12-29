"""LAB-OK1: después de cada clase de aviso oficial de una empresa (formulario 8-K), ¿el precio sigue? (investigacion/LAB_OK1.md)

Uso: uv run python -m herramientas.labok1 CARPETA_DATOS"""

from __future__ import annotations

import json
import re
import sys
from datetime import date, time
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import lab39, lab76, lab81, lab83
from herramientas.labnv1 import edgar, horas_ny

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "calibraciones" / "labok1.json"
INFORME = RAIZ / "investigacion" / "LAB_OK1_resultados.md"
CLASES = {"1.01": "firma un acuerdo importante", "1.02": "termina un acuerdo importante", "2.01": "completa una compra o venta",
          "2.03": "toma deuda", "2.05": "recorta o cierra algo", "2.06": "rebaja lo que valen sus activos", "5.02": "cambian directivos",
          "5.03": "cambia sus estatutos", "7.01": "aviso a inversores", "8.01": "otro hecho que quiso contar"}
MODOS = {"seguir": "ir con la reacción del primer día"}
PLAZOS = (5,)
ELEGIR, VERIFICAR = (date(2016, 7, 1), date(2021, 12, 31)), (date(2022, 1, 1), date(2024, 12, 31))
MIN_ELEGIR, MIN_VERIFICAR = 300, 100
CIERRE = time(16, 0)


def cierre(d: date) -> time:
    """Hora de cierre de la NYSE en una sesión: 13:00 el 3 de julio, el 24 de diciembre y el viernes tras Acción de Gracias."""
    corto = (d.month, d.day) in ((7, 3), (12, 24)) or (d.month == 11 and d.weekday() == 4 and 23 <= d.day <= 29)
    return time(13, 0) if corto else CIERRE


def empresas(wikitexto: str) -> pd.DataFrame:
    """Símbolo, fecha en que entró al índice y número de la SEC de cada empresa de la lista."""
    filas = []
    for fila in re.split(r"\n\|-", wikitexto):
        s = re.search(r"\{\{\s*(?:nyse|nasdaq|cboe)[A-Za-z ]*\|\s*([A-Z.]+)\s*\}\}", fila, re.IGNORECASE)
        k, d = re.search(r"\b(\d{10})\b", fila), re.search(r"\b(\d{4}-\d{2}-\d{2})\b", fila)
        if s and k and d:
            filas.append({"simbolo": s.group(1), "cik": int(k.group(1)), "desde": date.fromisoformat(d.group(1))})
    return pd.DataFrame(filas).drop_duplicates("simbolo").drop_duplicates("cik").reset_index(drop=True)


def avisos(carpeta: Path, e: pd.DataFrame) -> pd.DataFrame:
    """Los 8-K de cada empresa hasta 2024: simbolo, acepta, items."""
    destino = carpeta / "labok1_8k.parquet"
    if destino.exists():
        return pd.read_parquet(destino)
    partes, sin = [], 0
    for f in e.itertuples():
        try:
            d = edgar(f"CIK{f.cik:010d}.json")
            bloques = [d["filings"]["recent"]] + [edgar(x["name"]) for x in d["filings"].get("files", [])
                                                  if x["filingTo"] >= "2016-06-01" and x["filingFrom"] < "2025-01-01"]
        except OSError as err:
            sin += 1
            print(f"{f.simbolo}: sin documentos ({err})", flush=True)
            continue
        for b in bloques:
            x = pd.DataFrame({"acepta": b["acceptanceDateTime"], "forma": b["form"], "items": b["items"]})
            partes.append(x.loc[x.forma == "8-K", ["acepta", "items"]].assign(simbolo=f.simbolo))
    if sin > 0.05 * len(e):
        raise SystemExit(f"Faltan los documentos de {sin} de {len(e)} empresas: no se juzga con la lista rota.")
    x = pd.concat(partes, ignore_index=True)
    x = x.loc[(x.acepta >= "2016-06-01") & (x.acepta < "2025-01-01")]
    carpeta.mkdir(parents=True, exist_ok=True)
    x.to_parquet(destino, index=False)
    return x


def eventos(a: pd.DataFrame, horas: pd.Series, e: pd.DataFrame, ses: list[date]) -> pd.DataFrame:
    """Una fila por empresa, sesión de la primera reacción y clase. Fuera los que traen resultados del trimestre (2.02) y lo
    anterior a que la empresa entrara al índice."""
    desde = dict(zip(e.simbolo, e.desde, strict=True))
    s = np.array(ses, dtype="datetime64[D]")
    filas, resultados = set(), set()
    for sim, h, items in zip(a.simbolo, horas, a["items"], strict=True):
        i = int(np.searchsorted(s, np.datetime64(h.date())))
        if i < len(ses) and ses[i] == h.date() and h.time() >= cierre(ses[i]):
            i += 1
        if i >= len(ses) or h.date() < desde[sim]:
            continue
        clases = {x.strip() for x in (items or "").split(",")}
        if "2.02" in clases:
            resultados.add((sim, i))
        else:
            filas |= {(sim, i, k) for k in clases if k in CLASES}
    filas = {f for f in filas if not any((f[0], f[1] + j) in resultados for j in (-1, 0, 1))}
    return pd.DataFrame(sorted(filas), columns=["simbolo", "i", "clase"])


def medir(ev: pd.DataFrame, o: pd.DataFrame, c: pd.DataFrame, miembros: pd.DataFrame, plazo: int) -> pd.DataFrame:
    """Exceso sobre el promedio de las empresas que ya eran del índice, de la apertura siguiente a la reacción al cierre `plazo`."""
    cols = {s: j for j, s in enumerate(c.columns)}
    O, C, M = o.to_numpy(float), c.to_numpy(float), miembros.to_numpy(bool)
    ses, filas, medias = list(c.index), [], {}
    for f in ev.itertuples():
        d0, d1, j = f.i + 1, f.i + plazo, cols.get(f.simbolo)
        if j is None or f.i < 1 or d1 >= len(ses):
            continue
        if f.i not in medias:
            with np.errstate(invalid="ignore"):
                medias[f.i] = [float(np.nanmean(np.where(M[f.i], x, np.nan))) for x in (C[f.i] / C[f.i - 1] - 1, C[d1] / O[d0] - 1)]
        r1, r = C[f.i, j] / C[f.i - 1, j] - 1 - medias[f.i][0], C[d1, j] / O[d0, j] - 1 - medias[f.i][1]
        if np.isfinite(r1) and np.isfinite(r):
            filas.append((f.simbolo, f.clase, ses[d0], ses[d1], r1, r, lab39.costo(f.simbolo) + lab39.costo("SPY")))
    return pd.DataFrame(filas, columns=["simbolo", "clase", "entrada", "salida", "reaccion", "exceso", "costo"])


def resumen(t: pd.DataFrame, clase: str, modo: str, tramo: tuple[date, date]) -> dict:
    """Solo operaciones que entran y salen dentro del tramo: elegir no puede usar ningún precio de la verificación."""
    x = t.loc[(t.clase == clase) & (t.entrada >= tramo[0]) & (t.salida <= tramo[1])]
    if x.empty:
        return {"casos": 0}
    signo = {"comprar": 1.0, "vender": -1.0}.get(modo, np.sign(x.reaccion))
    neto = signo * x.exceso - x.costo
    mes = neto.groupby([d.year * 12 + d.month for d in x.entrada]).sum()
    return {"casos": len(x), "bruto_pb": round(1e4 * float((signo * x.exceso).mean()), 1), "neto_pb": round(1e4 * float(neto.mean()), 1),
            "acierto_pct": round(100 * float((signo * x.exceso > 0).mean()), 1), "z": round(float(mes.sum() / np.sqrt((mes**2).sum())), 2),
            "p": round(lab76.permutacion(list(x.entrada), neto.to_numpy()), 5)}


def estudio(tablas: dict[int, pd.DataFrame]) -> dict:
    op = {(k, m, p): resumen(tablas[p], k, m, ELEGIR) for p in PLAZOS for k in CLASES for m in MODOS}
    op = {k: r for k, r in op.items() if r["casos"] >= MIN_ELEGIR}
    clase, modo, plazo = max(op, key=lambda k: op[k]["z"])
    v = resumen(tablas[plazo], clase, modo, VERIFICAR)
    return {"opciones": {f"{k}|{m}|{p}": r for (k, m, p), r in op.items()}, "elegida": [clase, modo, plazo],
            "elegir": op[clase, modo, plazo], "verificar": v,
            "pasa": bool(v["casos"] >= MIN_VERIFICAR and v["neto_pb"] > 0 and v["p"] < 0.05)}


def texto(r: dict) -> str:
    k, m, p = r["elegida"]
    v, mejores = r["verificar"], sorted(r["opciones"].items(), key=lambda x: -x[1]["z"])[:10]
    L = ["# LAB-OK1 · resultados", "", "Generado por `herramientas/labok1.py`. Netos de costos y contra el promedio de las empresas del índice.", "",
         f"{r['empresas']} empresas, {r['avisos']} avisos 8-K leídos, {len(r['opciones'])} opciones con {MIN_ELEGIR} casos o más.", "",
         "## Las opciones en 2016–21, de mejor a peor", "", "| Aviso | Qué hacer | Sesiones | Casos | pb netos | Acierto | z |", "|---|---|---:|---:|---:|---:|---:|"]
    for n, x in mejores:
        a, b, c = n.split("|")
        L.append(f"| {CLASES[a]} ({a}) | {MODOS[b]} | {c} | {x['casos']} | {x['neto_pb']:+.1f} | {x['acierto_pct']:.1f} % | {x['z']:+.2f} |")
    return "\n".join(L + [
        "", "## Verificación 2022–24, una vez", "", (f"{CLASES[k]} ({k}), {MODOS[m]}, {p} sesiones: {v['casos']} casos, " + (
            f"{v['neto_pb']:+.1f} pb netos ({v['bruto_pb']:+.1f} antes de costos), acierto {v['acierto_pct']:.1f} %, p {v['p']:.4f}."
            if v["casos"] else "nada que medir.")), "", f"**{'Pasa' if r['pasa'] else 'No pasa'}.**", ""])


def main(carpeta: str) -> None:
    import requests
    sys.stdout.reconfigure(encoding="utf-8")
    d = Path(carpeta)
    q = requests.get(lab83.LISTA, params={"action": "parse", "page": "List of S&P 500 companies", "prop": "wikitext", "format": "json",
                                          "formatversion": 2}, headers={"User-Agent": lab83.AGENTE}, timeout=60)
    q.raise_for_status()
    e = empresas(q.json()["parse"]["wikitext"])
    print(f"{len(e)} empresas", flush=True)
    if len(e) < 400:
        raise SystemExit("La lista de empresas cambió de formato: no se juzga con una lista rota.")
    a = avisos(d, e)
    horas, _ = horas_ny(a.acepta)
    o, c, _ = lab81.matrices(lab81.precios(d, sorted(e.simbolo)))
    e = e.loc[e.simbolo.isin(c.columns)]
    o, c = o[list(e.simbolo)], c[list(e.simbolo)]
    dias = np.array(c.index, dtype="datetime64[D]")
    miembros = pd.DataFrame(dias[:, None] >= e.desde.to_numpy(dtype="datetime64[D]")[None, :], index=c.index, columns=c.columns)
    si = a.simbolo.isin(c.columns)
    ev = eventos(a[si], horas[si], e, list(c.index))
    r = estudio({p: medir(ev, o, c, miembros, p) for p in PLAZOS})
    r |= {"empresas": len(e), "avisos": len(a)}
    SALIDA.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    INFORME.write_text(texto(r), encoding="utf-8")
    print(texto(r))


if __name__ == "__main__":
    main(sys.argv[1])
