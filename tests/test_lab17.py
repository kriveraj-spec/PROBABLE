import numpy as np
import pandas as pd

from herramientas import lab17


def _m(n=400, semilla=2):
    rng = np.random.default_rng(semilla)
    idx = pd.period_range("1930-01", periods=n, freq="M")
    vol = pd.Series(np.exp(rng.normal(np.log(0.15), 0.3, n)), index=idx)
    return pd.DataFrame({"x": rng.normal(0.005, 1, n) * vol / np.sqrt(12), "vol": vol})


def test_exposicion_solo_usa_el_pasado_y_respeta_limites():
    m = _m()
    e = lab17.exposiciones(m)
    m2 = m.copy()
    m2.iloc[-1] = [0.5, 3.0]
    pd.testing.assert_frame_equal(e.iloc[:-1], lab17.exposiciones(m2).iloc[:-1])
    assert e.min().min() >= 0 and e.max().max() <= lab17.LIMITE
    assert e.iloc[:120].isna().all().all()


def test_mas_volatilidad_menos_exposicion():
    m = _m()
    e = lab17.exposiciones(m).dropna()
    v = m["vol"].shift(1).reindex(e.index)
    assert e["VAR"].corr(v) < -0.5 and e["VOL"].corr(v) < -0.5
