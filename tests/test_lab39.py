import numpy as np
import pandas as pd

from herramientas import lab39


def _barras(dias: list[str], aperturas: list[float], cierres: list[float]) -> pd.DataFrame:
    filas = []
    for d, o, c in zip(dias, aperturas, cierres):
        base = pd.Timestamp(d + " 09:30", tz="America/New_York")
        for k in range(26):
            t = base + pd.Timedelta(minutes=15 * k)
            filas.append({"symbol": "SPY", "timestamp": t.tz_convert("UTC"), "open": o if k == 0 else 1.0,
                          "close": c if k == 25 else 1.0})
        # vela fuera de sesión: no debe usarse
        filas.append({"symbol": "SPY", "timestamp": (base + pd.Timedelta(hours=8)).tz_convert("UTC"), "open": 999.0, "close": 999.0})
    return pd.DataFrame(filas)


def test_noche_y_dia_sin_mirar_adelante():
    s = lab39.tramos(_barras(["2023-03-01", "2023-03-02", "2023-03-03"], [100, 102, 99], [101, 100, 100]))
    assert list(s.index.strftime("%Y-%m-%d")) == ["2023-03-02", "2023-03-03"]
    assert np.isclose(s.noche.iloc[0], 102 / 101 - 1)
    assert np.isclose(s.dia.iloc[0], 100 / 102 - 1)
    assert np.isclose(s.noche.iloc[1], 99 / 100 - 1)


def test_bootstrap_detecta_media_positiva_y_no_la_inventa():
    rng = np.random.default_rng(0)
    assert lab39.bootstrap(rng.normal(0.002, 0.01, 750))["p"] < 0.05
    assert lab39.bootstrap(rng.normal(-0.001, 0.01, 750))["p"] > 0.5


def test_costo_usa_el_spread_medido():
    assert np.isclose(lab39.costo("SPY"), 2 * (0.18e-4 + 1e-4))
    assert np.isclose(lab39.costo("ZZZ"), 2 * (2e-4 + 1e-4))
