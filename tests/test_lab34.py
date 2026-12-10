import numpy as np

from herramientas import lab34


def test_holm_y_mutaciones():
    assert np.allclose(lab34.holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])
    r = lab34.Regla("SPY", (("r1", "alto"),), "media", 4, 1, "todos")
    hijos = lab34.mutar(r)
    assert len(hijos) == 8 + 2 + 2 + 2 and len(set(hijos)) == len(hijos)
    assert len(lab34.rejilla()) == 16 * 5 * 2 * 3 * 3 * 2 * 3


def test_reality_check_sin_senal_no_es_significativo():
    rng = np.random.default_rng(0)
    m = rng.standard_normal((300, 200))
    _, p = lab34.reality_check(m, rng, reps=100)
    assert p > 0.05
    assert lab34.p_bloques(np.full(100, 0.01) + rng.normal(0, 1e-4, 100), rng, reps=200) < 0.01
