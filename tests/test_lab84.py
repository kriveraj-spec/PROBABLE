from datetime import date

import numpy as np
import pandas as pd

from herramientas import lab84


def _precios(n=600):
    fechas = [d.date() for d in pd.bdate_range("2016-01-04", periods=n)]
    rng = np.random.default_rng(4)
    cols = ["SPY", "TLT", "IEF", "QQQ", "IWM", "EFA"]
    return pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.01, (n, len(cols))), 0)), index=fechas, columns=cols)


def test_componentes_y_cuenta_sin_mirar_el_futuro():
    c = _precios()
    f = list(c.index)
    ev = pd.DataFrame({"tipo": ["fed", "subasta"], "dir": [1, -1], "entrada": [f[100], f[200]], "salida": [f[101], f[205]],
                       "r": [0.01, -0.02]})
    u, pos = lab84.componentes(c, ev)
    assert u.loc[f[101], "fed"] > 0.009 and u.loc[f[205], "subastas"] > 0.019
    assert (pos.subastas_tlt.loc[f[201]:f[205]] == -1).all() and pos.subastas_tlt.loc[f[200]] == 0
    # cambiar un precio futuro no cambia el rebalanceo de meses anteriores
    c2 = c.copy()
    c2.iloc[-1] *= 2
    u2, _ = lab84.componentes(c2, ev)
    assert np.allclose(u.rebalanceo.iloc[:400], u2.rebalanceo.iloc[:400])
    m = lab84.medir(lab84.cuenta(u, lab84.PAPER, lab84.COMPONENTES), c.SPY.pct_change().fillna(0), ("2016-01-01", "2018-06-01"))
    assert m["final"] > 0 and 0 <= m["caida_%"] <= 100
    assert set(lab84.igual_riesgo(u)) == {"rebalanceo", "pares", "fed", "subastas"}
    assert lab84.solapes(u, pos, lab84.PAPER, ("2016-01-01", "2018-06-01"))["dias_subastas"] == 5
    assert date(2016, 1, 4) in u.index
