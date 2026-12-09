"""LAB-18 (investigacion/LAB18.md): cuenta del agente, tamaño por riesgo + tendencia.
Uso: uv run python -m herramientas.lab18"""

import sys

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab7 import md
from herramientas.lab17 import tabla
from probable import french
from probable import pronostico as pn
from probable.lab7 import fred

PERIODOS = {"diseño": ("1991-01", "2009-12"), "validación": ("2010-01", "2024-12")}
COSTO, BANDA = 0.0005, 0.10


def diario() -> pd.DataFrame:
    f = french.leer("F-F_Research_Data_Factors_daily_CSV.zip", None).loc[:"2024-12-31"]
    d = pd.DataFrame({"x": f["Mkt-RF"], "rf": f["RF"]})
    d["indice"] = (1 + d["x"] + d["rf"]).cumprod()
    d["vix"] = fred("VIXCLS").reindex(d.index).ffill(limit=3)
    return d.dropna(subset=["vix"])


def exposiciones(d: pd.DataFrame, fin_calibracion: str) -> pd.DataFrame:
    t = pn.tabla_z(d["indice"], d["vix"])
    q05 = np.quantile(t.loc[:fin_calibracion, "z"].iloc[:-pn.H], 0.05)  # sin rendimientos que crucen el corte
    tamano = (pn.PERDIDA_MAX / (-q05 * pn.escala(d["vix"]))).clip(upper=1.0)
    sobre = d["indice"] > d["indice"].rolling(200, min_periods=200).mean()
    valido = d["indice"].rolling(200, min_periods=200).mean().notna()
    e = pd.DataFrame({"TAMANO": tamano, "TENDENCIA": np.where(sobre, 1.0, 0.5),
                      "AGENTE": np.where(sobre, 1.0, tamano)}, index=d.index)
    return e.where(valido)


def con_banda(objetivo: pd.Series, banda: float = BANDA) -> pd.Series:
    actual, salida = np.nan, []
    for v in objetivo:
        if np.isnan(v):
            salida.append(np.nan)
            continue
        if np.isnan(actual) or abs(v - actual) >= banda or (v == 1.0 and actual != 1.0):
            actual = v
        salida.append(actual)
    return pd.Series(salida, index=objetivo.index)


def mensuales(d: pd.DataFrame, e: pd.DataFrame) -> pd.DataFrame:
    """Exceso mensual de cada variante: exposición decidida en d aplicada en d+1, menos costos."""
    r = {}
    for k in e:
        w = con_banda(e[k]).shift(1)
        r[k] = w * d["x"] - COSTO * w.diff().abs()
    r = pd.DataFrame(r)
    r["MERCADO"] = d["x"]
    r = r.dropna()
    return r.groupby(r.index.to_period("M")).apply(lambda g: (1 + g).prod() - 1)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    d = diario()
    m = mensuales(d, exposiciones(d, "2009-12-31"))
    variantes = ["TAMANO", "TENDENCIA", "AGENTE"]
    t = tabla(m[variantes], m["MERCADO"], *PERIODOS["diseño"])
    pasan = [k for k in variantes if t.at[k, "p ajustado"] < 0.05 and t.at[k, "t"] > 0]
    texto = ["# LAB-18 · resultados", "", "Generado por `herramientas/lab18.py` con el protocolo de la etiqueta `LAB-18`.", "",
             "## Diseño (1991–2009)", "", md(t), "", f"Pasan el diseño: {', '.join(pasan) or 'ninguna'}.", ""]
    if pasan:
        v = tabla(m[pasan], m["MERCADO"], *PERIODOS["validación"])
        v["pasa"] = [bool(k in pasan and v.at[k, "p bruto"] < 0.05 / len(pasan) and v.at[k, "t"] > 0) for k in v.index]
        texto += [f"## Validación (2010–2024), umbral p < {0.05 / len(pasan):.4f}", "", md(v), ""]
    else:
        texto.append("La validación no se abre: ninguna variante pasó el diseño.")
    (RAIZ / "investigacion" / "LAB18_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
