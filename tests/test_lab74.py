import numpy as np
import pandas as pd

from herramientas import lab74


def _precios():
    fechas = [d.date() for d in pd.bdate_range("2022-01-03", "2022-06-30")]
    rng = np.random.default_rng(0)
    c = pd.DataFrame({"SPY": np.cumprod(1 + rng.normal(0, 0.01, len(fechas))),
                      "TLT": np.cumprod(1 + rng.normal(0, 0.01, len(fechas)))}, index=fechas)
    return c


def test_meses_senal_seis_antes_del_fin():
    c = _precios()
    x = lab74.meses(c)
    assert len(x) == 5  # enero no tiene cierre del mes anterior
    feb = x.iloc[0]
    dias_feb = [d for d in c.index if d.month == 2]
    assert feb.senal == dias_feb[-6] and feb.mes == dias_feb[-1]
    esperado = (c.loc[dias_feb[-1], "SPY"] / c.loc[dias_feb[-6], "SPY"]) - (c.loc[dias_feb[-1], "TLT"] / c.loc[dias_feb[-6], "TLT"])
    assert np.isclose(feb.final, esperado)


def test_probar_signo():
    x = pd.DataFrame({"mtd": [0.05, -0.04, 0.03], "final": [-0.01, 0.02, -0.005]})
    r = lab74.probar(x, 0.0)
    assert r["media_pb"] > 0 and r["acierto_%"] == 100
