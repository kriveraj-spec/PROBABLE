"""LAB-R11: la regla de Lewis Kelly no mira el futuro y con precios al azar no gana."""

import numpy as np
import pandas as pd
import pytest

from herramientas import labr11 as r


def _velas(c):
    o = np.r_[c[0], c[:-1]]
    return o, np.maximum(o, c) + 0.05, np.minimum(o, c) - 0.05, c


def _dibujo():
    # baja de 105 a 99 con un rebote en 101,5; sube fuerte, retrocede y sigue
    c = np.r_[np.full(120, 105.0), np.linspace(105, 101, 20), np.linspace(101.1, 101.6, 5), np.linspace(101.5, 99, 10),
              np.linspace(99.3, 104, 15), np.linspace(103.7, 99.8, 10), np.linspace(100, 109, 30)]
    return _velas(np.r_[c, np.full(r.DIA - len(c), 109.0)])


def test_reconoce_barrido_cambio_y_retroceso():
    v = _dibujo()
    j, precio, stop, meta = r.orden(*v, 100.0, 120, 300, lambda t: 1, lambda t: 108.0)
    assert stop == pytest.approx(98.95) and meta == 108.0 and stop < precio < 104 and 169 < j < 181
    assert r.sale(*v, j, stop, meta) == 108.0
    assert r.orden(*v, 100.0, 120, 300, lambda t: -1, lambda t: 108.0) is None  # contra la tendencia de 15 minutos
    assert r.orden(*v, 98.0, 120, 300, lambda t: 1, lambda t: 108.0) is None  # no rompe Asia
    w = [x.copy() for x in v]
    for x in w:
        x[j + 1:] = 50.0  # lo que pasa después de entrar no cambia la orden
    assert r.orden(*w, 100.0, 120, 300, lambda t: 1, lambda t: 108.0) == (j, precio, stop, meta)


def test_quien_entra_en_la_apertura_puede_ganar_en_ese_minuto():
    v = np.array([100.0, 100.0]), np.array([103.0, 100.0]), np.array([100.0, 98.0]), np.array([100.0, 98.5])
    assert r.sale(*v, 0, 99.0, 102.0, True) == 102.0 and r.sale(*v, 0, 99.0, 102.0) == 99.0


def test_la_estructura_de_15_no_mira_el_futuro():
    d = _azar(12)
    e = r.estructura(d)
    corte = e.index[600]
    pd.testing.assert_frame_equal(r.estructura(d[d.index < corte]), e[:corte], check_freq=False)
    assert set(e.lado.unique()) <= {-1.0, 0.0, 1.0}


def _azar(n=260, semilla=1):
    g = np.random.default_rng(semilla)
    i = pd.date_range("2015-06-01", periods=n * 1440, freq="min")
    x = 1.1 * np.exp(np.cumsum(g.normal(0, 5e-5, (len(i), 4)).ravel())).reshape(-1, 4)
    return pd.DataFrame({"o": x[:, 0], "h": x.max(1), "l": x.min(1), "c": x[:, 3]}, index=i)


def test_con_precios_al_azar_no_gana():
    ops = r.operar(_azar(800), "eurusd", np.random.default_rng(3))
    assert len(ops) > 40 and set(ops.regla) == set(r.VENTANAS)
    assert abs(ops.acierto.mean() - ops.esperado.mean()) < 4 * 0.5 / np.sqrt(len(ops))
    assert abs(ops.r.mean()) < 4 * ops.r.std() / np.sqrt(len(ops))
    res = {k: r.juicio(ops[ops.regla == k]) for k in r.VENTANAS}
    assert not any(r.veredicto(res).values()) and "K1" in r.informe(res, r.veredicto(res))
