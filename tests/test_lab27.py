import numpy as np
import pandas as pd

from herramientas import lab27


def test_eventos_y_senal():
    idx = pd.bdate_range("2023-01-02", periods=60)
    spy = pd.Series(100.0, index=idx)
    a = pd.Series(100.0, index=idx)
    a.iloc[11:] = 110.0  # reacción de +10 % al reporte del día 10
    a.iloc[25:] = 115.0  # deriva posterior
    e = lab27.eventos("X", [str(idx[10].date())], a, spy)
    assert len(e) == 1 and np.isclose(e.ear.iloc[0], 0.10)
    s = lab27.senalar(e)
    assert s.senal.iloc[0] == 1 and np.isclose(s.neto.iloc[0], 5 / 110 - lab27.COSTO)
