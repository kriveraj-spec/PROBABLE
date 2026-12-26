from datetime import date

import numpy as np
import pandas as pd
import pytest

from herramientas.cx04 import cortar, libro, posiciones, resumen
from probable.consejo import _sentido


def test_tope():
    def filas():
        yield b"Date,Close"
        yield b"2024-12-31,1"
        raise AssertionError

    assert len(list(cortar(filas()))) == 2


@pytest.mark.parametrize("k", [1, 2])
def test_sin_futuro(k):
    x = pd.DataFrame({a: np.linspace(100, 70, 60) for a in ("spy", "tlt", "gld")})
    antes = posiciones(x, k)
    assert antes[:21].all() and not antes[21:].any()
    x.iloc[27:] = 999
    np.testing.assert_array_equal(antes[:28], posiciones(x, k)[:28])


def test_costes():
    w = np.array([1, 1, 0, 1])
    assert np.exp(libro(w, np.zeros(4)).sum()) == pytest.approx((1 - 0.000118) ** 4)
    assert resumen(libro(0 * w, np.ones(4))) == [0, 0]


def test_testigo_del_cambio_de_lado_en_consejo():
    fechas = [date(2024, 1, 31), date(2024, 2, 20), date(2024, 2, 21)]
    x = {
        a: pd.DataFrame({"fecha": fechas, "close": v})
        for a, v in [("SPY", [100, 99, 101]), ("TLT", [100] * 3)]
    }
    assert _sentido(x, fechas[-1], fechas[-1])("SPY", "TLT") == 1
    assert _sentido(x, fechas[-1], date(2024, 2, 22))("SPY", "TLT") == -1
