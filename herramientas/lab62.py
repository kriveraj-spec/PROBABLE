"""LAB-62: metaetiquetado de los eventos con ventaja (víspera de la Fed y subastas del Tesoro) dentro del cerebro
(protocolo en investigacion/LAB62.md). Uso: uv run python -m herramientas.lab62 CARPETA_PARQUETS_SIP"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.integridad_sip import leer_rango
from herramientas.lab44 import INDICES, previa
from herramientas.lab45 import cierres, sesiones
from herramientas.lab50 import FECHAS
from probable import calendario, intradia
from probable import cerebro_eventos as ce

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB62_resultados.md"
ESTADO = RAIZ / "calibraciones" / "lab62_eventos.json"
PRUEBA, FIN = date(2022, 1, 1), date(2025, 1, 1)
REPLICAS, SEMILLA = 4000, 62


def bootstrap(x: np.ndarray) -> dict:
    rng = np.random.default_rng(SEMILLA)
    x = x[np.isfinite(x)]
    if not len(x):
        return {"media": float("nan"), "p": 1.0, "n": 0}
    bs = x[rng.integers(0, len(x), (REPLICAS, len(x)))].mean(1)
    return {"media": float(x.mean()), "p": float(np.mean(bs <= 0)), "n": len(x)}


def cargar(carpeta: Path) -> pd.DataFrame:
    barras = {}
    for f in sorted(carpeta.glob("*_15m_sip_*.parquet")):
        b = leer_rango(f, "2025-01-01")
        barras[str(b.symbol.iloc[0])] = b
    ses = sesiones()
    cc = {a: cierres(barras[a]) for a in ("TLT", "SPY")}
    sub = json.loads(FECHAS.read_text(encoding="utf-8"))["fechas"]
    ev_s = ce.subastas(ses, [date.fromisoformat(d) for d in sub], cc["TLT"])
    pv = pd.concat([previa(barras[a]) for a in INDICES if a in barras], ignore_index=True)
    ev_f = ce.fed(pv, list(calendario.FOMC), ses)
    ev = pd.concat([ev_s, ev_f], ignore_index=True)
    ev = ev.loc[(ev.entrada >= date(2016, 1, 1)) & (ev.salida < FIN)]
    return ce.contexto(ev, cc)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ev = cargar(Path(sys.argv[1]))
    costos = {"TLT": intradia.costo_ida_vuelta("TLT"), "SPY": float(np.mean([intradia.costo_ida_vuelta(a) for a in INDICES]))}
    v, m = ce.recorrer(ev, costos)
    ESTADO.write_text(json.dumps(m.a_dict() | {"protocolo": "investigacion/LAB62.md", "hasta": "2024-12-31"}), encoding="utf-8")
    p = v.loc[(v.entrada >= PRUEBA) & v.neto.notna()]
    # H1: por unidad de capital puesta, el filtro gana a tomar todo (pareado por evento).
    unidad = p.fuerza.mean()
    dif = (p.fuerza * p.neto / unidad - p.neto).to_numpy() if unidad > 0 else np.full(len(p), np.nan)
    h1 = bootstrap(dif)
    h2 = bootstrap((p.fuerza * p.neto).to_numpy())
    todo = bootstrap(p.neto.to_numpy())
    pasa1, pasa2 = h1["p"] < 0.05 and h1["media"] > 0, h2["p"] < 0.05 and h2["media"] > 0
    w = np.linalg.solve(m.A, m.b)
    lin = ["# LAB-62 · resultados (metaetiquetado de eventos dentro del cerebro)", "",
           "Generado por `herramientas/lab62.py` con el protocolo `investigacion/LAB62.md`.", "",
           (f"{len(v)} eventos 2016–2024 ({(v.tipo == 'subasta').sum()} de subastas, {(v.tipo == 'fed').sum()} de la Fed). "
           f"Se juzgan {len(p)} de 2022–2024."), "",
           "## Hipótesis", "",
           (f"- **H1 (filtrar gana a tomar todo, por unidad de capital):** {1e4 * h1['media']:+.1f} pb por evento "
            f"(p {h1['p']:.3f}). **{'PASA' if pasa1 else 'No pasa'}.**"),
           (f"- **H2 (con su fuerza, el neto es > 0):** {1e4 * h2['media']:+.1f} pb por evento (p {h2['p']:.3f}). "
            f"**{'PASA' if pasa2 else 'No pasa'}.**"),
           f"- Referencia, tomar todo con fuerza 1: {1e4 * todo['media']:+.1f} pb por evento (p {todo['p']:.3f}).", "",
           "| Tipo | Eventos | Fuerza media | Neto tomando todo (pb) | Neto con su fuerza (pb) | Acierto |", "|---|---|---|---|---|---|"]
    for t, g in p.groupby("tipo"):
        lin.append(f"| {t} | {len(g)} | {g.fuerza.mean():.2f} | {1e4 * g.neto.mean():+.1f} | {1e4 * (g.fuerza * g.neto).mean():+.1f} | "
                   f"{100 * (g.neto + g.activo.map(costos) > 0).mean():.0f} % |")
    terc = pd.qcut(p.fuerza.rank(method="first"), 3, labels=["poca", "media", "mucha"])
    lin += ["", "## ¿Pone más fuerza cuando gana más?", "", "| Fuerza | Eventos | Fuerza media | Neto (pb) |", "|---|---|---|---|",
            *[f"| {k} | {len(g)} | {g.fuerza.mean():.2f} | {1e4 * g.neto.mean():+.1f} |" for k, g in p.groupby(terc, observed=True)],
            "", "## Lo que aprendió al cierre de 2024 (desvíos de resultado por desvío del rasgo)", "",
            "; ".join(f"{ce.NOMBRES[k]} {w[i + 1]:+.3f}" for i, k in enumerate(ce.RASGOS)) + f"; base {w[0]:+.3f}"]
    RESULTADOS.write_text("\n".join(lin) + "\n", encoding="utf-8")
    print(RESULTADOS.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
