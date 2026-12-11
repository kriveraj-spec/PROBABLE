import numpy as np
import pandas as pd

from herramientas import lab41


def _barras(n_dias: int = 8) -> pd.DataFrame:
    filas, precio = [], 100.0
    rng = np.random.default_rng(1)
    for d in pd.bdate_range("2023-03-01", periods=n_dias):
        base = pd.Timestamp(d.strftime("%Y-%m-%d") + " 09:30", tz="America/New_York")
        for k in range(26):
            o = precio
            precio *= 1 + rng.normal(0, 0.002)
            filas.append({"symbol": "SPY", "timestamp": base.tz_convert("UTC") + pd.Timedelta(minutes=15 * k),
                          "open": o, "high": max(o, precio), "low": min(o, precio), "close": precio,
                          "volume": 1000.0, "trade_count": 10.0, "vwap": (o + precio) / 2})
    return pd.DataFrame(filas)


def test_rasgos_no_miran_adelante():
    b = _barras()
    x = lab41.rasgos_activo(b)
    b2 = b.copy()
    ultimo = b2.timestamp.max()
    b2.loc[b2.timestamp == ultimo, "close"] *= 2  # cambiar el futuro no cambia los rasgos de antes
    x2 = lab41.rasgos_activo(b2)
    cols = [c for c in lab41.PROPIOS if c not in ("r5d",)]
    pd.testing.assert_frame_equal(x[cols].reset_index(drop=True), x2[cols].reset_index(drop=True))
    assert set(x.franja) <= set(lab41.FRANJAS)


def test_vix_es_del_dia_anterior():
    x = pd.DataFrame({"fecha": pd.to_datetime(["2023-03-02"]), "franja": [1], "activo": ["SPY"], "desde_ap": [0.0],
                      "r": [0.01]})
    vix = pd.Series([15.0, 30.0], index=pd.to_datetime(["2023-03-01", "2023-03-02"]))
    assert lab41.con_mercado(x, vix).vix.iloc[0] == 15.0


def test_opera_solo_con_confianza_alta():
    x = pd.DataFrame({"activo": ["SPY"] * 3, "r": [0.01, -0.01, 0.02], "fecha": pd.to_datetime(["2023-01-03"] * 3)})
    e = lab41.operar(x, np.array([0.9, 0.52, 0.1]), 0.3)
    assert list(e.dir) == [1.0, -1.0]
    assert np.isclose(e.bruto.iloc[1], -0.02)
