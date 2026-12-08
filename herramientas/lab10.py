"""LAB-10 (investigacion/LAB10.md): cartera de primas de riesgo contra solo acciones. Uso:
    uv run python -m herramientas.lab10"""

import sys

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab7 import md
from herramientas.lab8 import caida_maxima, contraste, tramo
from probable import lab10

DISENO = (pd.Period("1994-01", "M"), pd.Period("2009-12", "M"))
VALIDACION = (pd.Period("2010-01", "M"), pd.Period("2024-12", "M"))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    df, rot = lab10.primas()
    carteras = {v.nombre: lab10.cartera(df, lab10.pesos(df, v), rot)["neto"] for v in lab10.catalogo()}
    acciones = df["ACCIONES"]
    assert all(c.index.max() <= pd.Period("2024-12", "M") for c in carteras.values()), "prueba final sellada"

    def tabla(periodo, nombres):
        eq = tramo(acciones, periodo)
        x = {}
        for k in nombres:
            c = tramo(carteras[k], periodo)
            x[k] = c * (eq.std() / c.std()) - eq.reindex(c.index)
        b = contraste(x)
        filas = {"SOLO_ACCIONES": {"meses": len(eq), "neto anual %": 1200 * eq.mean(),
                                   "Sharpe": np.sqrt(12) * eq.mean() / eq.std(),
                                   "caída máx %": 100 * caida_maxima(eq), "peor mes %": 100 * eq.min()}}
        for k in nombres:
            c = tramo(carteras[k], periodo)
            filas[k] = {"meses": len(c), "neto anual %": 1200 * c.mean(), "Sharpe": np.sqrt(12) * c.mean() / c.std(),
                        "caída máx %": 100 * caida_maxima(c), "peor mes %": 100 * c.min(),
                        "t (Sharpe > acciones)": b.at[k, "t"], "p bruto": b.at[k, "p_bruto"],
                        "p ajustado": b.at[k, "p_ajustado"], "p SPA": b.at[k, "p_spa"]}
        return pd.DataFrame(filas).T

    nombres = [v.nombre for v in lab10.catalogo()]
    d = tabla(DISENO, nombres)
    dd_eq = d.at["SOLO_ACCIONES", "caída máx %"]
    pasan = [k for k in nombres if d.at[k, "p ajustado"] < 0.05 and d.at[k, "neto anual %"] > 0
             and d.at[k, "caída máx %"] > dd_eq]
    primas_d = tramo(df, DISENO)
    desc = pd.DataFrame({"anual %": 1200 * primas_d.mean(), "Sharpe": np.sqrt(12) * primas_d.mean() / primas_d.std(),
                         "peor mes %": 100 * primas_d.min(), "caída máx %": [100 * caida_maxima(primas_d[k]) for k in primas_d]})
    texto = ["# LAB-10 · resultados", "",
             "Generado por `herramientas/lab10.py` con el protocolo de la etiqueta `LAB-10`.", "",
             f"## Diseño ({DISENO[0]} a {DISENO[1]})", "", md(d), "",
             (f"Pasan el diseño (p ajustado < 0,05, exceso neto > 0 y caída menor que solo acciones): "
             f"{', '.join(pasan) or 'ninguna'}."), "",
             "### Primas por separado en el diseño (descriptivo)", "", md(desc), "",
             "Correlaciones en el diseño:", "", md(primas_d.corr()), ""]
    if pasan:
        k = len(pasan)
        v = tabla(VALIDACION, pasan)
        v["pasa"] = [None] + [bool(v.at[n, "p bruto"] < 0.05 / k and v.at[n, "neto anual %"] > 0) for n in pasan]
        texto += [f"## Validación ({VALIDACION[0]} a {VALIDACION[1]}), umbral p < {0.05 / k:.4f}", "", md(v), ""]
    else:
        texto += ["La validación no se abre: ninguna variante pasó el diseño.", ""]
    (RAIZ / "investigacion" / "LAB10_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
