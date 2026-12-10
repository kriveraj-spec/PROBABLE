"""LAB-36: mezcla VIX + realizada frente a solo el VIX, ambos con la escala aprendida como en vivo
(protocolo en investigacion/LAB36.md). Uso: uv run python -m herramientas.lab36"""

from __future__ import annotations

import sys

import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab24 import prueba
from herramientas.lab25 import FIN, FIN_CAL, PRUEBA, realizada, sesiones
from herramientas.lab30 import ETF, mezcla
from herramientas.lab35 import simular
from probable import pronostico as pn
from probable.lab7 import fred


def evaluar(simbolo: str, vix: pd.Series, h: int) -> pd.DataFrame:
    cierre, rv = realizada(sesiones(simbolo))
    v = vix.reindex(cierre.index).ffill()
    partes = []
    for nombre, sig in (("a", v.dropna()), ("b", mezcla(v, rv))):
        t = pn.tabla_z(cierre, sig, h)
        pr = t.loc[(t.index >= PRUEBA) & (t.index <= FIN)]
        s = simular(t.loc[t.index <= FIN_CAL, "z"].to_numpy(), pr.s.to_numpy(), pr.r.to_numpy(), h)
        s.index = pr.index
        partes.append(s[["wa", "dentro_a"]].rename(columns={"wa": f"w{nombre}", "dentro_a": f"dentro_{nombre}"}))
    return pd.concat(partes, axis=1, join="inner").dropna().assign(activo=simbolo)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    vix = fred("VIXCLS")
    d = pd.concat([evaluar(a, vix, 5) for a in ETF])
    h1 = prueba(d)
    cob_b = d["dentro_b"].mean()
    adopta = h1["p"] < 0.05 and h1["diferencia"] > 0 and 0.87 <= cob_b <= 0.93
    por = d.groupby("activo")[["wa", "wb", "dentro_a", "dentro_b"]].mean().reindex(ETF)
    cortos = []
    for h in (1, 2):
        e = pd.concat([evaluar(a, vix, h) for a in ETF])
        cortos.append(f"- A {h} sesión(es): puntaje A {e.wa.mean():.5f}, B {e.wb.mean():.5f}; cobertura A {100 * e.dentro_a.mean():.1f} %, "
                      f"B {100 * e.dentro_b.mean():.1f} %.")
    texto = ["# LAB-36 · resultados", "", "Generado por `herramientas/lab36.py` con el protocolo de la etiqueta `LAB-36`.", "",
             (f"Ventanas a 5 sesiones (2022–2024): {len(d)}. Puntaje medio A (VIX) {d.wa.mean():.5f}, B (mezcla) {d.wb.mean():.5f}, "
              f"ambos con la escala aprendida. Cobertura A {100 * d.dentro_a.mean():.1f} %, B {100 * cob_b:.1f} %."), "",
             "| activo | puntaje A | puntaje B | cobertura A | cobertura B |", "|---|---:|---:|---:|---:|",
             *[f"| {a} | {r.wa:.5f} | {r.wb:.5f} | {100 * r.dentro_a:.1f} % | {100 * r.dentro_b:.1f} % |" for a, r in por.iterrows()], "",
             *cortos, "",
             (f"- **H1, B frente a A:** diferencia {h1['diferencia']:.6f} (positiva: B mejor), IC 95 % {h1['ic95'][0]:.6f} a "
              f"{h1['ic95'][1]:.6f}, p = {h1['p']:.4f} con {h1['grupos']} conglomerados → **{'pasa' if h1['p'] < 0.05 else 'no pasa'}**."),
             f"- **Adopción:** {'sí' if adopta else 'no'}.", ""]
    (RAIZ / "investigacion" / "LAB36_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
