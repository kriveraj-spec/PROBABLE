import io
import zipfile

import numpy as np
import pandas as pd
import pytest

from herramientas import revision_m03 as rm


def _dias(n=80):
    return pd.bdate_range("2020-01-01", periods=n)


def test_french_no_lee_2025():
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("x.csv", "nota\n,Mkt-RF,SMB,HML,RF\n20241230, 1.0, 0, 0, 0.0\n20241231, 1.0, 0, 0, 0.0\n20250102, 50, 0, 0, 0\n")
    s = rm.leer_french(b.getvalue(), "20200101")
    assert list(s.index) == [pd.Timestamp("2024-12-30"), pd.Timestamp("2024-12-31")]
    assert s.iloc[-1] == pytest.approx(1.0201)


def test_bono_par_sube_si_baja_la_tasa():
    s = rm.bono_par(pd.Series([0.04, 0.04, 0.03]))
    assert s[1] == pytest.approx(1 + 0.04 / 252)
    assert s[2] / s[1] > 1.08


def test_empleo_usa_la_tendencia_de_d2_y_no_traslada_festivos():
    d = _dias()
    a = pd.Series(np.linspace(100, 120, 80), index=d)
    a.iloc[69] = 50.0  # D−1 se hunde: el filtro D−1 lo ve, el de D−2 no
    t = rm.evento_empleo(a, pd.Series(1.0, index=d), d, pd.DatetimeIndex([d[70], d[70] + pd.Timedelta(days=200)]))
    assert len(t) == 1 and not t.d1.iloc[0] and t.d2.iloc[0]
    assert t.pb.iloc[0] == pytest.approx(1e4 * (a.iloc[70] / 50 - 1))


def test_vispera_separa_el_dia_de_la_fed():
    d = _dias(10)
    p = pd.Series(np.arange(100.0, 110.0), index=d)
    v = rm.vispera(p, d, pd.DatetimeIndex([d[3], d[7]]))
    assert list(v.sesion) == [d[2], d[6]]
    assert v.pb.iloc[0] == pytest.approx(1e4 * (102 / 101 - 1))
    r = rm.separar_fed(v, pd.DatetimeIndex([d[2]]))
    assert (r["todas"]["n"], r["dia_fed"]["n"], r["sin_fed"]["n"]) == (2, 1, 1)
