import numpy as np
import pandas as pd

from herramientas import lab22


def test_z_expansiva_no_mira_adelante():
    x = pd.Series(np.arange(100.0))
    z = lab22.z_expansiva(x)
    x2 = x.copy()
    x2.iloc[80:] = 1e6
    assert z.iloc[:80].equals(lab22.z_expansiva(x2).iloc[:80])


def test_progresiva_aprende_un_rasgo_informativo():
    rng = np.random.default_rng(3)
    x = pd.DataFrame({"a": rng.normal(size=3000)})
    y = pd.Series((rng.random(3000) < 1 / (1 + np.exp(-(-2.5 + 1.5 * x["a"])))).astype(float))
    p = lab22.progresiva(x, y)
    assert p[x["a"] > 1].iloc[-200:].mean() > 3 * p[x["a"] < -1].iloc[-200:].mean()
