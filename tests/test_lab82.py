from datetime import date

import numpy as np
import pandas as pd

from herramientas import lab82


def test_anios_del_plazo():
    assert lab82.anios("10-Year") == 10 and round(lab82.anios("29-Year 11-Month"), 2) == 29.92


def _subastas(n=40):
    fechas = pd.bdate_range("2016-01-04", periods=n * 5)[::5]
    rng = np.random.default_rng(2)
    return pd.DataFrame({"auction_date": fechas.strftime("%Y-%m-%d"), "security_type": "Note",
                         "security_term": "10-Year", "original_security_term": "10-Year",
                         "inflation_index_security": "N", "floating_rate": "N",
                         "bid_to_cover_ratio": rng.normal(2.5, 0.2, n).round(3).astype(str),
                         "primary_dealer_accepted": rng.normal(20, 3, n).round(1).astype(str),
                         "comp_accepted": "100"})


def test_debilidad_solo_usa_subastas_anteriores():
    df = _subastas()
    s1 = lab82.senales(df)
    df2 = df.copy()
    df2.loc[df2.index[-1], "bid_to_cover_ratio"] = "9.9"
    s2 = lab82.senales(df2)
    assert np.allclose(s1.debilidad.to_numpy()[:-1], s2.debilidad.to_numpy()[:-1])
    assert set(s1.activo) == {"TLT"} and not lab82.senales(df.assign(inflation_index_security="Y")).shape[0]


def _velas(dias):
    filas = []
    for d in dias:
        for hm, o, c in [(930, 100, 100), (1300, 100, 100), (1315, 100, 101), (1545, 101, 102)]:
            filas.append({"fecha": d, "hm": hm, "open": o, "close": c})
    return pd.DataFrame(filas)


def test_entra_a_las_1315_y_sale_al_cierre():
    dias = [date(2016, 1, 4), date(2016, 1, 5)]
    s = pd.DataFrame({"fecha": [dias[0]], "plazo": [10.0], "activo": ["TLT"], "debilidad": [1.0]})
    b = {"TLT": _velas(dias)}
    t = lab82.operaciones(s, b, "mismo_dia")
    assert abs(t.r.iloc[0] - 0.02) < 1e-12 and t.signo.iloc[0] == -1  # floja: contra el bono
    t = lab82.operaciones(s, b, "dia_siguiente")
    assert abs(t.r.iloc[0] - 0.02) < 1e-12
