import numpy as np
import pandas as pd

from probable import lab9


def _datos(n=260, semilla=3, persistencia=0.0):
    rng = np.random.default_rng(semilla)
    idx = pd.period_range("1990-01", periods=n, freq="M")
    r = {}
    for m in ("ACC_EEUU", "JPY", "UST10"):
        e = rng.normal(0, 0.04, n)
        x = np.zeros(n)
        for i in range(1, n):
            x[i] = persistencia * x[i - 1] + e[i]
        r[m] = x
    macro = pd.DataFrame({"TERM": rng.normal(1, 0.5, n), "CREDIT": rng.normal(1, 0.2, n)}, index=idx)
    return pd.DataFrame(r, index=idx), macro


def test_rasgos_y_objetivo_alineados():
    r, macro = _datos()
    t = lab9.rasgos(r, macro)
    fila = t.loc[(t["mercado"] == "JPY") & (t["mes"] == pd.Period("2000-01", "M"))].iloc[0]
    assert np.isclose(fila["y"] * fila["sigma"], r.at[pd.Period("2000-02", "M"), "JPY"])


def test_walk_forward_no_mira_el_futuro():
    r, macro = _datos()
    inicio, fin = pd.Period("2004-01", "M"), pd.Period("2008-12", "M")
    a = lab9.walk_forward(lab9.rasgos(r, macro), inicio, fin)
    r2 = r.copy()
    r2.loc[pd.Period("2006-06", "M"):] *= -3  # futuro alterado
    b = lab9.walk_forward(lab9.rasgos(r2, macro), inicio, fin)
    corte = a["mes"] < pd.Period("2006-05", "M")
    pd.testing.assert_frame_equal(a.loc[corte].reset_index(drop=True), b.loc[corte].reset_index(drop=True))


def test_ridge_aprende_persistencia():
    r, macro = _datos(n=400, persistencia=0.3)
    pr = lab9.walk_forward(lab9.rasgos(r, macro), pd.Period("2010-01", "M"), pd.Period("2022-12", "M"))
    real = pr.apply(lambda f: r.at[f["mes"] + 1, f["mercado"]], axis=1)
    assert np.corrcoef(pr["RIDGE"], real)[0, 1] > 0.15
