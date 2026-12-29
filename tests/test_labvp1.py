"""LAB-VP1: el tamaño según lo revuelto no mira el futuro y ayuda justo cuando el ruido cambia."""

import numpy as np
import pytest

from herramientas import labvp1 as vp
from herramientas.labwf2 import mundo_al_azar
from probable import experimentador as ex


@pytest.fixture(scope="module")
def m():
    return mundo_al_azar(2)


def test_no_mira_el_futuro(m):
    k = 5000
    c = m.cierres.copy()
    c.iloc[k:] *= np.random.default_rng(0).lognormal(0, 0.2, c.iloc[k:].shape)
    a, b = (vp.pesos(x, "@sectores", np.array([k, k + 30]))[0] for x in (m, ex.Mercado(c, m.costos)))
    assert a[0] == b[0] and a[1] != b[1]


def test_con_ruido_parejo_da_igual_y_con_crisis_ayuda(m):
    r = m.cierres.pct_change().fillna(0.0).to_numpy()
    revueltos = (np.arange(len(r)) // 250) % 3 == 0
    c = m.cierres.copy()
    c.iloc[:, :] = 100 * np.cumprod(1 + r * np.where(revueltos, 3.0, 1.0)[:, None], 0)
    parejo, crisis = (vp.estudio(x, 10, 1)["tramos"]["2004–09"] for x in (m, ex.Mercado(c, m.costos)))
    assert all(0.95 < parejo[k] < 1.05 for k in ("igual", "revuelto"))
    assert min(crisis["igual"], crisis["revuelto"]) > 1.1
