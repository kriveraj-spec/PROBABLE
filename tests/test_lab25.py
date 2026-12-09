import numpy as np
import pandas as pd

from herramientas import lab25


def test_realizada_suma_intradia_y_noche():
    filas = []
    for k, d in enumerate(pd.bdate_range("2024-01-02", periods=30)):
        t0 = pd.Timestamp(d.date()).tz_localize("America/New_York") + pd.Timedelta(hours=9, minutes=30)
        base = 100 * (1.01 ** k)  # salto nocturno de 1 % y día plano
        filas += [{"timestamp": (t0 + pd.Timedelta(minutes=15 * j)).tz_convert("UTC"), "close": base} for j in range(26)]
    s = lab25.intradia.sesion(pd.DataFrame(filas)).sort_values("inicio")
    cierre, sigma = lab25.realizada(s, minimo=5)
    assert len(cierre) == 30
    assert np.isclose(sigma.iloc[-1], np.log(1.01) * np.sqrt(252) * 100, rtol=1e-6)
