import numpy as np
import pandas as pd

from herramientas import lab21


def test_prueba_por_bloques_detecta_mejora():
    rng = np.random.default_rng(1)
    y = (rng.random(600) < 0.1).astype(float)
    d = pd.DataFrame({"caida": y, "bueno": np.where(y == 1, 0.4, 0.05), "malo": 0.1})
    r = lab21.prueba(d, "bueno", "malo")
    assert r["diferencia"] < 0 and r["p"] < 0.05
    assert lab21.prueba(d, "malo", "malo")["p"] == 1.0
