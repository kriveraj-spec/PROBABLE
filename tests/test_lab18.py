import numpy as np
import pandas as pd

from herramientas import lab18


def test_banda_evita_cambios_chicos_y_vuelve_a_uno():
    s = pd.Series([np.nan, 0.6, 0.65, 0.8, 0.75, 1.0])
    assert lab18.con_banda(s).tolist()[1:] == [0.6, 0.6, 0.8, 0.8, 1.0]


def test_exposicion_solo_usa_el_pasado():
    idx = pd.bdate_range("1990-01-01", periods=600)
    rng = np.random.default_rng(3)
    d = pd.DataFrame({"x": rng.normal(0, 0.01, 600), "rf": 0.0}, index=idx)
    d["indice"] = (1 + d["x"]).cumprod()
    d["vix"] = 15 + 10 * rng.random(600)
    e = lab18.exposiciones(d, "1991-06-30")
    d2 = d.copy()
    d2.iloc[-1, d2.columns.get_loc("indice")] *= 2
    d2.iloc[-1, d2.columns.get_loc("vix")] = 80
    e2 = lab18.exposiciones(d2, "1991-06-30")
    pd.testing.assert_frame_equal(e.iloc[:-6], e2.iloc[:-6])
    assert e.iloc[:199].isna().all().all() and e.dropna().le(1).all().all()
