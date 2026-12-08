"""LAB-7 (investigacion/LAB7.md): predicción mensual del mercado con volatilidad implícita y
tasas. Uso: uv run python -m herramientas.lab7"""

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from probable import lab5, lab7
from probable import laboratorio as lab

MODELOS = lab7.SIMPLES + ["COMB"]
DISENO = (pd.Period("1996-01", "M"), pd.Period("2015-12", "M"))
VALIDACION = (pd.Period("2016-01", "M"), pd.Period("2024-12", "M"))


def tramo(pr: pd.DataFrame, periodo) -> pd.DataFrame:
    return pr.loc[(pr.index >= periodo[0]) & (pr.index <= periodo[1])]


def f_largo(pr: pd.DataFrame, modelos: list[str]) -> pd.DataFrame:
    filas = []
    for m in modelos:
        f = lab7.clark_west(pr, m)
        filas.append(pd.DataFrame({"estrategia": m, "sesion": [p.ordinal for p in f.index], "x": f.to_numpy()}))
    return pd.concat(filas, ignore_index=True)


def tabla(pr: pd.DataFrame, modelos: list[str], rf: pd.Series) -> pd.DataFrame:
    b = lab.bootstrap_max_t(f_largo(pr, modelos), bloque=3.0).set_index("estrategia")
    filas = {}
    for m in modelos:
        filas[m] = {"meses": int(pr[m].notna().sum()),
                    "R² OOS %": 100 * lab7.r2_oos(pr, m),
                    "t CW": b.at[m, "t"], "p bruto": b.at[m, "p_bruto"],
                    "p ajustado": b.at[m, "p_ajustado"], "p SPA": b.at[m, "p_spa"],
                    "CER anual %": 100 * lab7.valor_economico(pr, m, rf, lab5.COSTO_MERCADO)}
    return pd.DataFrame(filas).T


def md(t: pd.DataFrame) -> str:
    def celda(v) -> str:
        if isinstance(v, (bool, np.bool_)):
            return "sí" if v else "no"
        if isinstance(v, float):
            return "—" if np.isnan(v) else f"{v:.3f}"
        return str(v)
    filas = ["| | " + " | ".join(t.columns) + " |", "|---" * (len(t.columns) + 1) + "|"]
    filas += ["| " + str(i) + " | " + " | ".join(celda(v) for v in r) + " |" for i, r in t.iterrows()]
    return chr(10).join(filas)


def main() -> None:
    m = lab7.datos_mercado()
    df = lab7.mensual(m, lab7.fred("VIXCLS"), lab7.fred("VXVCLS"),
                      {s: lab7.fred(s) for s in ["GS10", "TB3MS", "BAA", "AAA"]})
    rf = m["rf"].groupby(m.index.to_period("M")).apply(lambda r: np.prod(1 + r) - 1)
    pr = lab7.pronosticos(df, DISENO[0])
    assert pr.index.max() <= pd.Period("2024-12", "M"), "prueba final sellada"

    d = tabla(tramo(pr, DISENO), MODELOS, rf)
    pasan = [x for x in MODELOS if d.at[x, "p ajustado"] < 0.05 and d.at[x, "R² OOS %"] > 0]
    texto = ["# LAB-7 · resultados", "",
             "Generado por `herramientas/lab7.py` con el protocolo de la etiqueta `LAB-7`.", "",
             f"## Diseño ({DISENO[0]} a {DISENO[1]})", "", md(d), "",
             f"Pasan el diseño (p ajustado < 0,05 y R² > 0): {', '.join(pasan) or 'ninguna'}.", ""]
    if pasan:
        k = len(pasan)
        v = tabla(tramo(pr, VALIDACION), pasan, rf)
        v["pasa"] = (v["p bruto"] < 0.05 / k) & (v["R² OOS %"] > 0)
        texto += [f"## Validación ({VALIDACION[0]} a {VALIDACION[1]}), umbral p < {0.05 / k:.4f}", "",
                  md(v), ""]
    else:
        texto += ["La validación no se abre: ninguna variante pasó el diseño.", ""]
    salida = RAIZ / "investigacion" / "LAB7_resultados.md"
    salida.write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
