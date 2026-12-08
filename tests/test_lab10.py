import numpy as np
import pandas as pd
import pytest

from probable import lab10


def test_carry_compra_las_tasas_altas_y_cobra_el_diferencial():
    idx = pd.period_range("2000-01", periods=3, freq="M")
    monedas = ["A", "B", "C", "D", "E", "F", "G"]
    spot = pd.DataFrame(0.0, index=idx, columns=monedas)
    tasas = pd.DataFrame({m: [0.01 * k] * 3 for k, m in enumerate(monedas)}, index=idx)
    tasas["USD"] = 0.03
    c = lab10.carry(spot, tasas, n=3)
    # largo E, F, G (4-6 %), corto A, B, C (0-2 %): diferencial medio 4 puntos al año
    assert c.loc[idx[1], "bruto"] == pytest.approx(0.04 / 12)
    assert c.loc[idx[2], "rotacion"] == pytest.approx(0.0)


def test_venta_de_varianza_gana_si_la_realizada_es_menor():
    dias = pd.bdate_range("2001-01-01", "2001-03-31")
    vix = pd.Series(20.0, index=dias)
    tranquilo = pd.Series(0.10 / np.sqrt(252), index=dias) * np.where(np.arange(len(dias)) % 2, 1, -1)
    g = lab10.venta_varianza(vix, tranquilo, costo=0.0)
    assert (g > 0).all()
    agitado = tranquilo * 4
    assert (lab10.venta_varianza(vix, agitado, costo=0.0) < 0).all()


def test_pesos_no_miran_el_futuro_y_cartera_alinea():
    rng = np.random.default_rng(5)
    idx = pd.period_range("1990-01", periods=120, freq="M")
    df = pd.DataFrame(rng.normal(0.005, 0.03, (120, 4)), index=idx, columns=lab10.PRIMAS)
    rot = pd.Series(0.0, index=idx)
    for v in lab10.catalogo():
        w = lab10.pesos(df, v)
        df2 = df.copy()
        df2.iloc[90:] = -0.5
        pd.testing.assert_frame_equal(w.iloc[:90], lab10.pesos(df2, v).iloc[:90])
        c = lab10.cartera(df, w, rot)
        t = c.index[5]
        assert c.at[t, "bruto"] == pytest.approx(float((w.loc[t - 1] * df.loc[t]).sum()))
