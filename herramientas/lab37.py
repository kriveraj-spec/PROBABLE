"""LAB-37: mezcla base + memoria (regla del PR 106) frente a la escala aprendida vigente en el rango diario
(protocolo en investigacion/LAB37.md). Uso: uv run python -m herramientas.lab37"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from herramientas import pronostico_diario as pdx
from herramientas.lab4 import RAIZ
from herramientas.lab24 import prueba, winkler
from probable import intradia, stooq
from probable import pronostico as pn
from probable.lab7 import fred

FIN_CAL, PRUEBA, FIN = "2021-12-31", "2022-01-01", "2024-12-31"


def simular(z_cal: np.ndarray, s: np.ndarray, r: np.ndarray, h: int) -> pd.DataFrame:
    """Recorre la prueba en orden; el resultado del origen i se conoce en i + h. wa = A (vigente), wb = M (mezcla)."""
    lo, hi = np.quantile(z_cal, [0.05, 0.95])
    vivos, votos, filas, w = [], [], [], 0.5
    for i in range(len(r)):
        if i >= h:  # llega el resultado del origen j = i − h
            j = i - h
            vivos.append(r[j] / s[j])
            base = float(winkler(lo * s[j], hi * s[j], r[j]))
            votos.append((j, base, float(winkler(filas[j]["lo_a"], filas[j]["hi_a"], r[j]))))
            w = intradia.pesos_mezcla(*zip(*votos))[1]
        k = pn.ajuste_aprendido(z_cal, np.array(vivos))
        m = 1 + w * (k - 1)
        filas.append({"lo_a": lo * s[i] * k, "hi_a": hi * s[i] * k, "lo_b": lo * s[i] * m, "hi_b": hi * s[i] * m,
                      "k": k, "w": w})
    f = pd.DataFrame(filas)
    return f.assign(r=r, wa=winkler(f.lo_a, f.hi_a, r), wb=winkler(f.lo_b, f.hi_b, r),
                    dentro_a=(r >= f.lo_a) & (r <= f.hi_a), dentro_b=(r >= f.lo_b) & (r <= f.hi_b))


def evaluar(activo: str, vix: pd.Series, h: int) -> pd.DataFrame:
    c = stooq.leer(activo)["cierre"]
    t = pn.tabla_z(c, pn.vol_propia(c) if activo in pdx.VOL_PROPIA else vix, h)
    pr = t.loc[(t.index >= PRUEBA) & (t.index <= FIN)]
    d = simular(t.loc[t.index <= FIN_CAL, "z"].to_numpy(), pr.s.to_numpy(), pr.r.to_numpy(), h)
    d.index = pr.index
    return d.assign(activo=activo)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    vix = fred("VIXCLS")
    d = pd.concat([evaluar(a, vix, 5) for a in pdx.ACTIVOS])
    h1 = prueba(d)
    cob_b = d["dentro_b"].mean()
    adopta = h1["p"] < 0.05 and h1["diferencia"] > 0 and 0.87 <= cob_b <= 0.93
    por = d.groupby("activo").agg(wa=("wa", "mean"), wb=("wb", "mean"), dentro_a=("dentro_a", "mean"),
                                  dentro_b=("dentro_b", "mean"), w=("w", "last")).reindex(pdx.ACTIVOS)
    anio = d.groupby(d.index.year)[["dentro_a", "dentro_b"]].mean()
    cortos = []
    for h in (1, 2):
        e = pd.concat([evaluar(a, vix, h) for a in pdx.ACTIVOS])
        cortos.append(f"- A {h} sesión(es): puntaje A {e.wa.mean():.5f}, M {e.wb.mean():.5f}; cobertura A {100 * e.dentro_a.mean():.1f} %, "
                      f"M {100 * e.dentro_b.mean():.1f} %.")
    texto = ["# LAB-37 · resultados", "", "Generado por `herramientas/lab37.py` con el protocolo de la etiqueta `LAB-37`.", "",
             (f"Ventanas a 5 sesiones (2022–2024): {len(d)}. Puntaje medio A (escala aprendida) {d.wa.mean():.5f}, M (mezcla) {d.wb.mean():.5f}. "
              f"Cobertura A {100 * d.dentro_a.mean():.1f} %, M {100 * cob_b:.1f} %."), "",
             "| activo | puntaje A | puntaje M | cobertura A | cobertura M | w final |", "|---|---:|---:|---:|---:|---:|",
             *[f"| {a} | {r.wa:.5f} | {r.wb:.5f} | {100 * r.dentro_a:.1f} % | {100 * r.dentro_b:.1f} % | {r.w:.3f} |" for a, r in por.iterrows()], "",
             "Cobertura por año: " + "; ".join(f"{y}: A {100 * r.dentro_a:.1f} %, M {100 * r.dentro_b:.1f} %" for y, r in anio.iterrows()) + ".", "",
             *cortos, "",
             (f"- **H1, M frente a A:** diferencia {h1['diferencia']:.6f} (positiva: M mejor), IC 95 % {h1['ic95'][0]:.6f} a "
              f"{h1['ic95'][1]:.6f}, p = {h1['p']:.4f} con {h1['grupos']} conglomerados → **{'pasa' if h1['p'] < 0.05 else 'no pasa'}**."),
             f"- **Adopción:** {'sí' if adopta else 'no'}.", ""]
    (RAIZ / "investigacion" / "LAB37_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
