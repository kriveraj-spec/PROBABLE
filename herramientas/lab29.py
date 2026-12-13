"""LAB-29: volatilidad HAR logarítmica frente a la media exponencial de la varianza realizada (protocolo en investigacion/LAB29.md).
Uso: uv run python -m herramientas.lab29"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab24 import prueba, winkler
from herramientas.lab25 import ACTIVOS, FIN, FIN_CAL, PRUEBA, realizada, sesiones
from probable import pronostico as pn


def rv_diaria(s: pd.DataFrame) -> pd.Series:
    lr = np.log(s["close"])
    intra = (lr.groupby(s["fecha"]).diff() ** 2).groupby(s["fecha"]).sum()
    primera, ultima = lr.groupby(s["fecha"]).first(), lr.groupby(s["fecha"]).last()
    return (intra + (primera - ultima.shift(1)) ** 2).dropna()


def rasgos(rv: pd.Series) -> pd.DataFrame:
    lv = np.log(rv.clip(lower=1e-12))
    return pd.DataFrame({"d": lv, "w": np.log(rv.rolling(5).mean()), "m": np.log(rv.rolling(22).mean())})


def ajustar(rv: pd.Series, hasta: str = FIN_CAL) -> np.ndarray:
    x = rasgos(rv)
    y = x["d"].shift(-1)
    ok = x.notna().all(axis=1) & y.notna() & (x.index <= hasta)
    X = np.column_stack([np.ones(ok.sum()), x.loc[ok].to_numpy()])
    return np.linalg.lstsq(X, y.loc[ok].to_numpy(), rcond=None)[0]


def har(rv: pd.Series, b: np.ndarray) -> pd.Series:
    """σ anual en % pronosticada en t para t+1 (mismo convenio que la media exponencial)."""
    x = rasgos(rv)
    pron = b[0] + x.to_numpy() @ b[1:]
    return pd.Series(np.sqrt(252 * np.exp(pron)) * 100, index=rv.index)


def evaluar(simbolo: str) -> tuple[pd.DataFrame, np.ndarray]:
    s = sesiones(simbolo)
    cierre, sig_a = realizada(s)
    rv = rv_diaria(s)
    b = ajustar(rv)
    sig_b = har(rv, b)
    salida = []
    for nombre, sig in (("a", sig_a), ("b", sig_b)):
        t = pn.tabla_z(cierre, sig.dropna(), 1)
        cal = t.loc[t.index <= FIN_CAL]
        lo, hi = np.quantile(cal["z"], [0.05, 0.95])
        pr = t.loc[(t.index >= PRUEBA) & (t.index <= FIN)]
        salida.append(pd.DataFrame({f"w{nombre}": winkler(lo * pr.s, hi * pr.s, pr.r),
                                    f"dentro_{nombre}": (pr.r >= lo * pr.s) & (pr.r <= hi * pr.s)}, index=pr.index))
    return pd.concat(salida, axis=1, join="inner").dropna().assign(activo=simbolo), b


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    res = {a: evaluar(a) for a in ACTIVOS}
    d = pd.concat([r[0] for r in res.values()])
    h1 = prueba(d)
    por = d.groupby("activo")[["wa", "wb", "dentro_a", "dentro_b"]].mean().reindex(ACTIVOS)
    cob_b = d["dentro_b"].mean()
    adopta = h1["p"] < 0.05 and h1["diferencia"] > 0 and 0.87 <= cob_b <= 0.93
    texto = ["# LAB-29 · resultados", "", "Generado por `herramientas/lab29.py` con el protocolo de la etiqueta `LAB-29`.", "",
             (f"Ventanas de prueba a 1 sesión (2022–2024): {len(d)}. Puntaje medio A {d.wa.mean():.5f}, B {d.wb.mean():.5f}. "
              f"Cobertura A {100 * d.dentro_a.mean():.1f} %, B {100 * cob_b:.1f} %."), "",
             "| activo | puntaje A | puntaje B | cobertura A | cobertura B | b_día | b_semana | b_mes |",
             "|---|---:|---:|---:|---:|---:|---:|---:|",
             *[f"| {a} | {r.wa:.5f} | {r.wb:.5f} | {100 * r.dentro_a:.1f} % | {100 * r.dentro_b:.1f} % | "
               f"{res[a][1][1]:.2f} | {res[a][1][2]:.2f} | {res[a][1][3]:.2f} |" for a, r in por.iterrows()], "",
             (f"- **H1, B frente a A:** diferencia {h1['diferencia']:.6f} (positiva: B mejor), IC 95 % {h1['ic95'][0]:.6f} a "
              f"{h1['ic95'][1]:.6f}, p = {h1['p']:.4f} con {h1['grupos']} conglomerados → **{'pasa' if h1['p'] < 0.05 else 'no pasa'}**."),
             f"- **Adopción:** {'sí' if adopta else 'no'}.", ""]
    (RAIZ / "investigacion" / "LAB29_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
