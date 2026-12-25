import numpy as np
import pandas as pd
import pytest

from herramientas import revision_cx04 as rc


def _panel(n=60):
    d = pd.bdate_range("2020-01-01", periods=n)
    x = 100 * np.exp(-0.01 * np.arange(n) + 0.002 * (np.arange(n) % 2))
    return pd.DataFrame({"GLD": x, "SPY": np.linspace(100, 150, n), "TLT": x}, index=d)


def test_la_alerta_no_mira_el_cierre_de_hoy():
    c = _panel()
    a, spy = rc.refugios_caen(c)
    assert not a[:21].any() and a[21:].all() and not spy.any()
    c.iloc[40, 0] = 1e6
    assert rc.refugios_caen(c)[0][40]


def test_cuenta_cobra_al_entrar_y_al_salir():
    v = rc.cuenta(np.array([1, 0, 1]), np.zeros(3))
    assert v[-1] == pytest.approx((1 - rc.LADO) ** 4)


def test_memoria_solo_usa_salidas_terminadas():
    fuera = np.zeros(40, bool)
    fuera[[3, 7, 11, 15, 19, 23]] = True
    spy = np.linspace(200, 100, 40)  # salir siempre ahorra
    w = rc.con_memoria(fuera, spy)
    assert list(np.flatnonzero(w == 0)) == [23]


def test_meses_parecidos_necesitan_tres_casos():
    d = pd.bdate_range("2020-01-01", "2020-07-31")
    x = pd.Series(np.linspace(200, 100, len(d)), index=d)
    w = rc.con_meses(pd.DataFrame({"GLD": x, "SPY": x, "TLT": x}), {})
    assert w[d.get_loc("2020-05-29")] == 1 and w[d.get_loc("2020-06-02")] == 0


def test_tamano_no_mira_la_vispera_y_baja_tras_un_susto():
    r = np.random.default_rng(2).normal(0, 0.004, 400)
    malo = r.copy()
    malo[299:] = -0.05
    a, b = rc.tamanos(r), rc.tamanos(malo)
    assert np.array_equal(a[:301], b[:301], equal_nan=True)  # el peso del día 300 solo usa hasta el 298
    assert b[310] < a[310]


def test_deriva_con_peso_entero_es_comprar_y_mantener():
    r = np.array([0.1, -0.05, 0.02])
    assert np.isclose(rc.cuenta_con_deriva(np.ones(3), r)[-1], np.prod(1 + r) * (1 - rc.LADO) ** 2)
