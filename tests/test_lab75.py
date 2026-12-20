import numpy as np
import pandas as pd

from herramientas import lab75


def _precios(n=800, semilla=0):
    idx = pd.bdate_range("2016-01-04", periods=n)
    rng = np.random.default_rng(semilla)
    cols = ["SPY", "TLT", "IEF", "QQQ", "IWM", "EFA", "USO", "UNG"]
    return pd.DataFrame(np.exp(np.cumsum(rng.normal(0, 0.01, (n, len(cols))), 0)) * 100, index=idx, columns=cols)


def test_ventanas_roll_del_cuarto_al_noveno_dia():
    ses = list(pd.bdate_range("2023-03-01", "2023-04-30"))
    v = lab75.ventanas_roll(ses)
    assert v[0] == (pd.Timestamp("2023-03-06"), pd.Timestamp("2023-03-13"))
    assert len(v) == 2


def test_roll_gana_si_el_activo_baja_en_la_ventana():
    c = _precios()
    for a, z in lab75.ventanas_roll(list(c.index)):
        c.loc[c.index > a, "USO"] *= 0.8  # caída grande en cada ventana, mayor que el ruido
    assert (lab75.roll(c, "USO").g > 0).all()


def test_cuenta_chica_nunca_se_apalanca_ni_va_en_corto():
    c = _precios()[["SPY", "TLT"]]
    r = lab75.cuenta(c, chica=True)
    assert len(r) == len(c) and np.isfinite(r).all()
    grande = lab75.cuenta(c, chica=False)
    assert not np.allclose(r, grande)


def test_freno_y_kelly():
    c = _precios(semilla=3)[["SPY", "TLT"]]
    assert np.isfinite(lab75.cuenta(c, chica=False, freno=True)).all()
    assert lab75.kelly(np.array([0.01, 0.02, -0.005, 0.015])) > 0
    assert lab75.kelly(np.array([-0.01, -0.02])) == 0.0
    fin, caida = lab75.resumen(pd.Series([0.1, -0.5, 0.2]), 100)
    assert round(fin, 2) == 66.0 and round(caida, 2) == 0.5


def test_pares_promedia_por_mes():
    m, detalle = lab75.pares(_precios())
    assert set(detalle.par) == {"QQQ−TLT", "IWM−TLT", "EFA−TLT", "SPY−IEF"}
    assert len(m) == detalle.mes.nunique()
