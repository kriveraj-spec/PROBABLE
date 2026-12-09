import numpy as np
import pandas as pd

from herramientas import lab20


def test_prueba_detecta_mejora_y_no_mejora():
    rng = np.random.default_rng(0)
    n = 2000
    desde = pd.date_range("2022-01-03 14:30", periods=n, freq="h", tz="UTC")
    y = (rng.random(n) < 0.05).astype(float)
    e = pd.DataFrame({"desde": desde, "caida": y, "buena": np.where(y == 1, 0.3, 0.03), "base": 0.05})
    r = lab20.prueba(e, "buena", "base")
    assert r["diferencia"] < 0 and r["p"] < 0.025 and r["ic95"][1] < 0
    assert lab20.prueba(e, "base", "base")["p"] == 1.0
