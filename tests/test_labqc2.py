import numpy as np
import pandas as pd

from herramientas import labqc2 as lab

SIMBOLOS = [s for f, i in lab.MEZCLAS.values() for s in (*f, i)]


def precios(extra=0.0):
    rng = np.random.default_rng(3)
    d = pd.bdate_range("2016-01-04", "2024-12-31")
    m = rng.normal(0.0004, 0.01, len(d))
    return pd.DataFrame({s: 100 * np.cumprod(1 + m + (0 if s in ("SPY", "EFA") else extra)) for s in SIMBOLOS}, d)


def test_empieza_en_el_primer_mes_completo():
    c = precios()
    c.loc[:"2016-03-10", "IMTM"] = np.nan
    r = lab.mensuales(c)
    assert str(r.index[0]) == "2016-04"
    assert np.isclose(r["SPY"].iloc[0], c.loc["2016-04", "SPY"].iloc[-1] / c.loc["2016-03", "SPY"].iloc[-1] - 1)


def test_sin_ventaja_pierde_el_costo_y_con_ventaja_pasa():
    x = lab.estudio(lab.mensuales(precios()))
    assert not x["pasa"] and np.isclose(x["tramos"]["promedio"]["ventaja"], -12 * lab.COSTO)
    x = lab.estudio(lab.mensuales(precios(0.0001)))
    assert x["pasa"] and "SE PROPONE" in lab.informe(x)
