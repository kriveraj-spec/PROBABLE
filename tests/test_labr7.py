import numpy as np
import pandas as pd
import pytest

from herramientas import labr7 as r7


def _datos(semilla=0, inicio="1926-07-01", fin="2024-12-31"):
    f = pd.bdate_range(inicio, fin)
    g = np.random.default_rng(semilla)
    m = pd.Series(g.normal(0.0004, 0.01, len(f)), f)
    return m, pd.DataFrame(m.to_numpy()[:, None] + g.normal(0, 0.006, (len(f), 10)), f, [f"s{k}" for k in range(10)])


def test_f1_ventanas_a_mano():
    f = pd.bdate_range("2000-01-03", "2001-03-30")
    ind = pd.DataFrame(np.tile(np.arange(10) / 1e5, (len(f), 1)), f)  # s7–s9 siempre primeras, s0–s2 últimas
    mar = f[(f >= "2001-03-01")]
    n = len(mar)
    for i, r in {0: 0.01, 1: 0.02, n - 10: 0.03, n - 6: 0.04, n - 11: 0.5, n - 5: 0.5, 3: 0.5}.items():
        ind.loc[mar[i], [7, 8, 9]] = r
    x = r7.f1_meses(ind).iloc[-1]
    assert x.fecha.isoformat() == "2001-03-01"
    assert x.dia1 == pytest.approx(0.01, abs=1e-3) and x.dias2y3 == pytest.approx(-0.02, abs=1e-3)
    assert x.previo == pytest.approx(1.03 * 1.04 - 1, abs=1e-3)


def test_f2_senal_a_mano():
    r = pd.Series([0.001] * 250 + [-0.001] * 4 + [0.001] * 3, pd.bdate_range("1990", periods=257))
    s = r7.f2_senal(r)
    assert list(np.flatnonzero(s)) == [252, 253]
    baja = pd.Series([-0.001] * 260, pd.bdate_range("1990", periods=260))
    assert not r7.f2_senal(baja).any()


def test_azar_no_pasa_e_informa():
    m, ind = _datos()
    f1, partes = r7.medir_f1(ind)
    f2 = r7.medir_f2(m)
    pasa = r7.veredicto(f1, f2)
    assert not any(pasa.values()) and f1["autor"]["n"] == 313
    assert "no pasa" in r7.informe(f1, f2, partes, pasa)


def test_ciclo_plantado_se_detecta():
    m, ind = _datos(4, "1926-07-01", "1999-03-31")
    mes = ind.index.to_period("M")
    primero = pd.Series(mes, ind.index).ne(pd.Series(mes, ind.index).shift()).to_numpy()
    orden = np.log1p(ind).rolling(252).sum().shift(1).rank(axis=1)
    ind = ind + 0.01 * ((orden > 7) & primero[:, None])
    f1, _ = r7.medir_f1(ind)
    assert r7.veredicto(f1, r7.medir_f2(m))[r7.F1]
