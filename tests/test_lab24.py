import numpy as np
import pandas as pd

from herramientas import lab24


def test_marcar_ventanas_de_reporte():
    s = pd.bdate_range("2024-01-01", periods=10)
    m = lab24.marcar(s, [s[5]], 1)
    assert list(np.flatnonzero(m)) == [4, 5]  # la sesión del 8-K o la siguiente
    m5 = lab24.marcar(s, [s[5]], 5)
    assert list(np.flatnonzero(m5)) == [0, 1, 2, 3, 4, 5]


def test_winkler_premia_rangos_angostos_que_aciertan():
    assert lab24.winkler(-1.0, 1.0, 0.0) == 2.0
    assert lab24.winkler(-1.0, 1.0, 2.0) == 2.0 + 2 / lab24.ALFA


def test_prueba_detecta_mejora():
    idx = pd.bdate_range("2022-01-03", periods=400)
    d = pd.DataFrame({"activo": "X", "wa": 1.0, "wb": 0.9}, index=idx)
    r = lab24.prueba(d)
    assert r["diferencia"] > 0 and r["p"] < 0.05
