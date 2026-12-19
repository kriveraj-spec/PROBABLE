import numpy as np
import pandas as pd

from probable import zona_ruido as zr


def _velas(dias: int, deriva_dia: np.ndarray | None = None, semilla: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(semilla)
    fechas = pd.bdate_range("2016-01-04", periods=dias)
    filas, precio = [], 100.0
    for i, f in enumerate(fechas):
        inicio = pd.Timestamp(f).tz_localize("America/New_York") + pd.Timedelta(hours=9, minutes=30)
        mu = 0.0 if deriva_dia is None else deriva_dia[i] / zr.VELAS
        for k in range(zr.VELAS):
            o = precio
            precio = o * np.exp(mu + rng.normal(0, 0.001))
            filas.append({"symbol": "SPY", "timestamp": (inicio + pd.Timedelta(minutes=15 * k)).tz_convert("UTC"),
                          "open": o, "close": precio, "vwap": (o + precio) / 2, "volume": 1000.0})
    return pd.DataFrame(filas)


def test_bordes_sin_mirar_el_futuro():
    b = _velas(40)
    m = zr.matrices(b)
    a1, _ = zr.bordes(m)
    # cambiar el día 30 en adelante no cambia los bordes de los días anteriores (el día 30 usa su propia apertura)
    b2 = b.copy()
    tarde = pd.to_datetime(b2.timestamp) >= pd.Timestamp(m["fechas"][30]).tz_localize("America/New_York").tz_convert("UTC")
    b2.loc[tarde, ["open", "close", "vwap"]] *= 1.3
    a2, _ = zr.bordes(zr.matrices(b2))
    np.testing.assert_allclose(a1[:30], a2[:30])


def test_tendencia_dentro_del_dia_gana_y_cierra_al_final():
    # días con tendencia fuerte en el día (la mitad sube, la mitad baja): el impulso intradía gana bruto
    deriva = np.where(np.arange(120) % 2 == 0, 0.02, -0.02)
    m = zr.matrices(_velas(120, deriva))
    neto, n = zr.operar(m, 0.0)
    assert n > 50
    assert neto.mean() > 0


def test_ruido_puro_pierde_los_costos():
    m = zr.matrices(_velas(200, semilla=3))
    con, n = zr.operar(m, 0.001)
    sin, _ = zr.operar(m, 0.0)
    assert n > 0
    assert con.sum() < sin.sum()


def test_retraso_cero_es_igual_a_lab67():
    from herramientas import lab67b
    m = zr.matrices(_velas(80, np.where(np.arange(80) % 2 == 0, 0.02, -0.02)))
    s0 = lab67b.con_retraso(m, 0.0002, 0)
    s, _ = zr.operar(m, 0.0002)
    pd.testing.assert_series_equal(s0, s)
