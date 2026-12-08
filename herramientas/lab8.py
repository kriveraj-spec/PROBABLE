"""LAB-8 (investigacion/LAB8.md): seguimiento de tendencia en 16 mercados. Uso:
    uv run python -m herramientas.lab8"""

import sys

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab7 import md
from probable import lab8
from probable import laboratorio as lab

DISENO = (pd.Period("1975-01", "M"), pd.Period("2009-12", "M"))
VALIDACION = (pd.Period("2010-01", "M"), pd.Period("2024-12", "M"))
CLASES = {"acciones": ["ACC_EEUU", *lab8.REGIONES], "divisas": list(lab8.DIVISAS),
          "petróleo": ["PETROLEO_WTI"], "bonos": list(lab8.BONOS)}


def tramo(s, periodo):
    return s.loc[(s.index >= periodo[0]) & (s.index <= periodo[1])]


def caida_maxima(r: pd.Series) -> float:
    v = (1 + r).cumprod()
    return float((v / v.cummax() - 1).min())


def describir(c: pd.DataFrame, pas: pd.Series) -> dict:
    neto = c["neto"]
    x = pas.reindex(neto.index)
    beta, alfa = np.polyfit(x, neto, 1)
    return {"meses": len(neto), "neto anual %": 1200 * neto.mean(), "costo anual %": 1200 * c["costo"].mean(),
            "Sharpe": np.sqrt(12) * neto.mean() / neto.std(), "caída máx %": 100 * caida_maxima(neto),
            "alfa anual %": 1200 * alfa, "beta pasiva": beta}


def contraste(series: dict[str, pd.Series]) -> pd.DataFrame:
    largo = pd.concat([pd.DataFrame({"estrategia": k, "sesion": [p.ordinal for p in s.index], "x": s.to_numpy()})
                       for k, s in series.items()], ignore_index=True)
    return lab.bootstrap_max_t(largo, bloque=3.0).set_index("estrategia")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    r = lab8.universo()
    pas = lab8.cartera(r, lab8.pasiva(r))["neto"]
    carteras = {v.nombre: lab8.cartera(r, lab8.pesos(r, v)) for v in lab8.catalogo()}
    assert all(c.index.max() <= lab8.CORTE for c in carteras.values()), "prueba final sellada"

    def tabla(periodo, nombres):
        b = contraste({k: tramo(carteras[k]["neto"], periodo) for k in nombres})
        filas = {}
        for k in nombres:
            c = tramo(carteras[k], periodo)
            filas[k] = {**describir(c, pas), "t": b.at[k, "t"], "p bruto": b.at[k, "p_bruto"],
                        "p ajustado": b.at[k, "p_ajustado"], "p SPA": b.at[k, "p_spa"]}
        return pd.DataFrame(filas).T

    nombres = [v.nombre for v in lab8.catalogo()]
    d = tabla(DISENO, nombres)
    pasan = [k for k in nombres if d.at[k, "p ajustado"] < 0.05]
    texto = ["# LAB-8 · resultados", "",
             "Generado por `herramientas/lab8.py` con el protocolo de la etiqueta `LAB-8`.", "",
             f"## Diseño ({DISENO[0]} a {DISENO[1]})", "", md(d), "",
             f"Pasan el diseño (p ajustado < 0,05): {', '.join(pasan) or 'ninguna'}.", "",
             "### Descriptivo del diseño: rendimiento neto anual % por clase de activo (TSMOM_12)", ""]
    v12 = next(v for v in lab8.catalogo() if v.nombre == "TSMOM_12")
    w = lab8.pesos(r, v12)
    por_clase = {}
    for clase, cols in CLASES.items():
        c = tramo(lab8.cartera(r[cols], w[cols]), DISENO)
        por_clase[clase] = {"meses": len(c), "neto anual %": 1200 * c["neto"].mean(),
                            "Sharpe": np.sqrt(12) * c["neto"].mean() / c["neto"].std()}
    texto += [md(pd.DataFrame(por_clase).T), ""]
    if pasan:
        k = len(pasan)
        v = tabla(VALIDACION, pasan)
        v["pasa"] = v["p bruto"] < 0.05 / k
        texto += [f"## Validación ({VALIDACION[0]} a {VALIDACION[1]}), umbral p < {0.05 / k:.4f}", "", md(v), ""]
    else:
        texto += ["La validación no se abre: ninguna variante pasó el diseño.", ""]
    (RAIZ / "investigacion" / "LAB8_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
