import numpy as np
import pandas as pd
import pytest

from herramientas import vigilar_lab14 as v


def _cierres(n):
    dias = pd.bdate_range("2026-12-09", periods=n)
    cols = [v.MERCADO, *[a for x in v.ETF.values() for a in x]]
    rng = np.random.default_rng(1)
    return pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.01, (n, len(cols))), axis=0)), index=dias, columns=cols)


def test_calienta_antes_de_evaluar():
    assert v.evaluar(_cierres(100))["estado"] == "calentando"


def test_evalua_con_datos_suficientes():
    r = v.evaluar(_cierres(v.CALENTAMIENTO + 120))
    assert r["estado"] == "vigilando" and r["dias evaluados"] > 0


def test_rechaza_datos_sellados():
    c = _cierres(10)
    c.index = pd.bdate_range("2026-12-01", periods=10)
    with pytest.raises(ValueError):
        v.evaluar(c)
