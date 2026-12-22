import numpy as np
import pandas as pd

from herramientas import lab79


def _barras(semilla=5):
    rng = np.random.default_rng(semilla)
    fechas = pd.bdate_range("2014-01-01", "2019-12-31", tz="America/New_York")
    filas = []
    for a in ("SPY", "AAA", "BBB", "CCC", "DDD", "EEE"):
        r = rng.normal(0, 0.01, len(fechas))
        # Patrón plantado: el día que sigue a un jueves sube (el rendimiento de t→t+1 sube si t es jueves).
        jueves = np.array([f.weekday() == 3 for f in fechas])
        r[1:][jueves[:-1]] = np.abs(r[1:][jueves[:-1]])
        c = 100 * np.exp(np.cumsum(r))
        for f, cc in zip(fechas, c, strict=True):
            filas.append({"symbol": a, "timestamp": f, "open": cc, "high": cc * 1.005, "low": cc * 0.995, "close": cc,
                          "volume": float(rng.integers(1e6, 2e6))})
    return pd.DataFrame(filas)


def test_aprende_un_patron_plantado_sin_mirar_adelante(monkeypatch):
    monkeypatch.setattr(lab79, "ELEGIR", (2017, 2018))
    monkeypatch.setattr(lab79, "VERIFICAR", (2019, 2019))
    monkeypatch.setattr(lab79, "MIN_ENTRENO", 500)
    X, R, C, _act, fechas, nombres = lab79.matrices(_barras())
    assert len(nombres) == X.shape[2]
    P = lab79.probabilidades(X, R, fechas)
    anios = np.array([f.year for f in fechas])
    assert np.isnan(P[anios < 2017]).all()  # nada antes de tener años de entrenamiento
    d = lab79.apuestas(P, 0.1)
    m = lab79.medir(d, R, C, fechas, (2019, 2019))
    assert m["apuestas"] > 0 and m["acierto_%"] > 65 and m["extra_acierto_pp"] > 10


def test_cambiar_el_futuro_no_cambia_lo_ya_predicho(monkeypatch):
    monkeypatch.setattr(lab79, "ELEGIR", (2017, 2018))
    monkeypatch.setattr(lab79, "VERIFICAR", (2018, 2018))
    monkeypatch.setattr(lab79, "MIN_ENTRENO", 500)
    X, R, _C, _act, fechas, _nombres = lab79.matrices(_barras())
    P1 = lab79.probabilidades(X, R, fechas)
    anios = np.array([f.year for f in fechas])
    R2 = R.copy()
    R2[anios == 2018] *= -1
    P2 = lab79.probabilidades(X, R2, fechas)
    np.testing.assert_allclose(P1[anios == 2017], P2[anios == 2017])
