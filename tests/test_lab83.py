from datetime import date

import numpy as np
import pandas as pd

from herramientas import lab83


def test_lee_simbolo_y_articulo_de_la_lista():
    w = "|-\n|{{NyseSymbol|MMM}}\n|[[3M]]\n|-\n| {{NasdaqSymbol|AAPL}} || [[Apple Inc.|Apple]] ||\n|{{NyseSymbol|BRK.B}}||[[Berkshire Hathaway]]"
    e = lab83.empresas(w)
    assert list(e.simbolo) == ["MMM", "AAPL", "BRK.B"] and list(e.titulo) == ["3M", "Apple Inc.", "Berkshire Hathaway"]


def test_pico_solo_mira_dias_anteriores():
    fechas = [d.date() for d in pd.date_range("2016-01-01", periods=60)]
    v = pd.DataFrame({"simbolo": "A", "fecha": fechas, "visitas": 1000})
    v.loc[40, "visitas"] = 5000
    ev = lab83.picos(v)
    assert list(ev.fecha) == [fechas[40]]
    v.loc[41:, "visitas"] = 100000  # el futuro no cambia el pico del día 40
    assert fechas[40] in set(lab83.picos(v).fecha)


def test_entra_dos_sesiones_despues_del_pico():
    fechas = [d.date() for d in pd.bdate_range("2016-01-04", periods=40)]
    rng = np.random.default_rng(0)
    c = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.01, (40, 25)), 0)), index=fechas,
                     columns=["SPY", *[f"S{i}" for i in range(24)]])
    o = c.shift(1).fillna(c)
    ev = pd.DataFrame({"fecha": [fechas[10]], "simbolo": ["S0"], "anomalia": [2.0]})
    t = lab83.medir(ev, o, c, 5)
    assert t.entrada.iloc[0] == fechas[12]
    assert lab83.resumen(t, (date(2016, 1, 1), date(2016, 12, 31)), 1.0)["eventos"] == 1
