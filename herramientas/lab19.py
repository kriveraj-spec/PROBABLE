"""LAB-19 (investigacion/LAB19.md): estructura del VIX para el mercado de los próximos días.
Uso: uv run python -m herramientas.lab19"""

import sys

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab7 import md
from herramientas.lab17 import tabla
from herramientas.lab18 import diario, mensuales
from probable.lab7 import fred

PERIODOS = {"diseño": ("2008-01", "2015-12"), "validación": ("2016-01", "2024-12")}
VARIANTES = ["CURVA", "REBOTE", "GRADUAL"]


def exposiciones(rho: pd.Series) -> pd.DataFrame:
    """Exposición decidida al cierre de d con ρ_d (se aplica en d+1 dentro de `mensuales`)."""
    panico = (rho > 1.15).astype(float).rolling(5, min_periods=1).max().astype(bool)
    e = pd.DataFrame({"CURVA": np.where(rho < 1, 1.0, 0.0),
                      "REBOTE": np.where(panico, 1.5, 1.0),
                      "GRADUAL": np.clip(1 + 5 * (0.9 - rho), 0, 1.5)}, index=rho.index)
    return e.where(rho.notna())


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    d = diario()
    rho = (d["vix"] / fred("VXVCLS").reindex(d.index).ffill(limit=3)).loc["2008-01-01":]
    d = d.loc[rho.index]
    m = mensuales(d, exposiciones(rho))
    t = tabla(m[VARIANTES], m["MERCADO"], *PERIODOS["diseño"])
    pasan = [k for k in VARIANTES if t.at[k, "p ajustado"] < 0.05 and t.at[k, "t"] > 0]
    texto = ["# LAB-19 · resultados", "", "Generado por `herramientas/lab19.py` con el protocolo de la etiqueta `LAB-19`.", "",
             "## Diseño (2008–2015)", "", md(t), "", f"Pasan el diseño: {', '.join(pasan) or 'ninguna'}.", ""]
    if pasan:
        v = tabla(m[pasan], m["MERCADO"], *PERIODOS["validación"])
        v["pasa"] = [bool(k in pasan and v.at[k, "p bruto"] < 0.05 / len(pasan) and v.at[k, "t"] > 0) for k in v.index]
        texto += [f"## Validación (2016–2024), umbral p < {0.05 / len(pasan):.4f}", "", md(v), ""]
    else:
        texto.append("La validación no se abre: ninguna variante pasó el diseño.")
    (RAIZ / "investigacion" / "LAB19_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
