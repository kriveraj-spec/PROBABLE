import numpy as np
import pandas as pd

from herramientas import lab19


def test_exposiciones_por_curva():
    rho = pd.Series([0.85, 0.95, 1.05, 1.2, 0.9, 0.9, 0.9, 0.9, 0.9, 0.9],
                    index=pd.bdate_range("2010-01-01", periods=10))
    e = lab19.exposiciones(rho)
    assert e["CURVA"].tolist()[:4] == [1.0, 1.0, 0.0, 0.0]
    assert e["REBOTE"].tolist()[3:9] == [1.5] * 5 + [1.0]
    assert np.isclose(e["GRADUAL"].iloc[0], 1.25) and e["GRADUAL"].iloc[3] == 0.0
