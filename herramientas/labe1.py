"""LAB-E1 · robustez de la pista del informe de empleo fuera de muestra (2004–2015). Pre-registro:
investigacion/LAB-E1_preregistro.md. Corre en la nube: `.github/workflows/laboratorio.yml`, opción `labe1`.

    uv run python -m herramientas.labe1 datos

Descarga los CSV diarios de Stooq (no se versionan), usa solo hasta 2015-12-31, y escribe
investigacion/LAB-E1_resultado.{json,md}. No opera ni toca el libro paper.
"""

from __future__ import annotations

import json
import sys
import urllib.request
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from probable import experimentador as ex

RAIZ = Path(__file__).resolve().parents[1]
INDICES = ("SPY", "DIA", "QQQ", "IWM")
ACTIVOS = (*INDICES, "TLT", "IEF", "SCCO")
TRAMO = (date(2004, 1, 1), date(2016, 1, 1))
CORTE = pd.Timestamp("2015-12-31")
SORTEOS = 20000
N_MIN, MARGEN, P_H1, P_H2, P_H3 = 40, 0.03, 0.01, 0.05, 0.005


def stooq(simbolo: str, carpeta: Path) -> pd.Series:
    ruta = carpeta / f"{simbolo.lower()}_us_d.csv"
    if not ruta.exists():
        url = f"https://stooq.com/q/d/l/?s={simbolo.lower()}.us&i=d"
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}),
                                    timeout=60) as r:
            texto = r.read().decode("utf-8", "replace")
        if not texto.startswith("Date,"):
            raise RuntimeError(f"Stooq no devolvió CSV para {simbolo}: {texto[:120]!r}")
        carpeta.mkdir(parents=True, exist_ok=True)
        ruta.write_text(texto, encoding="utf-8")
    d = pd.read_csv(ruta, parse_dates=["Date"], index_col="Date").sort_index()
    return d.loc[d.index <= CORTE, "Close"]


def mercado(carpeta: Path) -> ex.Mercado:
    from herramientas.lab39 import costo
    c = pd.DataFrame({a: stooq(a, carpeta) for a in ACTIVOS})
    c = c.loc[c.index >= "2003-01-01"]
    c.index = [t.date() for t in c.index]
    return ex.Mercado(c, {a: costo(a) for a in ACTIVOS})


def jobs(m: ex.Mercado) -> list[date]:
    d = json.loads((RAIZ / "calibraciones" / "empleo_2003_2015.json").read_text(encoding="utf-8"))["empleo"]
    return ex._en_sesion(sorted(date.fromisoformat(x) for x in d), m.ses)


def serie(m: ex.Mercado, e: ex.Espec, anclas: list[date]) -> pd.Series:
    return ex._tramo(ex.ganancias(m, e, anclas=anclas), TRAMO, m, e)


def cesta(m: ex.Mercado, anclas: list[date], filtro: str = "tend_arriba", contra: str = "TLT",
          dias: int = 1) -> pd.Series:
    """Media sobre los índices que cumplen el filtro (los que no, no entran ese día)."""
    modo = "vs_TLT" if contra == "TLT" else None
    partes = []
    for a in INDICES:
        if modo:
            partes.append(serie(m, ex.Espec("empleo", a, 0, dias, modo, filtro), anclas))
        else:  # contra IEF: misma cuenta a mano
            g = serie(m, ex.Espec("empleo", a, 0, dias, "largo", filtro), anclas)
            b = serie(m, ex.Espec("empleo", contra, 0, dias, "largo"), anclas)
            partes.append((g - b - m.costos[contra]).dropna())
    return pd.concat(partes, axis=1).mean(axis=1).dropna()


def contraste(ev: pd.Series, base: pd.Series, rng: np.random.Generator) -> dict:
    n = len(ev)
    if n == 0 or len(base) < 2:
        return {"n": n}
    b = base.to_numpy()
    medias = b[rng.integers(0, len(b), (SORTEOS, n))].mean(1)
    return {"n": n, "media_pb": round(1e4 * float(ev.mean()), 2), "acierto": round(float((ev > 0).mean()), 4),
            "acierto_base": round(float((b > 0).mean()), 4), "media_base_pb": round(1e4 * float(b.mean()), 2),
            "p": round(float((1 + np.sum(medias >= ev.mean())) / (SORTEOS + 1)), 5)}


def pasa(r: dict, p_max: float) -> bool:
    return (r.get("n", 0) >= N_MIN and r["media_pb"] > 0 and r["acierto"] >= r["acierto_base"] + MARGEN
            and r["p"] < p_max)


def estudio(m: ex.Mercado, semilla: int = 20261222) -> dict:
    rng = np.random.default_rng(semilla)
    ev = jobs(m)
    evs = set(ev)
    todos = [d for d in m.ses if TRAMO[0] <= d < TRAMO[1]]
    viernes = [d for d in todos if d.weekday() == 4 and d not in evs]
    h1 = contraste(cesta(m, ev), cesta(m, todos), rng)
    h2 = contraste(cesta(m, ev), cesta(m, viernes), rng)
    e3 = ex.Espec("empleo", "SCCO", 0, 1, "vs_SPY", "vol_alta")
    h3 = contraste(serie(m, e3, ev), serie(m, e3, todos), rng)
    desc = {
        "sin_filtro": contraste(cesta(m, ev, "ninguno"), cesta(m, todos, "ninguno"), rng),
        "tendencia_bajista": contraste(cesta(m, ev, "tend_abajo"), cesta(m, todos, "tend_abajo"), rng),
        "contra_IEF": contraste(cesta(m, ev, contra="IEF"), cesta(m, todos, contra="IEF"), rng),
        "mantener_2": contraste(cesta(m, ev, dias=2), cesta(m, todos, dias=2), rng),
    }
    for a in INDICES:
        e = ex.Espec("empleo", a, 0, 1, "vs_TLT", "tend_arriba")
        desc[a] = contraste(serie(m, e, ev), serie(m, e, todos), rng)
    c = cesta(m, ev)
    anios = {str(y): {"n": len(x), "acierto": round(100 * float((x > 0).mean()), 1),
                      "media_pb": round(1e4 * float(x.mean()), 1)}
             for y, x in c.groupby([d.year for d in c.index])}
    robusta = pasa(h1, P_H1) and h2.get("n", 0) > 0 and h2["media_pb"] > 0 and h2["p"] < P_H2
    return {"h1": h1, "h1_pasa": pasa(h1, P_H1), "h2": h2, "h2_pasa": bool(h2.get("p", 1) < P_H2),
            "robusta": bool(robusta), "h3": h3, "h3_pasa": pasa(h3, P_H3), "descriptivo": desc, "anios": anios,
            "eventos": len([d for d in ev if TRAMO[0] <= d < TRAMO[1]])}


def informe(r: dict) -> str:
    def fila(nombre, x):
        if not x.get("n"):
            return f"| {nombre} | 0 | — | — | — |"
        return (f"| {nombre} | {x['n']} | {100 * x['acierto']:.0f} % vs {100 * x['acierto_base']:.0f} % | "
                f"{x['media_pb']:+.1f} pb | {x['p']:.4f} |")
    v = "ROBUSTA (H1 y H2 pasan)" if r["robusta"] else "NO PASA"
    t = ["# LAB-E1 · Pista del informe de empleo fuera de muestra (2004–2015)", "",
         "Pre-registro: `investigacion/LAB-E1_preregistro.md`. Precios de Stooq hasta 2015-12-31; fechas de la BLS.", "",
         f"**Veredicto de la pista de empleo: {v}.** H3 (SCCO contra SPY): {'PASA' if r['h3_pasa'] else 'NO PASA'}.",
         "", "| prueba | eventos | acierto vs base | neto medio | p |", "|---|---:|---|---:|---:|",
         fila("H1 cesta vs cualquier día", r["h1"]), fila("H2 cesta vs viernes sin informe", r["h2"]),
         fila("H3 SCCO vs SPY (vol alta)", r["h3"])]
    t += ["", "## Descriptivo", "", "| variante | eventos | acierto vs base | neto medio | p |", "|---|---:|---|---:|---:|"]
    t += [fila(k, x) for k, x in r["descriptivo"].items()]
    t += ["", "## Año por año (cesta, H1)", "", "| año | eventos | acierto | neto medio |", "|---|---:|---:|---:|"]
    t += [f"| {y} | {x['n']} | {x['acierto']:.0f} % | {x['media_pb']:+.1f} pb |" for y, x in r["anios"].items()]
    return "\n".join(t) + "\n"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    carpeta = Path(sys.argv[1] if len(sys.argv) > 1 else "datos") / "stooq_labe1"
    r = estudio(mercado(carpeta))
    out = RAIZ / "investigacion"
    (out / "LAB-E1_resultado.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "LAB-E1_resultado.md").write_text(informe(r), encoding="utf-8")
    print(informe(r))


if __name__ == "__main__":
    main()
