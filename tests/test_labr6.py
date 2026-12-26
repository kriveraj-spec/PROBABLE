import numpy as np
import pandas as pd
import pytest

from herramientas import labr6 as r6


def _series(semilla=0):
    f = pd.bdate_range("1990-01-02", "2024-12-31")
    g = np.random.default_rng(semilla)
    x = np.zeros(len(f))
    for i, golpe in enumerate(g.normal(0, 0.06, len(f))[1:], 1):
        x[i] = 0.98 * x[i - 1] + golpe
    vix = pd.Series(20 * np.exp(x), [d.date() for d in f])
    return vix, pd.Series(g.normal(0.0003, 0.01, len(f)), f)


def test_senal_tras_un_salto_de_volatilidad():
    v = pd.Series([20.0, 19.5, 20.0, 19.5, 20.0, 19.5, 20.0, 19.5, 30.0, 40.0, 41.0, 25.0], pd.bdate_range("2008-09-01", periods=12))
    s = r6.senal(v)
    assert list(np.flatnonzero(s)) == [8]


def test_azar_no_pasa_y_caida_plantada_si():
    vix, m = _series()
    assert not r6.veredicto(r6.medir_vix(vix, m))
    s = r6.senal(vix).to_numpy()
    m = m.copy()
    m.iloc[1:] -= 0.01 * s[:-1]  # el mercado cae 1 % el día siguiente a la señal
    d = r6.medir_vix(vix, m)
    assert r6.veredicto(d) and d["juicio"]["x"] == pytest.approx(100, abs=15)


def test_vixm_mide_el_dia_siguiente_e_informa():
    f = [d.date() for d in pd.bdate_range("2016-01-04", "2024-12-31")]
    c = pd.Series(50 * np.exp(np.cumsum(np.random.default_rng(3).normal(-0.0005, 0.02, len(f)))), f)
    v = r6.medir_vixm(c)
    assert v["2016–2024"]["n"] == v["2016–2021"]["n"] + v["2022–2024"]["n"] > 20
    d = r6.medir_vix(*_series())
    assert "no pasa" in r6.informe(d, v, False)
