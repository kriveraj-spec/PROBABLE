import numpy as np

from herramientas import lab23


def test_cvar_y_prueba():
    r = np.linspace(-0.1, 0.1, 100)
    assert np.isclose(lab23.cvar(r), r[:5].mean())
    rng = np.random.default_rng(0)
    a = rng.normal(0, 0.03, 600)
    assert lab23.prueba(a, a / 2)["p"] < 0.05
    assert lab23.prueba(a, a)["p"] == 1.0
