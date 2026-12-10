import numpy as np
import pandas as pd

from herramientas import lab33


def test_cuantiles_moviles_no_miran_el_futuro():
    z = pd.Series(np.arange(1000, dtype=float))
    m = lab33.cuantiles_moviles(z, h=5, ventana=100)
    # en t=200 solo se conocen los z de origen hasta 195: ventana 96..195
    assert np.isclose(m.at[200, "hi"], np.quantile(np.arange(96, 196), 0.95))
    assert m["lo"].iloc[:104].isna().all()
