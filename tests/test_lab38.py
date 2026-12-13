import numpy as np
import pandas as pd

from herramientas.lab38 import tabla
from probable import intradia


def test_escala_b_solo_usa_velas_cerradas_de_la_sesion():
    rng = np.random.default_rng(0)
    filas = []
    for d in pd.bdate_range("2021-03-01", periods=3):
        t0 = pd.Timestamp(d.date()).tz_localize("America/New_York") + pd.Timedelta(hours=9, minutes=30)
        p = 100.0
        for k in range(26):
            p *= 1 + rng.normal(0, 0.002)
            filas.append({"timestamp": (t0 + pd.Timedelta(minutes=15 * k)).tz_convert("UTC"), "close": p})
    s = intradia.sesion(pd.DataFrame(filas)).sort_values("inicio").reset_index(drop=True)
    sigma = pd.Series(0.2, index=s.fecha.unique())
    prf = intradia.perfil(s)
    t = tabla(s, sigma, prf)
    assert np.allclose(t.loc[t.franja == 0, "sb"], t.loc[t.franja == 0, "sa"])  # al abrir no hay información nueva
    # cambiar precios futuros (después de la vela f + 8) no cambia la escala de la vela f
    s2 = s.copy()
    s2.loc[s2.franja > 20, "close"] *= 1.05
    t2 = tabla(s2, sigma, prf)
    comun = t.index.intersection(t2.index)
    assert np.allclose(t.loc[comun, "sb"], t2.loc[comun, "sb"])
