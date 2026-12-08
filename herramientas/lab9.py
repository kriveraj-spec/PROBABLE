"""LAB-9 (investigacion/LAB9.md): aprendizaje automático walk-forward en 16 mercados. Uso:
    uv run python -m herramientas.lab9"""

import sys

import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab7 import md
from herramientas.lab8 import contraste, describir, tramo
from probable import lab7, lab8, lab9

DISENO = (pd.Period("1990-01", "M"), pd.Period("2009-12", "M"))
VALIDACION = (pd.Period("2010-01", "M"), pd.Period("2024-12", "M"))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    r = lab8.universo()
    m = lab7.mensual(lab7.datos_mercado(), lab7.fred("VIXCLS"), lab7.fred("VXVCLS"),
                     {s: lab7.fred(s) for s in ["GS10", "TB3MS", "BAA", "AAA"]})
    pr = lab9.walk_forward(lab9.rasgos(r, m), DISENO[0], VALIDACION[1])
    assert (pr["mes"] + 1).max() <= lab8.CORTE, "prueba final sellada"
    pas = lab8.cartera(r, lab8.pasiva(r))["neto"]
    comb = lab8.cartera(r, lab8.pesos(r, next(v for v in lab8.catalogo() if v.nombre == "TSMOM_COMB")))["neto"]
    carteras = {v: lab8.cartera(r, lab9.pesos(pr, v).reindex(columns=r.columns)) for v in lab9.VARIANTES}

    def tabla(periodo, nombres):
        b = contraste({k: tramo(carteras[k]["neto"], periodo) for k in nombres})
        filas = {}
        for k in nombres:
            c = tramo(carteras[k], periodo)
            filas[k] = {**describir(c, pas), "corr TSMOM_COMB": c["neto"].corr(comb.reindex(c.index)),
                        "t": b.at[k, "t"], "p bruto": b.at[k, "p_bruto"],
                        "p ajustado": b.at[k, "p_ajustado"], "p SPA": b.at[k, "p_spa"]}
        return pd.DataFrame(filas).T

    d = tabla(DISENO, lab9.VARIANTES)
    pasan = [k for k in lab9.VARIANTES if d.at[k, "p ajustado"] < 0.05]
    # Pesos del ridge del último entrenamiento del diseño (descriptivo).
    t = lab9.rasgos(r, m)
    ent = t.loc[(t["mes"] + 1 <= DISENO[1] - 1) & t["y"].notna()]
    ridge = lab9.modelos()["RIDGE"]().fit(ent[lab9.COLUMNAS], ent["y"])
    coef = pd.DataFrame({"peso estandarizado": ridge[-1].coef_}, index=lab9.COLUMNAS)
    texto = ["# LAB-9 · resultados", "",
             "Generado por `herramientas/lab9.py` con el protocolo de la etiqueta `LAB-9`.", "",
             f"## Diseño ({DISENO[0]} a {DISENO[1]}, pronósticos fuera de muestra)", "", md(d), "",
             f"Pasan el diseño (p ajustado < 0,05): {', '.join(pasan) or 'ninguna'}.", "",
             "### Pesos del ridge entrenado hasta 2009 (descriptivo)", "", md(coef), ""]
    if pasan:
        k = len(pasan)
        v = tabla(VALIDACION, pasan)
        v["pasa"] = v["p bruto"] < 0.05 / k
        texto += [f"## Validación ({VALIDACION[0]} a {VALIDACION[1]}), umbral p < {0.05 / k:.4f}", "", md(v), ""]
    else:
        texto += ["La validación no se abre: ninguna variante pasó el diseño.", ""]
    (RAIZ / "investigacion" / "LAB9_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
