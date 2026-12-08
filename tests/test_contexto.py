"""Pruebas de la capa de contexto: sin mirar el futuro."""

import numpy as np
import pandas as pd

from probable import contexto


def _datos(n_meses=200, semilla=1):
    rng = np.random.default_rng(semilla)
    dias = pd.bdate_range("1960-01-01", periods=n_meses * 21)
    d = pd.DataFrame({"mkt": rng.normal(0.0004, 0.01, len(dias)), "rf": 0.0001}, index=dias)
    meses = pd.date_range("1955-01-01", periods=n_meses + 80, freq="MS")
    m = {k: pd.Series(rng.normal(v, 0.5, len(meses)), index=meses)
         for k, v in (("GS10", 5), ("TB3MS", 4), ("BAA", 7), ("AAA", 6))}
    return d, m


def test_regimen_no_cambia_si_se_altera_el_futuro():
    d, m = _datos()
    ind = contexto.indicadores(d, m)
    reg = contexto.regimenes(ind)
    corte = ind.index[120]
    d2 = d.copy()
    futuro = d2.index.to_period("M") > corte
    d2.loc[futuro, "mkt"] = -d2.loc[futuro, "mkt"] * 3
    reg2 = contexto.regimenes(contexto.indicadores(d2, m))
    pd.testing.assert_frame_equal(reg.loc[:corte], reg2.loc[:corte])


def test_analogos_solo_del_pasado_con_resultado_conocido():
    d, m = _datos()
    ind = contexto.indicadores(d, m)
    t = ind.index[150]
    a = contexto.analogos(ind, t, k=10)
    assert len(a) == 10 and (a < t - 1).all()


def test_siguiente_mes_alineado():
    d, m = _datos()
    ind = contexto.indicadores(d, m)
    assert ind["sig_1m"].iloc[:-1].equals(ind["exceso"].iloc[1:].set_axis(ind.index[:-1]))
