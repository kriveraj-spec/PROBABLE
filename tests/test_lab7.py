import numpy as np
import pandas as pd
import pytest

from probable import lab7


def _df(n=200, semilla=0, señal=0.0):
    rng = np.random.default_rng(semilla)
    meses = pd.period_range("1990-01", periods=n, freq="M")
    x = rng.normal(0, 1, n)
    y = señal * x + rng.normal(0, 0.04, n)  # y[t] es el exceso de t+1, predicho por x[t]
    df = pd.DataFrame({p: x for p in lab7.SIMPLES}, index=meses)
    df["y"] = y
    df.iloc[-1, df.columns.get_loc("y")] = np.nan
    return df


def test_sin_señal_r2_oos_no_positivo_en_promedio():
    vals = [lab7.r2_oos(lab7.pronosticos(_df(semilla=s), pd.Period("1996-01", "M")), "VIX") for s in range(10)]
    assert np.mean(vals) < 0.01


def test_con_señal_se_detecta():
    pr = lab7.pronosticos(_df(señal=0.02), pd.Period("1996-01", "M"))
    assert lab7.r2_oos(pr, "VIX") > 0.1
    assert lab7.clark_west(pr, "VIX").mean() > 0
    assert lab7.r2_oos(pr, "COMB") > 0.1


def test_pronostico_no_usa_el_futuro():
    df = _df(señal=0.02)
    pr = lab7.pronosticos(df, pd.Period("1996-01", "M"))
    df2 = df.copy()
    df2.loc[df2.index >= pd.Period("2000-01", "M"), "y"] *= -10
    pr2 = lab7.pronosticos(df2, pd.Period("1996-01", "M"))
    corte = pd.Period("2000-01", "M")  # pronósticos de meses ≤ 2000-01 solo usan y anteriores
    a, b = pr.loc[pr.index <= corte, "VIX"], pr2.loc[pr2.index <= corte, "VIX"]
    pd.testing.assert_series_equal(a, b)


def test_mensual_retrasa_series_de_fred_y_calcula_vrp():
    dias = pd.bdate_range("2000-01-03", "2000-04-28")
    m = pd.DataFrame({"mkt": 0.001, "rf": 0.0001}, index=dias)
    vix = pd.Series(20.0, index=dias)
    vxv = pd.Series(25.0, index=dias)
    mens = {k: pd.Series([1.0, 2.0, 3.0, 4.0], index=pd.date_range("2000-01-01", periods=4, freq="MS"))
            for k in ("GS10", "TB3MS", "BAA", "AAA")}
    mens["GS10"] = mens["GS10"] + 1
    df = lab7.mensual(m, vix, vxv, mens)
    assert pd.isna(df["TERM"].iloc[0]) and df["TERM"].iloc[1] == pytest.approx(1.0)
    assert df["SLOPE"].iloc[0] == pytest.approx(0.8)
    assert df["VRP"].iloc[0] == pytest.approx(400 / 12 / 1e4 - df["rv"].iloc[0])
    assert pd.isna(df["y"].iloc[-1])


def test_valor_economico_es_cero_si_el_modelo_es_la_media():
    pr = lab7.pronosticos(_df(n=260), pd.Period("1996-01", "M"))
    pr["igual"] = pr["media"]
    rf = pd.Series(0.002, index=pr.index)
    assert lab7.valor_economico(pr, "igual", rf, 0.0001) == pytest.approx(0.0, abs=1e-12)
