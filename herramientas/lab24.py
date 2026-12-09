"""LAB-24: ensanchar el rango en las ventanas con reporte de resultados (protocolo en investigacion/LAB24.md).
Uso: uv run python -m herramientas.lab24"""

from __future__ import annotations

import json
import sys
import urllib.request

import numpy as np
import pandas as pd

from herramientas import activos
from herramientas.lab4 import RAIZ
from probable import pronostico as pn

ACCIONES = {"AAPL": 320193, "MSFT": 789019, "NVDA": 1045810, "FCX": 831259, "SCCO": 1001838}
HORIZONTES = (1, 2, 5)
FIN_CAL, PRUEBA, FIN = "2021-12-31", "2022-01-01", "2024-12-31"
ALFA, REPLICAS, SEMILLA = 0.10, 4000, 20261209
CACHE = RAIZ / "datos" / "reportes_edgar.json"
AGENTE = "PROBABLE investigacion academica"  # EDGAR pide identificarse; sin datos personales


def _edgar(url: str) -> dict:
    from herramientas.red import reintentar
    pedido = urllib.request.Request(url, headers={"User-Agent": AGENTE})
    def leer() -> bytes:
        with urllib.request.urlopen(pedido, timeout=30) as f:
            return f.read()
    return json.loads(reintentar(leer))


def reportes(simbolo: str) -> list[pd.Timestamp]:
    """Fechas de los 8-K con ítem 2.02 (resultados) según EDGAR; se guardan en datos/ (sin versionar)."""
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    if simbolo not in cache:
        cik = f"{ACCIONES[simbolo]:010d}"
        d = _edgar(f"https://data.sec.gov/submissions/CIK{cik}.json")
        bloques = [d["filings"]["recent"]] + [_edgar(f"https://data.sec.gov/submissions/{f['name']}") for f in d["filings"].get("files", [])]
        cache[simbolo] = sorted({f for b in bloques for f, fm, it in zip(b["filingDate"], b["form"], b["items"])
                                 if fm.startswith("8-K") and "2.02" in it})
        CACHE.parent.mkdir(exist_ok=True)
        CACHE.write_text(json.dumps(cache, indent=1), encoding="utf-8")
    return [pd.Timestamp(x) for x in cache[simbolo]]


def marcar(sesiones: pd.DatetimeIndex, fechas: list[pd.Timestamp], h: int) -> np.ndarray:
    """True en el origen t si (t, t+h] incluye la primera sesión desde el 8-K o la siguiente."""
    tocadas = np.zeros(len(sesiones), bool)
    for f in fechas:
        i = sesiones.searchsorted(f)
        tocadas[i:i + 2] = True
    acum = np.concatenate([[0], np.cumsum(tocadas)])
    i = np.arange(len(sesiones))
    fin = np.minimum(i + h, len(sesiones) - 1)
    return (acum[fin + 1] - acum[i + 1]) > 0


def tabla(simbolo: str, h: int) -> pd.DataFrame:
    c = activos.cierres(simbolo)
    t = pn.tabla_z(c, pn.vol_propia(c), h)
    ev = pd.Series(marcar(c.index, reportes(simbolo), h), index=c.index)
    return t.assign(evento=ev.reindex(t.index).to_numpy(), activo=simbolo, h=h)


def winkler(lo, hi, r):
    return (hi - lo) + 2 / ALFA * np.maximum(lo - r, 0) + 2 / ALFA * np.maximum(r - hi, 0)


def evaluar(tablas: list[pd.DataFrame]) -> pd.DataFrame:
    """Rango A (cuantiles de todo el activo) y B (normales por activo; de reporte, de los 5 juntos) en la prueba."""
    salida = []
    for h in HORIZONTES:
        th = [t for t in tablas if t["h"].iloc[0] == h]
        ev_cal = np.concatenate([t.loc[(t.index <= FIN_CAL) & t.evento, "z"].to_numpy() for t in th])
        qe = np.quantile(ev_cal, [0.05, 0.95])
        for t in th:
            cal, pr = t.loc[t.index <= FIN_CAL], t.loc[(t.index >= PRUEBA) & (t.index <= FIN)].copy()
            qa = np.quantile(cal["z"], [0.05, 0.95])
            qn = np.quantile(cal.loc[~cal.evento, "z"], [0.05, 0.95])
            qb = np.where(pr.evento.to_numpy()[:, None], qe, qn)
            pr["wa"] = winkler(qa[0] * pr.s, qa[1] * pr.s, pr.r)
            pr["wb"] = winkler(qb[:, 0] * pr.s, qb[:, 1] * pr.s, pr.r)
            pr["dentro_a"] = (pr.r >= qa[0] * pr.s) & (pr.r <= qa[1] * pr.s)
            pr["dentro_b"] = (pr.r >= qb[:, 0] * pr.s) & (pr.r <= qb[:, 1] * pr.s)
            pr["factor"] = (qe[1] - qe[0]) / (qn[1] - qn[0])
            salida.append(pr)
    return pd.concat(salida)


def prueba(d: pd.DataFrame) -> dict:
    """Bootstrap por conglomerados (activo × trimestre) de la diferencia media A − B (positiva: B mejor)."""
    d = d.assign(grupo=d["activo"] + d.index.to_period("Q").astype(str), dif=d["wa"] - d["wb"])
    g = d.groupby("grupo")["dif"].agg(["sum", "count"])
    rng = np.random.default_rng(SEMILLA)
    idx = rng.integers(0, len(g), (REPLICAS, len(g)))
    bs = g["sum"].to_numpy()[idx].sum(1) / g["count"].to_numpy()[idx].sum(1)
    return {"diferencia": float(d["dif"].mean()), "ic95": np.quantile(bs, [0.025, 0.975]).tolist(),
            "p": float(np.mean(bs <= 0)), "grupos": len(g)}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    d = evaluar([tabla(s, h) for s in ACCIONES for h in HORIZONTES])
    h1 = prueba(d)
    cob = d.groupby(["h", "evento"])[["dentro_a", "dentro_b"]].mean()
    ev = d.loc[d.evento]
    adopta = h1["p"] < 0.05 and 0.85 <= ev["dentro_b"].mean() <= 0.95
    texto = ["# LAB-24 · resultados", "", "Generado por `herramientas/lab24.py` con el protocolo de la etiqueta `LAB-24`.", "",
             (f"Ventanas de prueba (2022–2024): {len(d)}; con reporte: {int(d.evento.sum())} "
             f"({100 * d.evento.mean():.1f} %). Puntaje medio A {d.wa.mean():.5f}, B {d.wb.mean():.5f}."), "",
             "| h | ventana | cobertura A | cobertura B |", "|---:|---|---:|---:|",
             *[f"| {h} | {'reporte' if e else 'normal'} | {100 * r.dentro_a:.1f} % | {100 * r.dentro_b:.1f} % |"
               for (h, e), r in cob.iterrows()], "",
             (f"Factor de ensanchamiento en ventanas de reporte (calibrado hasta 2021): "
             f"{', '.join(f'h={h}: {d.loc[d.h == h, 'factor'].iloc[0]:.2f}' for h in HORIZONTES)}."), "",
             (f"- **H1, B frente a A:** diferencia {h1['diferencia']:.6f} (positiva: B mejor), IC 95 % {h1['ic95'][0]:.6f} a "
              f"{h1['ic95'][1]:.6f}, p = {h1['p']:.4f} con {h1['grupos']} conglomerados → **{'pasa' if h1['p'] < 0.05 else 'no pasa'}**."),
             f"- **Cobertura de B en ventanas de reporte:** {100 * ev.dentro_b.mean():.1f} % (A: {100 * ev.dentro_a.mean():.1f} %).",
             f"- **Adopción:** {'sí' if adopta else 'no'}.", ""]
    (RAIZ / "investigacion" / "LAB24_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
