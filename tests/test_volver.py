"""LAB-SV1: salirse cuando el gráfico se pone en contra y volver a entrar cuando vuelve a apoyar."""

from types import SimpleNamespace

import numpy as np
import pytest

from herramientas import labsv1 as lab
from probable import volver as vo

R = vo.Regla(sale=1, vuelve=4, perdiendo=True, siempre=False)


def _caso(c, rota=(), lado=0.0001):
    c = np.array(c + [c[-1]] * (40 - len(c)), float)
    z = [t in rota for t in range(len(c))]
    d = {"c": c, "ej": np.append(c[1:], np.nan), "spy": np.ones(len(c)), "lado": lado, "lrota": {"x": z}}
    d |= {"lc": c.tolist(), "lej": d["ej"].tolist()}
    return SimpleNamespace(simbolo="A", plazo="corta", lectura="x", t0=0, precio=100.0, normal=0.02), d


def test_sale_con_el_grafico_en_contra_y_vuelve_cuando_apoya():
    o, d = _caso([100, 100, 99, 98.5, 99, 101, 104])
    assert lab.tramos(o, d, [6, 6, 1, 1, 4, 6, 6] + [6] * 33, R) == [(0, 2), (4, 6)]


def test_sin_dudas_es_el_plan():
    o, d = _caso([100, 101, 102, 104])
    assert lab.tramos(o, d, [6] * 40, R) == [(0, 3)]


def test_ganando_no_se_sale_si_la_regla_pide_ir_perdiendo():
    o, d = _caso([100, 101, 101, 104])
    F = [6, 1, 1, 6] + [6] * 36
    assert lab.tramos(o, d, F, R) == [(0, 3)]
    assert lab.tramos(o, d, F, R._replace(perdiendo=False))[0] == (0, 1)


def test_despues_del_freno_solo_vuelve_la_regla_que_lo_permite():
    o, d = _caso([100, 97, 98, 99, 104])
    assert lab.tramos(o, d, [6] * 40, R) == [(0, 1)]
    assert lab.tramos(o, d, [6] * 40, R._replace(siempre=True)) == [(0, 1), (2, 4)]


def test_la_vuelta_estrena_freno():
    o, d = _caso([100, 99, 99, 97.5, 97.5, 104])  # 97,5 está bajo el freno viejo (98,02)
    x = lab.tramos(o, d, [6, 1, 0, 4, 6, 6] + [6] * 34, R)
    assert x == [(0, 1), (3, 5)]


def test_no_vuelve_con_el_grafico_roto_ni_si_lo_que_falta_no_paga():
    assert not vo.vuelve(R, 6, 100.0, 103.0, True, 0.0001)
    assert not vo.vuelve(R, 6, 100.0, 103.0, False, 0.01) and vo.vuelve(R, 4, 100.0, 103.0, False, 0.0001)


def test_hay_un_tope_de_vueltas_y_se_acaba_con_el_plazo():
    o, d = _caso([100] + [99, 99.5] * 20)
    x = lab.tramos(o, d, [6] + [1, 6] * 20, R._replace(perdiendo=False))
    assert len(x) == 1 + vo.VUELTAS and x[-1][1] <= 26


def test_cada_vuelta_paga_su_ida_y_vuelta_y_la_de_spy():
    _, d = _caso([100] * 10, lado=0.001)
    assert lab.deja(d, [(0, 2), (4, 6)], 0.0005) == pytest.approx(-2 * 0.0015)
    assert lab.deja(d, [(0, 2)], 0.0005) == 0
