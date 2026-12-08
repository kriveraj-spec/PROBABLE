"""LAB-13 (investigacion/LAB13.md): fábrica de tendencias. Uso:
    uv run python -m herramientas.lab13"""

import sys
import time

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab7 import md
from herramientas.lab8 import caida_maxima
from probable import fabrica, french, lab11
from probable import laboratorio as lab

DISENO = (pd.Timestamp("1995-01-01"), pd.Timestamp("2009-12-31"))
VALIDACION = (pd.Timestamp("2010-01-01"), pd.Timestamp("2024-12-31"))


def tabla(series, mercado, periodo):
    ini, fin = periodo
    x, filas = {}, {}
    for k, c in series.items():
        c = c.loc[ini:fin]
        eq = mercado.reindex(c.index).fillna(0.0)
        x[k] = c["neto"] * (eq.std() / c["neto"].std()) - eq
        filas[k] = {"neto anual %": 25200 * c["neto"].mean(), "costo anual %": 25200 * c["costo"].mean(),
                    "Sharpe": np.sqrt(252) * c["neto"].mean() / c["neto"].std(),
                    "corr. mercado": c["neto"].corr(eq), "caída máx %": 100 * caida_maxima(c["neto"])}
    largo = pd.concat([pd.DataFrame({"estrategia": k, "sesion": s.index.map(pd.Timestamp.toordinal),
                                     "x": s.to_numpy()}) for k, s in x.items()], ignore_index=True)
    b = lab.bootstrap_max_t(largo, bloque=10.0).set_index("estrategia")
    t = pd.DataFrame(filas).T
    for col, src in (("t", "t"), ("p bruto", "p_bruto"), ("p ajustado", "p_ajustado"), ("p SPA", "p_spa")):
        t[col] = b[src].reindex(t.index)
    return t.sort_values("t", ascending=False)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    assert VALIDACION[1] <= pd.Timestamp("2024-12-31"), "prueba final sellada"
    r, clase, costo = lab11.panel_diario()
    f = french.leer("F-F_Research_Data_Factors_daily_CSV.zip", None)
    rf, mercado = f["RF"], f["Mkt-RF"]
    p = fabrica.precios(r)
    reglas = fabrica.catalogo_tendencia()
    t0 = time.time()
    series = {g.nombre: fabrica.cartera(r, p, clase, costo, g, rf).loc[:VALIDACION[1]] for g in reglas}
    print(f"{len(series)} carteras en {time.time() - t0:.0f} s", flush=True)
    d = tabla(series, mercado, DISENO)
    eq = mercado.loc[DISENO[0]:DISENO[1]]
    ref = f"Mercado de EE. UU. en el diseño: {2520 * eq.mean() * 10:.2f} % anual, Sharpe {np.sqrt(252) * eq.mean() / eq.std():.2f}."
    pasan = [k for k in d.index if d.at[k, "p ajustado"] < 0.05 and d.at[k, "neto anual %"] > 0]
    meta = pd.DataFrame([{"regla": k, "familia": g.familia, "rebalanceo": g.rebalanceo, "ponderacion": g.ponderacion,
                          "universo": g.universo} for g in reglas for k in [g.nombre]]).set_index("regla")
    dd = d.join(meta)
    resumen = {c: dd.groupby(c)[["Sharpe", "t", "neto anual %", "costo anual %"]].mean()
               for c in ("familia", "rebalanceo", "ponderacion", "universo")}
    texto = ["# LAB-13 · resultados", "", "Generado por `herramientas/lab13.py` con el protocolo de la etiqueta `LAB-13`.",
             "", "## Diseño (1995–2009): 15 mejores de 198 por t", "", ref, "", md(d.head(15)), "",
             f"Pasan el diseño (p ajustado < 0,05 y neto > 0): {', '.join(pasan) or 'ninguna'}.", "",
             "### Promedios por dimensión (descriptivo)", ""]
    for c, tb in resumen.items():
        texto += [f"Por {c}:", "", md(tb), ""]
    if pasan:
        v = tabla({k: series[k] for k in pasan}, mercado, VALIDACION)
        k = len(pasan)
        v["pasa"] = [bool(v.at[n, "p bruto"] < 0.05 / k and v.at[n, "neto anual %"] > 0) for n in v.index]
        texto += [f"## Validación (2010–2024), umbral p < {0.05 / k:.4f}", "", md(v), ""]
    else:
        texto += ["La validación no se abre: ninguna regla pasó el diseño.", ""]
    (RAIZ / "investigacion" / "LAB13_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    d.to_csv(RAIZ / "salidas" / "lab13_diseno.csv")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
