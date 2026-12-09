import numpy as np
import pandas as pd

from herramientas import lab29


def test_har_recupera_persistencia():
    rng = np.random.default_rng(1)
    idx = pd.bdate_range("2016-01-01", periods=1500)
    lv = np.zeros(len(idx))
    for t in range(1, len(idx)):
        lv[t] = -9 * 0.1 + 0.9 * lv[t - 1] + 0.3 * rng.standard_normal()
    rv = pd.Series(np.exp(lv), index=idx)
    b = lab29.ajustar(rv, hasta="2030-01-01")
    assert b[1:].sum() > 0.7
    s = lab29.har(rv, b)
    assert s.notna().sum() > 1400 and (s.dropna() > 0).all()
