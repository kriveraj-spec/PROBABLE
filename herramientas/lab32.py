"""LAB-32: mezcla VIX + realizada frente a solo el VIX a 5 sesiones en 8 ETF de acciones (protocolo en investigacion/LAB32.md).
Uso: uv run python -m herramientas.lab32"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab24 import prueba, winkler
from herramientas.lab25 import FIN, FIN_CAL, PRUEBA, realizada, sesiones
from herramientas.lab30 import ETF, mezcla
from probable import pronostico as pn
from probable.lab7 import fred

H = 5


def evaluar(simbolo: str, vix: pd.Series, h: int = H) -> pd.DataFrame:
    cierre, rv = realizada(sesiones(simbolo))
    v = vix.reindex(cierre.index).ffill()
    salida = []
    for nombre, sig in (("a", v.dropna()), ("b", mezcla(v, rv))):
        t = pn.tabla_z(cierre, sig, h)
        lo, hi = np.quantile(t.loc[t.index <= FIN_CAL, "z"], [0.05, 0.95])
        pr = t.loc[(t.index >= PRUEBA) & (t.index <= FIN)]
        salida.append(pd.DataFrame({f"w{nombre}": winkler(lo * pr.s, hi * pr.s, pr.r),
                                    f"dentro_{nombre}": (pr.r >= lo * pr.s) & (pr.r <= hi * pr.s)}, index=pr.index))
    return pd.concat(salida, axis=1, join="inner").dropna().assign(activo=simbolo)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    vix = fred("VIXCLS")
    d = pd.concat([evaluar(a, vix) for a in ETF])
    h1 = prueba(d)
    por = d.groupby("activo")[["wa", "wb", "dentro_a", "dentro_b"]].mean().reindex(ETF)
    cob_b = d["dentro_b"].mean()
    adopta = h1["p"] < 0.05 and h1["diferencia"] > 0 and 0.87 <= cob_b <= 0.93
    texto = ["# LAB-32 · resultados", "", "Generado por `herramientas/lab32.py` con el protocolo de la etiqueta `LAB-32`.", "",
             (f"Ventanas de prueba a 5 sesiones (2022–2024): {len(d)}. Puntaje medio A (VIX) {d.wa.mean():.5f}, B (mezcla) {d.wb.mean():.5f}. "
              f"Cobertura A {100 * d.dentro_a.mean():.1f} %, B {100 * cob_b:.1f} %."), "",
             "| ETF | puntaje A | puntaje B | cobertura A | cobertura B |", "|---|---:|---:|---:|---:|",
             *[f"| {a} | {r.wa:.5f} | {r.wb:.5f} | {100 * r.dentro_a:.1f} % | {100 * r.dentro_b:.1f} % |" for a, r in por.iterrows()], "",
             (f"- **H1, B frente a A:** diferencia {h1['diferencia']:.6f} (positiva: B mejor), IC 95 % {h1['ic95'][0]:.6f} a "
              f"{h1['ic95'][1]:.6f}, p = {h1['p']:.4f} con {h1['grupos']} conglomerados → **{'pasa' if h1['p'] < 0.05 else 'no pasa'}**."),
             f"- **Adopción:** {'sí' if adopta else 'no'}.", ""]
    (RAIZ / "investigacion" / "LAB32_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
