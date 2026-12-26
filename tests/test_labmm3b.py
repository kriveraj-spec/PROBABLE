from datetime import date

import numpy as np
import pandas as pd
import pytest

from herramientas import labmm3b as mm


def datos(beta=1.5, extra=0.0, ruido=0.0):
    ses = [t.date() for t in pd.bdate_range("1992-01-01", "2024-12-31")]
    rng = np.random.default_rng(5)
    m = pd.Series(rng.normal(3e-4, 0.01, len(ses)), ses)
    c = beta * m + rng.normal(0, ruido, len(ses)) if ruido else beta * m
    for i in range(1, len(ses)):
        if ses[i].month == 1 and ses[i - 1].month == 12:
            c.iloc[i - 1:i + 4] += extra
    return c, m


def test_beta_descuenta_el_mercado_y_fechas_correctas():
    c, m = datos(extra=0.01)
    e = mm.ventanas(c, m, 60e-4)
    assert len(e) == 31 + 1  # 1993 a 2024
    assert e.beta.iloc[0] == pytest.approx(1.5, abs=0.02)
    assert e.neto.mean() == pytest.approx(0.05 - 60e-4, abs=2e-3)
    assert e.fecha.iloc[-1] == date(2024, 1, 4)
    tarde = mm.ventanas(c, m, 60e-4, saltar_primera=True)
    assert tarde.neto.mean() == pytest.approx(0.04 - 60e-4, abs=2e-3)


def test_beta_no_usa_la_ventana():
    c, m = datos()
    base = mm.ventanas(c, m, 0.0).beta
    ses = list(c.index)
    i = next(k for k in range(1, len(ses)) if ses[k] >= date(2024, 1, 1) and ses[k - 1].year == 2023)
    c.iloc[i - 1:] += 0.5
    assert mm.ventanas(c, m, 0.0).beta.iloc[-1] == base.iloc[-1]


def test_enero_contra_otros_meses():
    c, m = datos(extra=0.01)
    x = mm.contra_otros_meses(mm.ventanas(c, m, 60e-4, solo_enero=False))
    assert x.neto.mean() == pytest.approx(0.05, abs=2e-3)
    c, m = datos(extra=0.0, ruido=0.005)
    assert abs(mm.contra_otros_meses(mm.ventanas(c, m, 60e-4, solo_enero=False)).neto.mean()) < 0.01


def test_veredicto():
    con, m = datos(extra=0.01, ruido=0.005)
    sin, _ = datos(extra=0.0, ruido=0.005)
    ok = mm.veredicto({h: mm.resumir(e) for h, e in mm.ataques(con, con, m).items()})
    assert all(ok.values()) and len(ok) == 5
    ok = mm.veredicto({h: mm.resumir(e) for h, e in mm.ataques(con, sin, m).items()})
    assert not ok["A2 solo empresas grandes"]
    assert mm.JUICIO[1] == mm.RECIENTE[1] == date(2025, 1, 1)
