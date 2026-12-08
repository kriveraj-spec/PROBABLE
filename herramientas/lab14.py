"""LAB-14 (investigacion/LAB14.md): tendencia lenta como complemento del mercado. Uso:
    uv run python -m herramientas.lab14"""

import sys

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab7 import md
from herramientas.lab8 import caida_maxima
from probable import fabrica, french, lab11
from probable import laboratorio as lab

PERIODOS = {"diseño": ("1995-01-01", "2009-12-31"), "validación": ("2010-01-01", "2024-12-31")}
REGLAS = [fabrica.Regla("mom", (250,), 20, "vol", "todos"), fabrica.Regla("cruce", (50, 200), 20, "vol", "todos"),
          fabrica.Regla("ruptura", (250,), 20, "vol", "todos")]


def combinacion(tendencia: pd.Series, mercado: pd.Series) -> pd.Series:
    """mercado + tendencia × σ_m/σ_t, con σ de los 252 días anteriores."""
    t = tendencia.reindex(mercado.index).fillna(0.0)
    escala = (mercado.rolling(252).std() / t.rolling(252).std()).shift(1)
    return mercado + escala * t


def evaluar(c: pd.Series, m: pd.Series, ini: str, fin: str) -> dict:
    c, m = c.loc[ini:fin].dropna(), m.loc[ini:fin]
    m = m.reindex(c.index)
    x = c * m.std() / c.std() - m
    b = lab.bootstrap_max_t(pd.DataFrame({"estrategia": "LAB-14", "sesion": range(len(x)), "x": x.to_numpy()}),
                            bloque=10.0)
    return {"t": float(b["t"].iloc[0]), "p": float(b["p_bruto"].iloc[0]), "exceso diario": float(x.mean()),
            "combinación anual % (a igual riesgo)": 25200 * float((c * m.std() / c.std()).mean()),
            "mercado anual %": 25200 * float(m.mean())}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    r, clase, costo = lab11.panel_diario()
    f = french.leer("F-F_Research_Data_Factors_daily_CSV.zip", None)
    mercado = f["Mkt-RF"].loc[:"2024-12-31"]
    p = fabrica.precios(r)
    w = sum(fabrica.pesos(r, p, clase, g) for g in REGLAS) / len(REGLAS)
    tend = lab11.rendimiento(w, r, costo, 20, f["RF"])["neto"].loc[:"2024-12-31"]
    comb = combinacion(tend, mercado)
    filas, desc = {}, {}
    for nombre, (ini, fin) in PERIODOS.items():
        filas[nombre] = evaluar(comb, mercado, ini, fin)
        for k, s in (("mercado", mercado), ("tendencia", tend), ("combinación", comb)):
            s = s.loc[ini:fin].dropna()
            desc[(nombre, k)] = {"Sharpe": np.sqrt(252) * s.mean() / s.std(), "caída máx %": 100 * caida_maxima(s),
                                 "corr. mercado": s.corr(mercado.reindex(s.index))}
        if nombre == "diseño" and not (filas[nombre]["p"] < 0.05 and filas[nombre]["exceso diario"] > 0):
            break
    res = pd.DataFrame(filas).T
    texto = ["# LAB-14 · resultados", "", "Generado por `herramientas/lab14.py` con el protocolo de la etiqueta `LAB-14`.", "",
             md(res), "", "Descriptivo por pata:", "", md(pd.DataFrame(desc).T), ""]
    if "validación" not in filas:
        texto.append("La validación no se abre: la combinación no pasó el diseño.")
    (RAIZ / "investigacion" / "LAB14_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
