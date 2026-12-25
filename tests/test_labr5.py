import numpy as np
import pandas as pd
import pytest

from herramientas import labr5 as r5


def _mercado(inicio="1927-01-03", fin="2024-12-31", semilla=0):
    f = pd.bdate_range(inicio, fin)
    return pd.Series(np.random.default_rng(semilla).normal(0.0003, 0.01, len(f)), f)


def test_rsi_cruza_una_vez_y_no_mira_el_futuro():
    r = pd.Series([-0.01, 0.01] * 10 + [0.02] * 6 + [-0.03] * 3 + [0.001] * 5, pd.bdate_range("2000", periods=34))
    s = r5.c1_senal(r)
    assert s.iloc[20:26].sum() == 1 and not s.iloc[26:29].any()
    y = r.copy()
    y.iloc[25:] = -0.05
    assert r5.c1_senal(y).iloc[:25].equals(s.iloc[:25])


def test_vencimientos_conocidos():
    v = r5.vencimientos(pd.bdate_range("2020-01-01", "2020-12-31").difference(pd.to_datetime(["2020-01-20", "2020-05-25"])))
    # abril de 2020: el 25 fue sábado; el contrato de mayo venció el martes 21 (precio negativo el 20)
    assert pd.Timestamp("2020-04-21") in v and pd.Timestamp("2020-06-22") in v and pd.Timestamp("2020-05-19") in v
    assert len(v) == 12


def test_c2_vende_dos_sesiones():
    m = _mercado("1983-04-01", "1997-12-31") * 0
    v = r5.vencimientos(m.index)
    m[v] = -0.01
    j = r5.medir_c2(m)["juicio"]
    assert j["n"] == len(v) and j["neto"] == pytest.approx(100, abs=5) and j["p"] < 0.01


def test_c3_elige_las_tres_mejores_del_ano_pasado():
    i = pd.period_range("2010-01", periods=30, freq="M")
    x = pd.DataFrame(np.tile(np.arange(10) / 1000, (30, 1)), i, [f"s{k}" for k in range(10)])
    x.iloc[20:, 0] = 0.5
    w = r5.c3_pesos(x)
    assert not w.iloc[:12].to_numpy().any()
    assert list(w.columns[w.iloc[15] > 0]) == ["s7", "s8", "s9"]
    assert w.iloc[20, 0] == 0 and w.iloc[21, 0] > 0  # el salto solo se usa desde el mes siguiente


def test_azar_no_regala_y_el_informe_sale():
    m = _mercado()
    g = np.random.default_rng(1)
    ind = pd.DataFrame(m.to_numpy()[:, None] + g.normal(0, 0.005, (len(m), 10)), m.index, [f"s{k}" for k in range(10)])
    c1, riesgo = r5.medir_c1(m)
    c2 = r5.medir_c2(m)
    c3, igual = r5.medir_c3(m, ind)
    pasa = r5.veredicto(c1, c2, c3, igual)
    assert not any(pasa.values())
    assert c3["juicio"]["n"] == 180 and c2["juicio"]["n"] == 177
    assert "no pasa" in r5.informe(c1, c2, c3, igual, riesgo, pasa)
