import numpy as np
import pandas as pd

from herramientas import activos, analizar


def _barras(n=60, seed=0):
    rng = np.random.default_rng(seed)
    t = pd.date_range("2026-12-09 14:30", periods=n, freq="15min", tz="UTC")
    return pd.DataFrame({"timestamp": t, "close": 100 * np.exp(np.cumsum(rng.normal(0, 0.002, n)))})


def test_costos_cripto_y_acciones():
    assert analizar.costo("SPY", None) < 3e-4
    assert analizar.costo("BTC/USD", (100.0, 100.02)) > 2 * analizar.TARIFA_CRIPTO


def test_ficha_completa_sin_red():
    z = {h: np.random.default_rng(h).standard_normal(3000) for h in (1, 2, 5)}
    texto, _cierres, filas = analizar.ficha("SPY", _barras(), None, z)
    assert [f["horizonte"] for f in filas] == list(analizar.HORIZONTES)
    anchos = [f["p95"] - f["p05"] for f in filas]
    assert anchos == sorted(anchos)  # el rango se ensancha con el horizonte
    assert all(0 < f["tamano"] <= 1 for f in filas)
    assert "Qué haría y por qué" in texto and "Confianza" in texto


def test_sin_historia_ni_barras():
    texto, _, filas = analizar.ficha("PEPE/USD", pd.DataFrame(columns=["timestamp", "close"]), None, {})
    assert filas == [] and "Aún no hay barras" in texto
    assert activos.validar(pd.Series(dtype=float, index=pd.DatetimeIndex([])), 1)["suficiente"] is False
