"""Diagnósticos reproducibles de #233 y #237. No cambia el proceso nocturno."""

from datetime import date
from math import exp, log, sqrt
from unittest.mock import patch

import numpy as np
import pandas as pd

from probable import experimentador as ex


def mercado(cierres, anclas, coste=4e-4):
    with patch.object(ex, "calendarios", return_value={"fin_mes": anclas}):
        return ex.Mercado(cierres, {c: coste for c in cierres})


def frontera(salto):
    fechas = pd.bdate_range("2021-12-01", "2022-01-31").date
    precios = np.where(fechas < date(2022, 1, 1), 100.0, 100.0 + salto)
    t = date(2021, 12, 31)
    m = mercado(pd.DataFrame({"X": precios}, index=fechas), [t])
    e = ex.Espec("fin_mes", "X", 1, 5, "largo")
    return ex.medir(m, e, ex.DISENO, np.random.default_rng(233)).get("media_pb")


def suma_gamma(n=100000):
    # Para x>=n, gamma decrece. La integral desde n acota por encima
    # el resto de la serie y la integral desde n+1 lo acota por debajo.
    def integral(x):
        u = sqrt(log(x))
        return 2 * 0.07720838 * exp(-u) * (u**3 + 3 * u**2 + 6 * u + 6)

    suma = sum(ex.gamma(j) for j in range(1, n + 1))
    return suma + integral(n + 1), suma + integral(n)


def placebo_nulo(mundos=500):
    """Mismos 120 eventos y mismo ruido, variando sólo el solapamiento."""
    idx = pd.bdate_range("2022-01-03", "2024-12-31").date
    e = ex.Espec("fin_mes", "X", 0, 5, "largo")
    grupos = np.arange(10, 730, 30)[:, None]
    patrones = {"separados": np.arange(10, 730, 6), "solapados": (grupos + np.arange(5)).ravel()}
    rechazos = dict.fromkeys(patrones, 0)
    for i in range(mundos):
        rng = np.random.default_rng(233000 + i)
        precios = 100 * np.cumprod(1 + rng.normal(0, 0.01, len(idx)))
        m = mercado(pd.DataFrame({"X": precios}, index=idx), [])
        for nombre, pos in patrones.items():
            g = ex.ganancias(m, e, list(idx[pos]))
            p = ex.placebo(m, e, g, ex.VERIFICACION, np.random.default_rng(333000 + i))["p"]
            rechazos[nombre] += int(p < 0.05)
    return rechazos


if __name__ == "__main__":
    print("Diseño en pb con enero plano o +10 %:", frontera(0), frontera(10))
    print("Cotas gamma:", suma_gamma())
    print("Rechazos placebo al 5 % bajo nula de 500:", placebo_nulo())
