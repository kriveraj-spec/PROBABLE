"""LAB-NV2: días de Fed, empleo e inflación en 1994–2015 (protocolo en investigacion/LAB_NV2.md). No opera.
Uso: uv run python -m herramientas.labnv2 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import labe1
from probable import novedades as nv

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_NV2_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "novedades_macro.json"
TRAMO = (date(1994, 1, 1), date(2016, 1, 1))
SORTEOS, SEMILLA, VECINAS, MIN_PUNTOS = 20000, 20261227, 10, 0.05


def anclas(ses: list[date]) -> dict[str, list[int]]:
    """Posición de cada fecha que fue sesión."""
    leer = lambda f, k: json.loads((RAIZ / "calibraciones" / f).read_text(encoding="utf-8"))[k]
    donde = {d: i for i, d in enumerate(ses)}
    crudas = {"fed": leer("fechas_1994_2015.json", "fomc"), "empleo": leer("empleo_1994_2015.json", "empleo"), "ipc": leer("ipc_1994_2015.json", "ipc")}
    return {k: sorted({donde[d] for x in v if (d := date.fromisoformat(x)) in donde and TRAMO[0] <= d < TRAMO[1]}) for k, v in crudas.items()}


def medir(exceso: np.ndarray, idx: list[int], ocupadas: set[int], rng: np.random.Generator) -> dict:
    """exceso: fuerte menos vara por sesión. Compara las fechas con sesiones vecinas sin evento."""
    idx = [i for i in idx if np.isfinite(exceso[i])]
    falsas = np.empty((SORTEOS, len(idx)))
    for j, i in enumerate(idx):
        cerca = [k for k in range(max(i - VECINAS, 0), min(i + VECINAS + 1, len(exceso))) if k not in ocupadas and np.isfinite(exceso[k])]
        falsas[:, j] = exceso[rng.choice(cerca, SORTEOS)]
    media, azar = float(exceso[idx].mean()), falsas.mean(axis=1)
    return {"n": len(idx), "de_mas": round(float(exceso[idx].sum()), 4), "diferencia": round(media, 4), "vecinas": round(float(azar.mean()), 4),
            "p": round(float((1 + (azar >= media).sum()) / (SORTEOS + 1)), 5)}


def estudio(c: pd.DataFrame) -> dict:
    f, v = nv.fuertes(c)
    a, rng = anclas(list(c.index)), np.random.default_rng(SEMILLA)
    ocupadas = {i for x in a.values() for i in x}
    out = {}
    for col, nombre in ((labe1.ACC, "bolsa"), (labe1.BONO, "tesoro")):
        for k, idx in a.items():
            r = medir((f[col] - v[col]).to_numpy(), idx, ocupadas, rng)
            r["vara"] = round(float(np.nanmean(v[col].to_numpy()[idx])), 4)
            r["paso"] = round(float(np.nanmean(f[col].to_numpy()[idx])), 4)
            out[f"{k}:{nombre}"] = {**r, "pasa": r["p"] < 0.05 / 6 and r["diferencia"] >= MIN_PUNTOS}
    return out


def informe(r: dict) -> str:
    t = ["# LAB-NV2 · resultados: días de Fed, empleo e inflación", "", "Protocolo: `investigacion/LAB_NV2.md`. Generado por `herramientas/labnv2.py`. Años: 1994–2015.", "",
         "| fecha y activo | casos | lo normal | pasó | diferencia | en sesiones vecinas | p (umbral 0,0083) | ¿pasa? |", "|---|---|---|---|---|---|---|---|"]
    t += [f"| {k} | {x['n']} | {100 * x['vara']:.1f} % | {100 * x['paso']:.1f} % | {100 * x['diferencia']:+.1f} | {100 * x['vecinas']:+.1f} | {x['p']} | {'sí' if x['pasa'] else 'no'} |"
          for k, x in r.items()]
    return "\n".join(t) + "\n"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    r = estudio(labe1.mercado(Path(sys.argv[1] if len(sys.argv) > 1 else "datos")).cierres)
    RESUMEN.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    RESULTADOS.write_text(informe(r), encoding="utf-8")
    print(informe(r))


if __name__ == "__main__":
    main()
