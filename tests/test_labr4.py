import numpy as np
import pandas as pd

from herramientas import labr4 as r4


def test_mes_de_resultados_a_mano():
    r = pd.Series([1, -1, -1, 1, 1, 1, -1, 1, 1, 1, -1, 1], pd.period_range("1950-01", periods=12, freq="M"), dtype=float)
    # ene sin historia; feb tras enero +; abr porque enero +; may porque abr +; jul porque abr +; ago no (jul −); oct no (jul −); nov tras oct +
    assert list(r4.b1_meses(r)) == [False, True, False, True, True, False, True, False, False, False, True, False]


def test_senal_de_correlacion_igual_a_pandas_y_sin_futuro():
    g = np.random.default_rng(0)
    comun = g.normal(0, 1, (300, 1)) * np.where(np.arange(300) > 200, 1.5, 0.3)[:, None]
    x = pd.DataFrame(comun + g.normal(0, 1, (300, 5)), pd.bdate_range("1950", periods=300))
    s = r4.b2_senal(x)
    def media(n, t):
        c = x.iloc[t - n + 1:t + 1].corr().to_numpy()
        return c[np.triu_indices(5, 1)].mean()
    for t in range(70, 300, 7):
        assert s.iloc[t] == (media(20, t) > 1.19 * media(60, t))
    assert s.iloc[205:240].any() and not s.iloc[:59].any()
    y = x.copy()
    y.iloc[250:] *= -3
    assert r4.b2_senal(y).iloc[:250].equals(s.iloc[:250])


def _panel(n=200, m=3, semilla=1):
    g = np.random.default_rng(semilla)
    f = [d.date() for d in pd.bdate_range("2022-01-03", periods=n)]
    c = pd.DataFrame(100 * np.exp(np.cumsum(g.normal(0.002, 0.01, (n, m)), 0)), f, ["AAPL", "MSFT", "KO"][:m])
    o = c.shift(1).fillna(100.0)
    return {"open": o, "close": c, "high": np.maximum(o, c) * 1.002, "low": np.minimum(o, c) * 0.998}


def test_hueco_a_mano():
    p = _panel()
    assert not r4.b3_hueco(p).to_numpy().any()  # sin huecos no hay señal
    t = next(i for i in range(120, 199) if p["close"]["AAPL"].iloc[i - 1] > p["close"]["AAPL"].iloc[i - 20:i].mean())
    p["open"].iloc[t, 0] = p["low"].iloc[t - 1, 0] * 0.97
    s = r4.b3_hueco(p)
    assert s.iloc[t, 0] == -1 and s.to_numpy().sum() == -1
    res, n = r4.medir_hueco(p)
    assert n == 1 and res["juicio"]["n"] == 1


def _historia(semilla, efecto=0.0):
    g = np.random.default_rng(semilla)
    f = pd.bdate_range("1926-07-01", "2024-12-31")
    comun = g.normal(0.0003, 0.008, len(f))
    ind = pd.DataFrame(comun[:, None] + g.normal(0, 0.008, (len(f), 10)), f)
    m = ind.mean(axis=1)
    if efecto:
        s = r4.b2_senal(ind).shift(1, fill_value=False) | r4.b2_senal(ind).shift(2, fill_value=False)
        m = m - efecto * s
    return m, ind


def test_al_azar_no_pasa_y_un_efecto_plantado_se_ve():
    nada = {"juicio": {"x": -1, "neto": -1, "p": 1.0, "n": 1, "gana": 0}, "autor": {"x": -1, "neto": -1, "p": 1.0, "n": 1, "gana": 0}}
    b1, b2, riesgo = r4.medir_historicas(*_historia(3))
    assert not any(r4.veredicto(b1, b2, nada).values())
    assert b1["juicio"]["n"] > 150 and b1["juicio"]["n"] == b1["mitad1"]["n"] + b1["mitad2"]["n"]
    b1, b2, riesgo = r4.medir_historicas(*_historia(4, efecto=0.004))
    pasa = r4.veredicto(b1, b2, nada)
    assert pasa[r4.B2] and not pasa[r4.B1]
    assert "nan" not in r4.informe(b1, b2, nada, riesgo, pasa, 1).lower().replace("ganan", "")
