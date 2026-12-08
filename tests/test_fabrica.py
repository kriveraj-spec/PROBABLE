"""Fábrica: catálogo, señales sin mirar el futuro y una tendencia perfecta que gana."""

import numpy as np
import pandas as pd

from probable import fabrica


def _r(n=400, seed=0):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2000-01-03", periods=n)
    return pd.DataFrame({"A": rng.normal(0, 0.01, n), "B": rng.normal(0, 0.01, n)}, index=idx)


def test_catalogo_unico():
    c = fabrica.catalogo_tendencia()
    assert len(c) == len({x.nombre for x in c}) == 198


def test_senal_no_mira_el_futuro():
    r = _r()
    regla = fabrica.Regla("cruce", (10, 50), 5, "vol", "todos")
    s1 = fabrica.senal(fabrica.precios(r), regla)
    r2 = r.copy()
    r2.iloc[300:] = 0.05
    s2 = fabrica.senal(fabrica.precios(r2), regla)
    pd.testing.assert_frame_equal(s1.iloc[:300], s2.iloc[:300])


def test_tendencia_persistente_gana():
    r = _r()
    r["A"] += 0.002
    r["B"] -= 0.002
    clase = {"A": "industria", "B": "divisa"}
    c = fabrica.cartera(r, fabrica.precios(r), clase, {"A": 0.0001, "B": 0.0001},
                        fabrica.Regla("mom", (60,), 5, "vol", "todos"))
    assert c["neto"].iloc[100:].mean() > 0.001
