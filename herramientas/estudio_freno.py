"""Evalúa el freno por colas (probable/freno.py, reglas fijadas en el commit 355f159 antes de este estudio).

Simula 15 «arranques en vivo» independientes, uno cada 1 de enero de 2010 a 2024, cada uno de un año.
El freno empieza sin memoria y solo usa pronósticos ya vencidos (5 sesiones). Los 10 mercados del agente
están calibrados hasta 2009. La corrección de escala aprendida (ajuste_aprendido) no se incluye.
Uso: uv run python -m herramientas.estudio_freno"""

import sys

import numpy as np
import pandas as pd

from herramientas import pronostico_diario as pdx
from herramientas.lab4 import RAIZ
from probable import freno, stooq
from probable import pronostico as pn
from probable.lab7 import fred

H, PERDIDA = 5, 0.02


def tabla() -> pd.DataFrame:
    vix = fred("VIXCLS")
    filas = []
    for a in pdx.ACTIVOS:
        c = stooq.leer(a)["cierre"]
        t = pn.tabla_z(c, pn.vol_propia(c) if a in pdx.VOL_PROPIA else vix, H)
        q05 = np.quantile(t.loc[:"2009-12-31", "z"], pn.CUANTILES[0])
        p = t.loc["2010-01-01":"2024-12-31"].copy()
        p["q05"] = q05 * p["s"]
        p["tamano"] = np.where(p["q05"] >= 0, 1.0, np.minimum(1.0, PERDIDA / -p["q05"]))
        p["activo"] = a
        filas.append(p[["activo", "r", "q05", "tamano"]])
    return pd.concat(filas).sort_index()


def arranque(t: pd.DataFrame, anio: int) -> dict:
    d = t.loc[str(anio)]
    sesiones = sorted(d.index.unique())
    factores, factor = [], 1.0
    for i, dia in enumerate(sesiones):
        if i >= H:
            vencidos = d.loc[: sesiones[i - H]]
            factor = freno.estado([{"h": H, "p05": q, "resultado": {"r": r}}
                                   for q, r in zip(vencidos["q05"], vencidos["r"], strict=True)])["factor"]
        factores.append((dia, factor))
    f = pd.Series(dict(factores)).reindex(d.index).to_numpy()
    sin, con = d["tamano"].to_numpy(), d["tamano"].to_numpy() * f
    mala = lambda w: float(np.mean(w * d["r"].to_numpy() < -PERDIDA))
    return {"anio": anio, "rupturas": float(np.mean(d["r"] < d["q05"])), "frena_dias": float(np.mean(f < 1)),
            "factor_min": float(f.min()), "mala_sin": mala(sin), "mala_con": mala(con),
            "tamano_sin": float(sin.mean()), "tamano_con": float(con.mean())}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    t = tabla()
    r = pd.DataFrame([arranque(t, a) for a in range(2010, 2025)])
    pct = lambda x: f"{100 * x:.1f} %"
    lineas = ["| Año | Rupturas de p05 | Días frenando | Factor mínimo | Semanas malas sin → con freno | Tamaño medio sin → con |",
              "|---|---:|---:|---:|---|---|"]
    lineas += [f"| {x.anio} | {pct(x.rupturas)} | {pct(x.frena_dias)} | {x.factor_min:.2f} | {pct(x.mala_sin)} → {pct(x.mala_con)} "
               f"| {pct(x.tamano_sin)} → {pct(x.tamano_con)} |" for x in r.itertuples()]
    lineas.append(f"| **Media** | {pct(r.rupturas.mean())} | {pct(r.frena_dias.mean())} | | {pct(r.mala_sin.mean())} → "
                  f"{pct(r.mala_con.mean())} | {pct(r.tamano_sin.mean())} → {pct(r.tamano_con.mean())} |")
    texto = "\n".join(lineas)
    (RAIZ / "salidas").mkdir(exist_ok=True)
    (RAIZ / "salidas" / "estudio_freno.md").write_text(texto, encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    main()
