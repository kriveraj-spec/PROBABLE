"""LAB-30: VIX frente a la mezcla VIX + volatilidad realizada en 8 ETF de acciones (protocolo en investigacion/LAB30.md).
Uso: uv run python -m herramientas.lab30"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab24 import prueba, winkler
from herramientas.lab25 import FIN, FIN_CAL, PRUEBA, realizada, sesiones
from probable import intradia
from probable import pronostico as pn
from probable.lab7 import fred

ETF = ["SPY", "QQQ", "IWM", "DIA", "XLE", "XLF", "XLK", "XLV"]
PESO = 0.5


def mezcla(vix: pd.Series, rv: pd.Series) -> pd.Series:
    d = pd.concat({"v": vix, "r": rv}, axis=1).ffill().dropna()
    return PESO * d["v"] + (1 - PESO) * d["r"]


def evaluar(simbolo: str, vix: pd.Series) -> tuple[pd.DataFrame, dict]:
    s = sesiones(simbolo)
    cierre, rv = realizada(s)
    vix = vix.reindex(cierre.index).ffill()
    sigmas = {"a": vix.dropna(), "b": mezcla(vix, rv)}
    salida, dos = [], {}
    prf = intradia.perfil(s.loc[s["fecha"] <= FIN_CAL])
    for nombre, sig in sigmas.items():
        t = pn.tabla_z(cierre, sig, 1)
        lo, hi = np.quantile(t.loc[t.index <= FIN_CAL, "z"], [0.05, 0.95])
        pr = t.loc[(t.index >= PRUEBA) & (t.index <= FIN)]
        salida.append(pd.DataFrame({f"w{nombre}": winkler(lo * pr.s, hi * pr.s, pr.r),
                                    f"dentro_{nombre}": (pr.r >= lo * pr.s) & (pr.r <= hi * pr.s)}, index=pr.index))
        t2 = intradia.tabla(s, sig / 100, prf)
        cal2, pr2 = t2.loc[t2["fecha"] <= FIN_CAL], t2.loc[(t2["fecha"] >= PRUEBA) & (t2["fecha"] <= FIN)]
        lo2, hi2 = np.quantile(cal2["z"], [0.05, 0.95])
        dos[nombre] = (float(winkler(lo2 * pr2.s, hi2 * pr2.s, pr2.r).mean()),
                       float(((pr2.r >= lo2 * pr2.s) & (pr2.r <= hi2 * pr2.s)).mean()))
    return pd.concat(salida, axis=1, join="inner").dropna().assign(activo=simbolo), dos


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    vix = fred("VIXCLS")
    res = {a: evaluar(a, vix) for a in ETF}
    d = pd.concat([r[0] for r in res.values()])
    h1 = prueba(d)
    por = d.groupby("activo")[["wa", "wb", "dentro_a", "dentro_b"]].mean().reindex(ETF)
    cob_b = d["dentro_b"].mean()
    adopta = h1["p"] < 0.05 and h1["diferencia"] > 0 and 0.87 <= cob_b <= 0.93
    texto = ["# LAB-30 · resultados", "", "Generado por `herramientas/lab30.py` con el protocolo de la etiqueta `LAB-30`.", "",
             (f"Ventanas de prueba a 1 sesión (2022–2024): {len(d)}. Puntaje medio A (VIX) {d.wa.mean():.5f}, B (mezcla) {d.wb.mean():.5f}. "
              f"Cobertura A {100 * d.dentro_a.mean():.1f} %, B {100 * cob_b:.1f} %."), "",
             "| ETF | puntaje A | puntaje B | cobertura A | cobertura B | 2 h: puntaje A / B | 2 h: cobertura A / B |",
             "|---|---:|---:|---:|---:|---|---|",
             *[f"| {a} | {r.wa:.5f} | {r.wb:.5f} | {100 * r.dentro_a:.1f} % | {100 * r.dentro_b:.1f} % | "
               f"{res[a][1]['a'][0]:.5f} / {res[a][1]['b'][0]:.5f} | {100 * res[a][1]['a'][1]:.1f} / {100 * res[a][1]['b'][1]:.1f} % |"
               for a, r in por.iterrows()], "",
             (f"- **H1, B frente a A:** diferencia {h1['diferencia']:.6f} (positiva: B mejor), IC 95 % {h1['ic95'][0]:.6f} a "
              f"{h1['ic95'][1]:.6f}, p = {h1['p']:.4f} con {h1['grupos']} conglomerados → **{'pasa' if h1['p'] < 0.05 else 'no pasa'}**."),
             f"- **Adopción:** {'sí' if adopta else 'no'}.", ""]
    (RAIZ / "investigacion" / "LAB30_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
