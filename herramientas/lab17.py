"""LAB-17 (investigacion/LAB17.md): mercado de EE. UU. gestionado por volatilidad. Uso:
    uv run python -m herramientas.lab17"""

import sys

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab7 import md
from herramientas.lab8 import caida_maxima
from probable import french
from probable import laboratorio as lab

PERIODOS = {"diseño": ("1937-01", "1975-12"), "validación": ("1976-01", "2024-12")}
COSTO = 0.0003
LIMITE = 2.0


def mensual() -> pd.DataFrame:
    f = french.leer("F-F_Research_Data_Factors_daily_CSV.zip", None).loc[:"2024-12-31"]
    g = f.groupby(f.index.to_period("M"))
    total = g["Mkt-RF"].apply(lambda r: np.prod(1 + r) - 1)  # exceso diario compuesto: aproximación estándar
    return pd.DataFrame({"x": total, "vol": g["Mkt-RF"].std() * np.sqrt(252)})


def exposiciones(m: pd.DataFrame) -> pd.DataFrame:
    """Exposición para el mes t+1 con información hasta t (desplazada un mes)."""
    escala = m["vol"].rolling(120, min_periods=120).median()
    rel = m["vol"] / escala
    bajo = m["vol"].expanding(60).quantile(1 / 3)
    alto = m["vol"].expanding(60).quantile(2 / 3)
    tercil = pd.Series(np.where(m["vol"] <= bajo, 1.5, np.where(m["vol"] <= alto, 1.0, 0.5)), index=m.index)
    e = pd.DataFrame({"VAR": 1 / rel ** 2, "VOL": 1 / rel, "TERCIL": tercil.where(bajo.notna())})
    return e.where(escala.notna()).clip(0, LIMITE).shift(1)


def rendimientos(m: pd.DataFrame) -> pd.DataFrame:
    e = exposiciones(m)
    return e.mul(m["x"], axis=0) - COSTO * e.diff().abs()


def tabla(r: pd.DataFrame, mercado: pd.Series, ini: str, fin: str) -> pd.DataFrame:
    r, mk = r.loc[ini:fin].dropna(), mercado.loc[ini:fin]
    mk = mk.reindex(r.index)
    largo = pd.concat([pd.DataFrame({"estrategia": k, "sesion": range(len(r)),
                                     "x": (r[k] * mk.std() / r[k].std() - mk).to_numpy()}) for k in r], ignore_index=True)
    b = lab.bootstrap_max_t(largo, bloque=3.0).set_index("estrategia")
    filas = {k: {"Sharpe": np.sqrt(12) * r[k].mean() / r[k].std(), "a igual riesgo anual %": 1200 * (r[k] * mk.std() / r[k].std()).mean(),
                 "caída máx %": 100 * caida_maxima(r[k] * mk.std() / r[k].std()), "t": b.at[k, "t"],
                 "p bruto": b.at[k, "p_bruto"], "p ajustado": b.at[k, "p_ajustado"]} for k in r}
    filas["MERCADO"] = {"Sharpe": np.sqrt(12) * mk.mean() / mk.std(), "a igual riesgo anual %": 1200 * mk.mean(),
                        "caída máx %": 100 * caida_maxima(mk)}
    return pd.DataFrame(filas).T


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    m = mensual()
    r = rendimientos(m)
    d = tabla(r, m["x"], *PERIODOS["diseño"])
    pasan = [k for k in ("VAR", "VOL", "TERCIL") if d.at[k, "p ajustado"] < 0.05 and d.at[k, "t"] > 0]
    texto = ["# LAB-17 · resultados", "", "Generado por `herramientas/lab17.py` con el protocolo de la etiqueta `LAB-17`.", "",
             "## Diseño (1937–1975)", "", md(d), "", f"Pasan el diseño: {', '.join(pasan) or 'ninguna'}.", ""]
    if pasan:
        v = tabla(r[pasan], m["x"], *PERIODOS["validación"])
        v["pasa"] = [bool(k in pasan and v.at[k, "p bruto"] < 0.05 / len(pasan) and v.at[k, "t"] > 0) for k in v.index]
        texto += [f"## Validación (1976–2024), umbral p < {0.05 / len(pasan):.4f}", "", md(v), ""]
    else:
        texto.append("La validación no se abre: ninguna variante pasó el diseño.")
    (RAIZ / "investigacion" / "LAB17_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
