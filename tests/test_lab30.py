import pandas as pd

from herramientas import lab30


def test_mezcla_promedia_y_rellena():
    idx = pd.bdate_range("2022-01-03", periods=3)
    vix = pd.Series([20.0, None, 30.0], index=idx)
    rv = pd.Series([10.0, 12.0, 14.0], index=idx)
    m = lab30.mezcla(vix, rv)
    assert list(m.round(6)) == [15.0, 16.0, 22.0]
