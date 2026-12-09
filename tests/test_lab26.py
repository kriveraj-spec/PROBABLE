import numpy as np
import pandas as pd

from herramientas import lab26


def test_tabla_y_regla():
    filas = []
    for k, d in enumerate(pd.bdate_range("2024-01-02", periods=3)):
        for j in range(26):
            precio = 100.0 + (1 if j >= 1 else 0) * (k + 1) + (0.5 if j == 25 else 0)
            filas.append({"fecha": pd.Timestamp(d), "franja": j, "close": precio})
    d = lab26.tabla(pd.DataFrame(filas))
    assert len(d) == 2 and (d.r2 > 0).all()
    r = lab26.regla(d, 0.0002)
    assert np.allclose(r.neto, r.bruto - 0.0002)


def test_prueba_bootstrap():
    x = np.full(200, 0.001)
    assert lab26.prueba(x)["p"] == 0.0
