"""LAB-77: análisis de gráficos activo por activo (protocolo en investigacion/LAB77.md).

Para cada uno de los 79 activos diarios se elige con 2016–2021 la figura de gráfico (de las 7 de `probable.lineas`,
con objetivo y stop) que mejor le funcionó a ESE activo; en 2022–2024 solo se opera esa figura en ese activo.
Uso: uv run python -m herramientas.lab77 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import lab73
from herramientas.lab76 import permutacion

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB77_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "lab77_resumen.json"
DISENO, JUICIO = ("2016-01-01", "2022-01-01"), ("2022-01-01", "2025-01-01")
MIN_OPS, T_MIN = 10, 1.0
SEMILLA = 77


def elegir(d: pd.DataFrame) -> pd.DataFrame:
    """Por activo, la figura con mayor t de la media neta en diseño, si tiene ≥ MIN_OPS operaciones, media > 0 y t > T_MIN."""
    g = d.groupby(["activo", "figura"]).neto.agg(["count", "mean", "std"]).reset_index()
    g["t"] = g["mean"] / (g["std"] / np.sqrt(g["count"])).replace(0, np.nan)
    g = g.loc[(g["count"] >= MIN_OPS) & (g["mean"] > 0) & (g.t > T_MIN)]
    return g.sort_values("t", ascending=False).groupby("activo").head(1).reset_index(drop=True)


def juzgar(j: pd.DataFrame, elegidas: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    clave = set(zip(elegidas.activo, elegidas.figura, strict=True))
    x = j.loc[[(a, f) in clave for a, f in zip(j.activo, j.figura, strict=True)]].dropna(subset=["placebo"])
    if x.empty:
        return x, {"n": 0, "neto_pb": np.nan, "sobre_placebo_pb": np.nan, "p_neto": 1.0, "p_placebo": 1.0, "activos": 0}
    f = list(x.fecha)
    return x, {"n": len(x), "activos": x.activo.nunique(), "neto_pb": 1e4 * x.neto.mean(),
               "sobre_placebo_pb": 1e4 * (x.neto - x.placebo).mean(), "gana_%": 100 * float((x.neto > 0).mean()),
               "p_neto": permutacion(f, x.neto.to_numpy()), "p_placebo": permutacion(f, (x.neto - x.placebo).to_numpy())}


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    filas: list = []
    lab73.diarias_figuras(Path(carpeta), np.random.default_rng(SEMILLA), filas)
    d = pd.DataFrame(filas)
    dis, jui = lab73._tramo(d, DISENO), lab73._tramo(d, JUICIO)
    el = elegir(dis)
    x, r = juzgar(jui, el)
    pasa = r["n"] > 0 and r["neto_pb"] > 0 and r["sobre_placebo_pb"] > 0 and r["p_neto"] < 0.05 and r["p_placebo"] < 0.05
    por = x.groupby(["activo", "figura"]).agg(n=("neto", "size"), neto=("neto", "mean"),
                                              placebo=("placebo", "mean")).reset_index() if len(x) else pd.DataFrame()
    dis_t = el.set_index("activo")
    txt = ["# LAB-77 · resultados", "",
           "Generado por `herramientas/lab77.py` con el protocolo de `investigacion/LAB77.md` (fusionado antes de la corrida).", "",
           f"Activos con figura elegida en 2016–21: {len(el)} de {d.activo.nunique()} (≥ {MIN_OPS} operaciones, media neta > 0, t > {T_MIN}).", "",
           "| juicio 2022–24 | valor |", "|---|---:|",
           f"| operaciones | {r['n']} |", f"| activos que operaron | {r['activos']} |",
           f"| media neta (pb) | {r['neto_pb']:+.1f} |", f"| sobre placebo (pb) | {r['sobre_placebo_pb']:+.1f} |",
           f"| gana % | {r.get('gana_%', float('nan')):.0f} |",
           f"| p neto (permutación por mes) | {r['p_neto']:.4f} |", f"| p sobre placebo | {r['p_placebo']:.4f} |", "",
           f"**Veredicto H1: {'PASA' if pasa else 'no pasa'}.**", ""]
    if len(por):
        por["positivo"] = por.neto > 0
        txt += [(f"Activos cuya figura elegida siguió ganando en 2022–24: {int(por.positivo.sum())} de {len(por)} "
                f"({100 * por.positivo.mean():.0f} %; al azar se esperaría ~50 %)."), "",
                "| activo | figura | t en 2016–21 | operaciones 2022–24 | neto (pb) | placebo (pb) |", "|---|---|---:|---:|---:|---:|"]
        for z in por.sort_values("neto", ascending=False).itertuples():
            txt.append(f"| {z.activo} | {z.figura} | {dis_t.t.get(z.activo, np.nan):.1f} | {z.n} | {1e4 * z.neto:+.1f} | {1e4 * z.placebo:+.1f} |")
    RESULTADOS.write_text("\n".join(txt) + "\n", encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": bool(pasa), **{k: float(v) for k, v in r.items()},
                                   "elegidas": el[["activo", "figura", "t"]].to_dict("records")},
                                  ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print("\n".join(txt))


if __name__ == "__main__":
    main(sys.argv[1])
