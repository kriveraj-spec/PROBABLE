from datetime import date

import numpy as np
import pandas as pd

from herramientas import labrb1 as rb


def _cierres(ini="2016-01-04", fin="2024-12-31", empuje=0.0, semilla=0):
    """Paseo al azar; con `empuje`, el día siguiente devuelve parte de la desviación."""
    f = [d.date() for d in pd.bdate_range(ini, fin)]
    rng = np.random.default_rng(semilla)
    a, b = rng.normal(0, 0.01, len(f)), rng.normal(0, 0.004, len(f))
    if empuje:
        for t in range(1, len(f)):
            a[t] -= empuje * rb.desviacion(a[max(0, t - 60):t], b[max(0, t - 60):t])[-1]
    return pd.DataFrame({"ACC": np.cumprod(1 + a), "BONO": np.cumprod(1 + b)}, index=f)


def test_desviacion_a_mano():
    u = rb.desviacion(np.array([0.10, 0.0]), np.array([0.0, 0.0]))
    d = 0.66 / 1.06 - 0.6  # 2,26 %: pasa los umbrales de 0 a 2,2 % (23) y no los de 2,3 a 2,5 % (3)
    assert np.isclose(u[0], d) and np.isclose(u[1], 3 * d / 26)


def test_la_posicion_no_ve_el_futuro():
    c = _cierres(fin="2016-12-30")
    d = rb.diario(c, 0.001)
    otro = c.copy()
    otro.iloc[100:] *= 1.3
    e = rb.diario(otro, 0.001)
    assert np.allclose(d.pos[:99], e.pos[:99])  # la fila 98 es la sesión 100, con posición del cierre 99
    assert d.fecha.iloc[0] == c.index[2]


def test_posicion_contraria_retraso_y_costo():
    c = _cierres(fin="2016-12-30")
    d, tarde = rb.diario(c, 0.001), rb.diario(c, 0.001, retraso=1)
    assert (np.sign(d.pos) == -np.sign(d.u)).all()
    assert np.allclose(tarde.pos[1:], d.pos[:-1])
    assert np.isclose(d.costo.sum(), 0.0005 * (abs(d.pos.iloc[0]) + d.pos.diff().abs().sum()))


def test_fin_de_mes_fuera():
    ses = [d.date() for d in pd.bdate_range("2024-01-01", "2024-02-29")]
    m = rb.fin_de_mes(ses)
    assert [s for s, x in zip(ses, m, strict=True) if x and s.month == 1] == [
        date(2024, 1, 1), *(date(2024, 1, k) for k in (25, 26, 29, 30, 31))]
    c = _cierres(fin="2016-12-30")
    d = rb.diario(c, 0.001, sin_fin_de_mes=True)
    assert (d.pos[rb.fin_de_mes(list(c.index))[2:]] == 0).all()


def test_medir_distingue_efecto_de_azar():
    con, sin = _cierres(empuje=0.8), _cierres()
    t = rb.TRAMOS["2016–2024"]
    assert rb.medir(rb.tramo(rb.diario(con, 0.0), t))["p"] < 0.01
    assert rb.medir(rb.tramo(rb.diario(sin, 0.0), t))["p"] > 0.05


def test_holm_y_estudio():
    assert rb.holm({"a": 0.02, "b": 0.04}) == {"a": True, "b": True}
    assert rb.holm({"a": 0.03, "b": 0.04}) == {"a": False, "b": False}
    r = rb.estudio({"1997–2015": _cierres("1997-01-02", "2015-12-31"), "2016–2024": _cierres()}, 0.0005)
    assert not r["H2"]["pasa"] and "LAB-RB1" in rb.informe(r)
