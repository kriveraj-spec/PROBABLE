import numpy as np

from herramientas.lab37 import simular


def test_mezcla_arranca_a_medias_y_no_mira_adelante():
    rng = np.random.default_rng(1)
    z = rng.normal(size=500)
    s = np.full(200, 0.01)
    r = rng.normal(0, 0.02, 200)  # el doble de lo calibrado: la memoria debe ensanchar
    d = simular(z, s, r, 5)
    assert (d.w.iloc[:6] == 0.5).all()
    assert d.k.iloc[-1] > 1.2
    cambiado = r.copy()
    cambiado[150:] = 0.0
    e = simular(z, s, cambiado, 5)
    assert np.allclose(d.iloc[:155][["lo_b", "hi_b", "w"]], e.iloc[:155][["lo_b", "hi_b", "w"]])
