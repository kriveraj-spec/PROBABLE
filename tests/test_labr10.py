import numpy as np
import pandas as pd
import pytest

from herramientas import labr10 as r
from probable.minutos import Panel


def _dibujo():
    """El dibujo del video: cae dejando un hueco, rebota hasta tocarlo, hace un bajo más bajo y lo atraviesa hacia arriba."""
    c = np.r_[np.full(30, 100.0), 97, 95, 94, 96.2, 95, 93.5, 94.5, 96, 98.6, 100, np.full(20, 104.0)]
    o = np.r_[100.0, c[:-1]]
    h, lo = np.maximum(o, c) + 0.3, np.minimum(o, c) - 0.3
    o[30], h[30], lo[30] = 99, 99.2, 96.8  # vela fuerte: hueco entre 99,7 (dos velas antes de la 31) y el máximo de la 31
    h[31] = 97.1
    return o, h, lo, c


def test_i1_reconoce_el_dibujo_y_pide_el_bajo_mas_bajo():
    _, h, lo, c = _dibujo()
    assert any(k == 31 and abajo == 97.1 and arriba == lo[29] for k, abajo, arriba in r.huecos(h, lo))
    (j, stop), = r.i1(h, lo, c)
    assert j == 39 and c[j - 1] > lo[30] and c[j - 2] <= lo[30] and stop == lo[j - 3:j].min()
    lo[34:37] = np.maximum(lo[34:37], 93.8)  # sin bajo más bajo no hay entrada
    assert not r.i1(h, lo, c)


def test_i2_pide_romper_un_nivel_por_primera_vez():
    _, h, lo, c = _dibujo()
    assert r.i2(h, lo, c, [94.0]) and not r.i2(h, lo, c, [90.0])
    assert not r.i2(h, lo, c, [101.0])  # ya estaba roto al empezar


def test_salida():
    o = np.array([10.0, 10, 8, 10])
    h, lo, c = o + 0.5, o - 0.5, o
    assert r.salida(o, h, lo, c, 0, 9.0, 11.0) == 8.0  # abrió bajo el stop
    assert r.salida(o, h, lo, c, 0, 9.4, 10.4) == 10.4
    assert r.salida(o, h, lo, c, 0, 9.6, 10.4) == 9.6  # la misma vela toca los dos: cuenta el stop
    assert r.salida(o, h, lo, c, 0, 5.0, 20.0) == 10.0


def test_bajo_mas_bajo_compara_el_volumen_de_los_dos_bajos():
    c = np.r_[np.linspace(105, 100, 25), np.linspace(100.5, 103, 8), np.linspace(102.5, 99.5, 7), 100.4, np.full(30, 101.0)]
    o = np.r_[105.0, c[:-1]]
    h, lo = np.maximum(o, c) + 0.1, np.minimum(o, c) - 0.1
    rv = np.ones(len(c))
    rv[39:41] = 3.0
    ops = r.bajo_mas_bajo(h, lo, c, rv)
    assert len(ops) == 1
    j, stop, q = ops[0]
    assert j == 41 and stop == pytest.approx(99.4) and q == 3.0
    assert r.bajo_mas_bajo(h, lo, c, np.where(rv > 1, 0.5, rv))[0][2] == 0.5
    rv[39] = 0.5  # poco volumen en el bajo y mucho en la vela que recupera: cuenta el del bajo
    assert r.bajo_mas_bajo(h, lo, c, rv)[0][2] == 0.5


def _azar(dias=260, semilla=1):
    g = np.random.default_rng(semilla)
    partes = []
    for d in pd.bdate_range("2017-06-01", periods=dias):
        i = pd.date_range(d - pd.Timedelta(hours=4), d + pd.Timedelta(hours=16), freq="min", inclusive="left")
        x = 6000 * np.exp(np.cumsum(g.normal(0, 3e-4, (len(i), 4)).ravel())).reshape(-1, 4)
        partes.append(pd.DataFrame({"o": x[:, 0], "h": x.max(1), "l": x.min(1), "c": x[:, 3]}, index=i))
    return pd.concat(partes)


def test_con_precios_al_azar_solo_se_pierde_el_costo():
    d = _azar()
    p, niveles = r.panel_nasdaq(d)
    assert len(p.fechas) == 260 and set(niveles[5]) == {"Asia", "Londres", "Nueva York"}
    q = Panel("QQQ", p.fechas, p.o[:, 60:], p.h[:, 60:], p.lo[:, 60:], p.c[:, 60:], np.random.default_rng(2).lognormal(10, 0.5, (260, 390)))
    ops = r.correr(d, [q])
    for k, v in ops.items():
        assert len(v) > 60, k
        assert abs(v.acierto.mean() - v.esperado.mean()) < 4 * 0.5 / np.sqrt(len(v)), k
    res = {k: r.juicio(v, r.NASDAQ if k in (r.I1, r.I2) else r.OCHO) for k, v in ops.items()}
    assert not any(r.veredicto(res).values()) and "I1" in r.informe(res, r.veredicto(res))
