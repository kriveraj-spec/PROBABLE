import numpy as np
import pandas as pd

from probable import cuenta


def _datos(n=30):
    idx = pd.bdate_range("2026-12-09", periods=n)
    c = pd.DataFrame({"SPY": 100 * np.cumprod(1 + np.where(np.arange(n) % 2, 0.01, -0.005))}, index=idx)
    diario = [{"fecha": str(d.date()), "activo": "SPY", "tamano": 0.5} for d in idx]
    return c, diario


def test_mantener_sigue_al_mercado_desde_el_dia_siguiente():
    c, d = _datos()
    k = cuenta.simular(c, d, cuenta.politica_mantener, costo=0.0)
    assert k["valor"].iloc[0] == cuenta.CAPITAL and k["exposicion"].iloc[0] == 0
    esperado = cuenta.CAPITAL * c["SPY"].iloc[-1] / c["SPY"].iloc[1]
    assert np.isclose(k["valor"].iloc[-1], esperado)


def test_tamano_reduce_exposicion_y_paga_costos():
    c, d = _datos()
    k = cuenta.simular(c, d, cuenta.politica_tamano)
    assert np.isclose(k["exposicion"].iloc[1:].mean(), 0.5, atol=0.06)
    assert k["costo"].sum() > 0


def test_sin_pronosticos_no_opera():
    c, _ = _datos()
    k = cuenta.simular(c, [], cuenta.politica_mantener)
    assert (k["valor"] == cuenta.CAPITAL).all()
