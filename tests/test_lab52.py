import numpy as np
import pandas as pd

from herramientas import lab52


def _cripto(dias, mov):
    filas = []
    for d, m in zip(dias, mov):
        for h, p in (("15:45", 100.0), ("09:30", 100.0 * np.exp(m))):
            dia = d - pd.tseries.offsets.BDay(1) if h == "15:45" else d
            t = pd.Timestamp(f"{dia.date()} {h}", tz="America/New_York").tz_convert("UTC")
            filas.append({"timestamp": t, "close": p})
    return pd.DataFrame(filas)


def test_noche_usa_16h_previo_y_9_45_del_dia():
    dias = pd.bdate_range("2023-01-02", periods=4)
    c = _cripto(dias, [0.0, 0.02, -0.01, 0.03])
    n = lab52.noche(c, pd.DatetimeIndex(dias))
    assert round(n.loc[dias[1]], 4) == 0.02 and round(n.loc[dias[2]], 4) == -0.01


def test_probar_detecta_una_relacion_sembrada():
    rng = np.random.default_rng(0)
    idx = pd.bdate_range("2021-01-04", periods=800)
    n = pd.Series(rng.normal(0, 0.02, 800), index=idx)
    r = pd.Series(0.002 * np.sign(n) + rng.normal(0, 0.004, 800), index=idx)
    h1, h2 = lab52.votos(n)
    assert lab52.probar(r, h1, 0.0001)["p"] < 0.01
    assert (h2 != 0).sum() < (h1 != 0).sum()
