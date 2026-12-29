import numpy as np

from herramientas import labmc4 as l4
from probable import miles as mi


def test_el_doble_gana_el_doble_menos_el_prestamo():
    r, uso = np.full((1, 1), 0.01), np.full((1, 1), 0.8)
    assert np.isclose(l4.rinde(r, uso, 1.0), 0.01)  # sin pasar de lo propio no hay préstamo
    assert np.isclose(l4.rinde(r, uso, 2.0), 0.02 - 0.6 * l4.TASA)
    assert l4.rinde(np.full((1, 1), -0.5), uso, 3.0) == -1  # nadie pierde más de lo que tiene


def test_una_cuenta_quebrada_no_revive():
    y = np.array([[0.1, 0.1], [-0.95, -0.2], [5.0, 0.5]])
    fin, quebro, cae = l4.recorrido(y)
    assert quebro.tolist() == [True, False] and np.isclose(fin[0], 1.1 * 0.05) and np.isclose(fin[1], 1.1 * 0.8 * 1.5)
    assert np.isclose(cae[0], -0.95) and np.isclose(cae[1], -0.2)


def test_la_escalera_solo_sube_despues_de_ganar_y_no_ve_el_futuro():
    rng = np.random.default_rng(1)
    r = np.c_[rng.normal(0.004, 0.01, 400), rng.normal(-0.004, 0.01, 400)]
    x = l4.escalera(r)
    assert (x[: l4.MIRA] == 1).all() and (x[l4.MIRA :, 0] == 3).mean() > 0.9 and (x[:, 1] == 1).all()
    otra = r.copy()
    otra[300:] = -1.0
    assert (l4.escalera(otra)[:301] == x[:301]).all()


def test_el_informe_se_escribe_y_el_azar_no_pasa():
    rng = np.random.default_rng(2)
    T, N = 500, 300
    r, ops = rng.normal(-1e-4, 0.01, (T, N)), np.full((T, N), 5.0)
    li, pasa = l4.mundo("azar", r, np.full((T, N), 0.9), rng.normal(0, 0.01, T), ops, np.arange(N) >= 200, 200)
    assert not pasa and any(x.startswith("| escalera | con razones") for x in li)
    p, _ = l4.cartera(r[200:], r[200:], np.arange(30).reshape(15, 2))
    assert np.isclose(p[mi.RONDA, 0], r[200 + mi.RONDA, [2, 3]].mean())


def test_despues_de_quebrar_la_serie_no_sigue_ganando():
    y = np.array([0.1, -0.95, 5.0, 5.0])
    assert np.allclose(l4.crecimiento(y), [np.log(1.1), np.log(0.05), 0, 0])
    assert np.allclose(l4.crecimiento(y[2:]), np.log(6))


def test_el_prestamo_de_las_coins_se_reparte_en_365_dias():
    r, uso = np.zeros((365, 1)), np.ones((365, 1))
    assert np.isclose(-l4.rinde(r, uso, 2.0, l4.INTERES / 365).sum(), l4.INTERES)
