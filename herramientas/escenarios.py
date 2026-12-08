"""Valida el simulador de escenarios contra lo que de verdad pasó (1970–2024, fuera de muestra):
cobertura del intervalo 5–95 % y calibración de P(caída > 5 %), con y sin condicionar al régimen.
Uso: uv run python -m herramientas.escenarios"""

import sys

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab7 import md
from probable import contexto, escenarios

INICIO = pd.Period("1970-01", "M")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ind = contexto.indicadores()
    reg = contexto.regimenes(ind)["volatilidad"]
    vol = ind["vol"]
    filas = []
    for t in ind.index[(ind.index >= INICIO)]:
        if pd.isna(reg.get(t)):
            continue
        pasado = ind.index <= t - 1  # y_s = exceso de s+1, conocido en t
        for meses, col, lim in ((1, "sig_1m", -0.05), (3, "sig_3m", -0.10)):
            y = ind.at[t, col]
            if pd.isna(y):
                continue
            hist = ind.loc[pasado & (ind.index <= t - meses), col]
            for modo, hoy in (("volatilidad de hoy", vol[t]), ("sin condicionar", None)):
                # y a 3 meses ya viene acumulado (sig_3m), así que se remuestrea como un solo paso.
                s = escenarios.simular(hist, vol.reindex(hist.index), hoy, n=2000, semilla=t.ordinal)
                filas.append({"mes": t, "horizonte": f"{meses}m", "modo": modo, "y": y,
                              "dentro": float(np.quantile(s, 0.05) <= y <= np.quantile(s, 0.95)),
                              "p_caida": float((s < lim).mean()), "caida": float(y < lim)})
    bt = pd.DataFrame(filas)
    g = bt.groupby(["horizonte", "modo"])
    tabla = pd.DataFrame({
        "meses": g.size(),
        "cobertura 5–95 % (ideal 90)": 100 * g["dentro"].mean(),
        "P(caída) media prevista %": 100 * g["p_caida"].mean(),
        "caídas reales %": 100 * g["caida"].mean(),
        "Brier caída (menor es mejor)": g.apply(lambda d: ((d["p_caida"] - d["caida"]) ** 2).mean()),
    })
    # Cobertura por régimen: ¿el intervalo se ajusta en cada clase de volatilidad?
    bt["volatilidad"] = bt["mes"].map(reg)
    por = (100 * bt[bt["horizonte"] == "1m"].groupby(["volatilidad", "modo"])["dentro"].mean()).unstack()
    texto = ["# Validación del simulador de escenarios (B2)", "",
             "Generado por `herramientas/escenarios.py`. Cada mes de 1970–2024 se simulan 2.000 escenarios con datos solo del pasado y se compara con lo que ocurrió. Caída = exceso del mercado menor que −5 % a un mes o −10 % a tres meses.", "",
             md(tabla), "", "Cobertura del intervalo 5–95 % a un mes, por régimen de volatilidad (ideal 90):", "", md(por), ""]
    (RAIZ / "coordinacion" / "contexto" / "escenarios_validacion.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
