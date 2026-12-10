import numpy as np

from herramientas import lab35


def test_aci_ensancha_tras_fallos_y_no_mira_el_futuro():
    rng = np.random.default_rng(0)
    z_cal = rng.standard_normal(2000)
    n, h = 300, 5
    s = np.ones(n)
    r = rng.standard_normal(n) * 3  # mucho más disperso que la calibración: falla seguido
    d = lab35.simular(z_cal, s, r, h)
    assert (d.alfa.iloc[:h] == lab35.ALFA).all()  # nada se conoce antes de h
    assert d.alfa.iloc[-1] < lab35.ALFA  # tras fallar, α baja y el rango se ensancha
    assert (d.hi_b - d.lo_b).iloc[-1] > (d.hi_b - d.lo_b).iloc[0]
