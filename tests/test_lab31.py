import numpy as np
import pandas as pd

from herramientas import lab31


def test_prueba_por_meses():
    idx = pd.date_range("2023-01-01", periods=120, freq="D")
    d = pd.DataFrame({"wa": 1.0, "wb": 0.9, "activo": "X"}, index=idx)
    r = lab31.prueba(d)
    assert r["grupos"] == 4 and np.isclose(r["diferencia"], 0.1) and r["p"] == 0.0
