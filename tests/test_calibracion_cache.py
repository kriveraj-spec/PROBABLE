import numpy as np
import pandas as pd
import pytest

from herramientas import pronostico_diario as pdx


def test_la_nube_usa_la_distribucion_guardada(tmp_path, monkeypatch):
    fechas = pd.bdate_range("2010-01-01", periods=300)
    rng = np.random.default_rng(1)
    cierre = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.01, len(fechas)))), index=fechas)
    monkeypatch.setattr(pdx, "fred", lambda s: pd.Series(20.0, index=fechas))
    monkeypatch.setattr(pdx.stooq, "leer", lambda a: pd.DataFrame({"cierre": cierre}))
    cache = tmp_path / "cal.npz"
    local = pdx.calibracion(5, cache)
    assert cache.exists() and set(local) == set(pdx.ACTIVOS)

    def sin_datos(*a):
        raise FileNotFoundError("datos/fred/VIXCLS.csv")
    monkeypatch.setattr(pdx, "fred", sin_datos)
    nube = pdx.calibracion(5, cache)
    for a in pdx.ACTIVOS:  # misma distribución: los pronósticos salen idénticos
        p1 = pdx.pn.pronosticar(local[a], 18.0, 600.0, "2026-12-10", a)
        p2 = pdx.pn.pronosticar(nube[a], 18.0, 600.0, "2026-12-10", a)
        assert p1 == p2
    with pytest.raises(KeyError):
        pdx.calibracion(1, cache)  # un horizonte que nunca se calibró no se inventa
    with pytest.raises(FileNotFoundError):
        pdx.calibracion(5, tmp_path / "no_hay.npz")
