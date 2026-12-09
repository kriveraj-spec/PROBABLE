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


def test_reversion_va_contra_el_movimiento_y_no_mira_el_futuro():
    import numpy as np
    import pandas as pd

    from probable import fabrica
    assert len(fabrica.catalogo_reversion()) == 108
    p = pd.DataFrame({"A": [1.0, 1.1, 1.2, 1.3], "B": [1.0, 0.9, 0.8, 0.7]})
    s = fabrica.senal(p, fabrica.Regla("rev", (1,), 1, "igual", "todos"))
    assert s.iloc[-1].tolist() == [-1.0, 1.0]
    sx = fabrica.senal(p, fabrica.Regla("revx", (1,), 1, "igual", "todos"))
    assert sx.iloc[-1].tolist() == [-1.0, 1.0]
    p2 = p.copy()
    p2.iloc[-1] = [5.0, 0.1]
    pd.testing.assert_frame_equal(s.iloc[:-1], fabrica.senal(p2, fabrica.Regla("rev", (1,), 1, "igual", "todos")).iloc[:-1])
    assert np.isnan(s.iloc[0]).all()


def test_riesgo_bajo_compra_lo_tranquilo_sin_mirar_el_futuro():
    import numpy as np
    import pandas as pd

    from probable import fabrica
    assert len(fabrica.catalogo_riesgo_bajo()) == 64
    rng = np.random.default_rng(0)
    r = pd.DataFrame(rng.normal(0, 1, (300, 3)) * [0.005, 0.01, 0.03], columns=list("ABC"))
    p = fabrica.precios(r)
    s = fabrica.senal(p, fabrica.Regla("bajavolx", (60,), 5, "igual", "todos"))
    assert s.iloc[-1].tolist() == [1.0, 0.0, -1.0]
    p2 = p.copy()
    p2.iloc[-1] *= 3
    pd.testing.assert_frame_equal(s.iloc[:-1], fabrica.senal(p2, fabrica.Regla("bajavolx", (60,), 5, "igual", "todos")).iloc[:-1])
    b = fabrica.senal(p, fabrica.Regla("bajabeta", (60,), 5, "igual", "todos"))
    assert b.iloc[-1].sum() == 1.0
