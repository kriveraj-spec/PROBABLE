"""LAB-33: cuantiles de z móviles (últimos 750 cerrados) frente a fijos en el pronóstico diario
(protocolo en investigacion/LAB33.md). Uso: uv run python -m herramientas.lab33"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from herramientas import pronostico_diario as pdx
from herramientas.lab4 import RAIZ
from herramientas.lab24 import prueba, winkler
from probable import pronostico as pn
from probable import stooq
from probable.lab7 import fred

FIN_CAL, PRUEBA, FIN = "2021-12-31", "2022-01-01", "2024-12-31"
VENTANA = 750


def cuantiles_moviles(z: pd.Series, h: int, ventana: int = VENTANA) -> pd.DataFrame:
    """En la fila t, cuantiles 5/95 % de los últimos `ventana` z con origen hasta t−h (resultado ya conocido en t)."""
    conocidos = z.shift(h)
    lo = conocidos.rolling(ventana, min_periods=ventana).quantile(0.05)
    hi = conocidos.rolling(ventana, min_periods=ventana).quantile(0.95)
    return pd.DataFrame({"lo": lo, "hi": hi})


def evaluar(activo: str, vix: pd.Series, h: int) -> pd.DataFrame:
    c = stooq.leer(activo)["cierre"]
    t = pn.tabla_z(c, pn.vol_propia(c) if activo in pdx.VOL_PROPIA else vix, h)
    lo_a, hi_a = np.quantile(t.loc[t.index <= FIN_CAL, "z"], [0.05, 0.95])
    m = cuantiles_moviles(t["z"], h)
    pr = t.loc[(t.index >= PRUEBA) & (t.index <= FIN)]
    mb = m.loc[pr.index]
    return pd.DataFrame({
        "wa": winkler(lo_a * pr.s, hi_a * pr.s, pr.r), "dentro_a": (pr.r >= lo_a * pr.s) & (pr.r <= hi_a * pr.s),
        "wb": winkler(mb.lo * pr.s, mb.hi * pr.s, pr.r), "dentro_b": (pr.r >= mb.lo * pr.s) & (pr.r <= mb.hi * pr.s),
    }, index=pr.index).dropna().assign(activo=activo)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    vix = fred("VIXCLS")
    d = pd.concat([evaluar(a, vix, 5) for a in pdx.ACTIVOS])
    h1 = prueba(d)
    por = d.groupby("activo")[["wa", "wb", "dentro_a", "dentro_b"]].mean().reindex(pdx.ACTIVOS)
    cob_b = d["dentro_b"].mean()
    adopta = h1["p"] < 0.05 and h1["diferencia"] > 0 and 0.87 <= cob_b <= 0.93
    cortos = []
    for h in (1, 2):
        e = pd.concat([evaluar(a, vix, h) for a in pdx.ACTIVOS])
        cortos.append(f"- A {h} sesión(es): puntaje A {e.wa.mean():.5f}, B {e.wb.mean():.5f}; cobertura A {100 * e.dentro_a.mean():.1f} %, "
                      f"B {100 * e.dentro_b.mean():.1f} %.")
    texto = ["# LAB-33 · resultados", "", "Generado por `herramientas/lab33.py` con el protocolo de la etiqueta `LAB-33`.", "",
             (f"Ventanas de prueba a 5 sesiones (2022–2024): {len(d)}. Puntaje medio A (fija) {d.wa.mean():.5f}, B (móvil) {d.wb.mean():.5f}. "
              f"Cobertura A {100 * d.dentro_a.mean():.1f} %, B {100 * cob_b:.1f} %."), "",
             "| activo | puntaje A | puntaje B | cobertura A | cobertura B |", "|---|---:|---:|---:|---:|",
             *[f"| {a} | {r.wa:.5f} | {r.wb:.5f} | {100 * r.dentro_a:.1f} % | {100 * r.dentro_b:.1f} % |" for a, r in por.iterrows()], "",
             *cortos, "",
             (f"- **H1, B frente a A:** diferencia {h1['diferencia']:.6f} (positiva: B mejor), IC 95 % {h1['ic95'][0]:.6f} a "
              f"{h1['ic95'][1]:.6f}, p = {h1['p']:.4f} con {h1['grupos']} conglomerados → **{'pasa' if h1['p'] < 0.05 else 'no pasa'}**."),
             f"- **Adopción:** {'sí' if adopta else 'no'}.", ""]
    (RAIZ / "investigacion" / "LAB33_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
