import numpy as np
import pandas as pd
import pytest

from probable import lab8


def _panel(n=120, semilla=1, tendencia=0.0):
    rng = np.random.default_rng(semilla)
    idx = pd.period_range("2000-01", periods=n, freq="M")
    return pd.DataFrame({"A": rng.normal(tendencia, 0.04, n), "B": rng.normal(-tendencia, 0.04, n)}, index=idx)


def test_bono_sin_cambio_de_tasa_rinde_el_cupon_del_mes():
    assert lab8.retorno_bono(0.05, 0.05, 10) == pytest.approx(0.05 / 12, rel=0.02)
    assert lab8.retorno_bono(0.05, 0.06, 10) < -0.06  # duración ≈ 7.8
    assert lab8.retorno_bono(0.05, 0.06, 2) > -0.02


def test_divisa_invertida():
    idx = pd.to_datetime(["2000-01-31", "2000-02-29"])
    jpy = pd.Series([100.0, 80.0], index=idx)  # yenes por dólar: el yen se aprecia 25 %
    assert lab8.exceso_divisa(jpy, True).iloc[0] == pytest.approx(0.25)
    gbp = pd.Series([1.5, 1.65], index=idx)
    assert lab8.exceso_divisa(gbp, False).iloc[0] == pytest.approx(0.10)


def test_pesos_no_miran_el_futuro():
    r = _panel()
    for v in lab8.catalogo():
        w = lab8.pesos(r, v)
        r2 = r.copy()
        r2.iloc[80:] = 0.5  # futuro alterado
        w2 = lab8.pesos(r2, v)
        pd.testing.assert_frame_equal(w.iloc[:80], w2.iloc[:80])


def test_tendencia_persistente_gana_y_ruido_no():
    v = lab8.Variante("T12", (12,))
    con = lab8.cartera(_panel(tendencia=0.02), lab8.pesos(_panel(tendencia=0.02), v), costo=0)
    assert con["neto"].mean() > 0.005
    sin = [lab8.cartera(_panel(semilla=s), lab8.pesos(_panel(semilla=s), v), costo=0)["neto"].mean()
           for s in range(20)]
    assert abs(np.mean(sin)) < 0.002


def test_costo_por_rotacion_y_mes_objetivo():
    r = _panel()
    v = lab8.Variante("T1", (1,))
    c = lab8.cartera(r, lab8.pesos(r, v), costo=0.01)
    assert (c["costo"] >= 0).all() and (c["neto"] <= c["bruto"]).all()
    assert c.index.min() == r.index[lab8.VENTANA_VOL - 1] + 1
