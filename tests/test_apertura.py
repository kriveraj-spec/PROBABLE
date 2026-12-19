import numpy as np
import pandas as pd

from probable import apertura as ap


def _m(o, h, lo, c, vol=None):
    n = len(o)
    return {"open": np.array(o, float), "high": np.array(h, float), "low": np.array(lo, float),
            "close": np.array(c, float), "volume": np.ones((n, ap.VELAS)) if vol is None else vol,
            "fechas": pd.bdate_range("2022-01-03", periods=n)}


def _dia(primera: tuple, resto: float):
    """Primera vela (o, h, l, c) y luego velas planas en `resto`."""
    o = [primera[0]] + [resto] * (ap.VELAS - 1)
    h = [primera[1]] + [resto] * (ap.VELAS - 1)
    lo = [primera[2]] + [resto] * (ap.VELAS - 1)
    c = [primera[3]] + [resto] * (ap.VELAS - 1)
    return o, h, lo, c


def test_largo_al_cierre_y_stop():
    # sube en la primera vela y el resto del día queda en 101.5: largo desde 101.5 al cierre, sin pérdida
    o, h, lo, c = _dia((100, 101.6, 99.9, 101.5), 101.5)
    t = ap.operar(_m([o], [h], [lo], [c]), 0.0)
    assert t.dir.iloc[0] == 1 and abs(t.neto.iloc[0]) < 1e-12
    # cae por debajo del mínimo de la primera vela: sale en el stop (99.9)
    o2, h2, lo2, c2 = _dia((100, 101.6, 99.9, 101.5), 101.5)
    o2[5], h2[5], lo2[5], c2[5] = 101.0, 101.0, 99.0, 99.5
    t = ap.operar(_m([o2], [h2], [lo2], [c2]), 0.0)
    assert np.isclose(t.r.iloc[0], -1.0)


def test_sin_cuerpo_no_opera():
    o, h, lo, c = _dia((100, 101, 99, 100), 100)
    t = ap.operar(_m([o], [h], [lo], [c]), 0.0)
    assert t.dir.iloc[0] == 0 and t.neto.iloc[0] == 0


def test_rvol_solo_mira_el_pasado():
    vol = np.ones((30, ap.VELAS))
    vol[20, 0] = 5.0
    m = _m(np.ones((30, ap.VELAS)), np.ones((30, ap.VELAS)), np.ones((30, ap.VELAS)), np.ones((30, ap.VELAS)), vol)
    r = ap.rvol(m)
    assert np.isclose(r[20], 5.0) and np.isclose(r[19], 1.0)
