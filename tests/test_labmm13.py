from datetime import date

import numpy as np
import pandas as pd
import pytest

from herramientas import labmm13 as m
from herramientas.labmm9 import CORTE, COSTO, ventanas
from probable.adaptador_comparador import calendario_nyse

SES = [d for d in calendario_nyse(date(2007, 9, 10), date(2024, 12, 31)) if d < CORTE]
COL = [f"A{i:02}" for i in range(35)]


@pytest.fixture(scope="module")
def mundo():
    """El precio sube 2 % sobre el valor en la primera semana de enero y lo devuelve en noviembre."""
    rng = np.random.default_rng(1)
    mer = pd.DataFrame(100 * np.exp(rng.normal(0, 0.005, (len(SES), 3)).cumsum(0)), index=SES, columns=m.MERCADO)
    v = pd.DataFrame({s: mer.SPY * 0.5 * np.exp(rng.normal(0, 0.0005, len(SES)).cumsum()) for s in COL})
    sube = pd.Series([1.0 if d.month < 11 else 0.98 for d in SES], index=SES)
    p = v.mul(sube, axis=0)
    return p / v, p, mer


def test_acercamiento_mide_solo_la_distancia(mundo):
    d, _, _ = mundo
    ev = m.eventos(d, d, SES, 1, COSTO)
    assert np.allclose(ev[m.P1].neto, 1 / 0.98 - 1 - COSTO) and (ev[m.P1].n == 35).all() and len(ev[m.P2]) == 17
    assert np.allclose(m.eventos(d, d, SES, 5, 0.0)[m.P2].neto, 0)


def test_un_reparto_no_mueve_la_distancia():
    dias = SES[:4]
    p = pd.DataFrame({"A": [9.0, 9.0, 8.0, 8.8]}, index=dias)  # reparte 1 el tercer día y luego sube 10 %
    v = pd.DataFrame({"A": [10.0, 10.0, 9.0, 9.0]}, index=dias)
    a = pd.DataFrame({"A": [8.0, 8.0, 8.0, 8.8]}, index=dias)
    assert np.allclose(m.distancia(a, p, v).A, [1, 1, 1, 1.1])
    a.iloc[0], p.iloc[0], v.iloc[0] = np.nan, np.nan, np.nan
    assert np.allclose(m.distancia(a, p, v).A.iloc[1:], [1, 1, 1.1]) and np.isnan(m.distancia(a, p, v).A.iloc[0])


def test_ataques_y_dinero_ven_la_misma_ganancia(mundo):
    d, a, mer = mundo
    r = m.aguanta(m.ataques(d, d, a, mer, SES, True))
    assert all(x["aguanta"] for x in r.values()) and r[m.A3]["n"] == 16
    assert abs(r[m.A4]["neto"] - r[m.A3]["neto"]) < 60


def test_el_dinero_no_usa_el_futuro_para_pesar(mundo):
    _, a, mer = mundo
    e, c, _ = ventanas(SES, 1)[5]
    b, n = a.copy(), mer.copy()
    b.loc[b.index > c] *= 3
    n.loc[n.index > c] *= 2
    assert m.en_dinero(a, mer, e, c, COL) == pytest.approx(m.en_dinero(b, n, e, c, COL))


def test_un_salto_saca_al_fondo(mundo):
    d = mundo[0].copy()
    e = ventanas(SES, 1)[5][0]
    d.loc[d.index >= SES[SES.index(e) - 30], "A00"] /= 4
    d.loc[e, "A01"] = np.nan
    assert set(COL) - set(m.elegibles(d, e)) == {"A00", "A01"}


def test_lectura():
    bien, mal = {"datos": True}, {"datos": False}
    si, no = {"x": {"aguanta": True}}, {"x": {"aguanta": True}, "y": {"aguanta": False}}
    assert m.lectura({"a": mal}, {"a": True}, {}) == "faltan datos"
    assert m.lectura({"a": bien}, {"a": False}, {}) == "no"
    assert m.lectura({"a": bien, "b": bien}, {"a": True, "b": True}, {"a": no, "b": si}) == "pasa y aguanta"
    assert m.lectura({"a": bien}, {"a": True}, {"a": no}).startswith("pasa, pero")
