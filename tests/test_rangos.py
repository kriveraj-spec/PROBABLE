"""Rangos de los 79 activos con precios inventados."""

import numpy as np
import pandas as pd

from herramientas import labrg1
from probable import rangos as rg


def _cierres(n=2260, k=6, semilla=0):
    rng = np.random.default_rng(semilla)
    vol = 0.01 * np.exp(pd.DataFrame(rng.normal(0, 1, (n, k))).ewm(halflife=40).mean().to_numpy() * 4)
    r = rng.standard_t(6, (n, k)) / 1.5**0.5 * vol
    return pd.DataFrame((1 + r).cumprod(axis=0) * 100, index=[d.date() for d in pd.bdate_range("2016-01-04", periods=n)], columns=list("ABCDEF")[:k])


def test_cumple_lo_que_promete_y_mejora_a_la_vara():
    r = labrg1.estudio(_cierres())
    for x in r["plazos"].values():
        assert 0.87 < x["dentro"] < 0.93 and x["mejora_%"] > 0
    assert "| 5 |" in labrg1.informe(r)


def test_no_mira_adelante():
    c = _cierres(900, 3)
    otro = c.copy()
    otro.iloc[700:] *= 3
    for h in rg.PLAZOS:
        a, b = rg.bandas(c, h, 20, "mitad y mitad"), rg.bandas(otro, h, 20, "mitad y mitad")
        for q in rg.COLAS:
            pd.testing.assert_frame_equal(a[q].iloc[:700], b[q].iloc[:700])
            assert a[q].iloc[699].notna().all()


def test_hoy_y_calificar():
    c = _cierres(900, 3)
    f = rg.hoy(c.iloc[:-2], "vida 20, propio", {"A": [1, 2, 5], "B": [1]})
    assert {(x["activo"], x["h"]) for x in f} == {("A", 1), ("A", 2), ("A", 5), ("B", 1)}
    assert all(x["p05"] < 0 < x["p95"] for x in f)
    assert rg.calificar(f, c) == 3 and rg.calificar(f, c) == 0
    assert {x["h"] for x in f if "dentro" not in x} == {5}
