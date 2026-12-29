"""LAB-CN1: la opinión conjunta no mira el futuro, la cartera queda neutral y encuentra una señal plantada."""

import numpy as np
import pytest

from herramientas import labcn1 as cn
from herramientas.labwf2 import mundo_al_azar
from probable import canastas
from probable import experimentador as ex


@pytest.fixture(scope="module")
def m():
    return mundo_al_azar(3)


def test_no_mira_el_futuro(m):
    k = int(np.searchsorted(np.array(m.ses), np.datetime64("2010-06-01").astype(object)))
    c = m.cierres.copy()
    c.iloc[k:] *= np.random.default_rng(0).lognormal(0, 0.2, c.iloc[k:].shape)
    a, b = (cn.opinion(x, 60) for x in (m, ex.Mercado(c, m.costos)))
    assert np.allclose(a[:k], b[:k]) and not np.allclose(a[k + 20 :], b[k + 20 :])


def test_opina_igual_sin_conocer_la_salida(m):
    k = 5000
    roto = m.cierres.copy()
    roto.iloc[k + 1 :, [i for i, c in enumerate(roto.columns) if c == "I49_3"]] = np.nan
    a, b = (cn.opinion(x, 60, tuple(range(2008, 2014))) for x in (m, ex.Mercado(roto, m.costos)))
    assert np.allclose(a[: k + 1], b[: k + 1]) and not np.allclose(a[k + 9 :], b[k + 9 :])
    e = next(e for e in cn.ideas(60) if e.dias == 5 and e.evento.startswith("*"))
    ultima = [canastas.casos(m, e, abiertas=x)[1][-1] for x in (False, True)]
    assert ultima[0] + 5 < len(m.ses) <= ultima[1] + 25


def test_cartera_neutral_y_sin_industrias_que_no_existen():
    op = np.random.default_rng(1).normal(size=(60, 12))
    hay = np.ones((60, 12), bool)
    hay[:30, 0] = False
    w = cn.cartera(op, hay)
    assert np.all(w[:30, 0] == 0) and np.abs(w[:30].sum(1)).max() < 1e-9
    assert np.abs(w).sum(1).max() <= 2 + 1e-9


def test_encuentra_una_senal_plantada(m):
    c = m.cierres.copy()
    r = c.pct_change().fillna(0.0).to_numpy().copy()
    j = [i for i, x in enumerate(c.columns) if x.startswith("I49_")]
    for t in range(3, len(r)):  # lo que subió contra el grupo anteayer sigue subiendo
        r[t, j] += 0.15 * (r[t - 2, j] - r[t - 2, j].mean())
    c.iloc[:, :] = 100 * np.cumprod(1 + r, 0)
    limpio, plantada = (cn.estudio(x, 150) for x in (m, ex.Mercado(c, m.costos)))
    assert not limpio["cumple"] and plantada["p_bruto"] < 0.01 < limpio["p_bruto"]
