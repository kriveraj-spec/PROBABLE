import numpy as np
import pandas as pd

from probable import escenarios


def _serie(n=600, semilla=3):
    rng = np.random.default_rng(semilla)
    vol = pd.Series(rng.choice([0.10, 0.40], n))
    y = pd.Series(rng.normal(0.005, 1.0, n) * vol / np.sqrt(12))
    return y, vol


def test_la_anchura_sigue_a_la_volatilidad_y_el_centro_no():
    y, vol = _serie()
    calma = escenarios.simular(y, vol, 0.10, n=5000)
    tension = escenarios.simular(y, vol, 0.40, n=5000)
    assert tension.std() > 1.5 * calma.std()
    assert abs(calma.mean() - tension.mean()) < 0.01


def test_reproducible_y_resumen_ordenado():
    y, vol = _serie()
    a = escenarios.simular(y, vol, None, n=2000, semilla=1)
    assert np.array_equal(a, escenarios.simular(y, vol, None, n=2000, semilla=1))
    r = escenarios.resumen(a)
    assert r["p5 %"] < r["mediana %"] < r["p95 %"]
