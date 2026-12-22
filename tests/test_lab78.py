import numpy as np
import pandas as pd

from herramientas import lab78
from probable import estrategias_diarias as ed


def _barras(n=700, activos=("AAA", "BBB"), semilla=3):
    rng = np.random.default_rng(semilla)
    filas = []
    fechas = pd.bdate_range("2019-01-01", periods=n, tz="America/New_York")
    for a in activos:
        c = 100 * np.exp(np.cumsum(rng.normal(0.0003, 0.012, n)))
        o = c * (1 + rng.normal(0, 0.004, n))
        for f, oo, cc in zip(fechas, o, c, strict=True):
            filas.append({"symbol": a, "timestamp": f, "open": oo, "high": max(oo, cc) * 1.004,
                          "low": min(oo, cc) * 0.996, "close": cc, "volume": float(rng.integers(1e6, 3e6))})
    return pd.DataFrame(filas)


def test_senales_sin_mirar_adelante():
    b = _barras(activos=("AAA",)).set_index("timestamp")
    s1 = ed.senales(b)
    s2 = ed.senales(b.iloc[:500])
    pd.testing.assert_frame_equal(s1.iloc[:500], s2)  # cortar el futuro no cambia el pasado
    assert set(np.unique(s1.to_numpy())) <= {-1, 0, 1}
    assert (s1.iloc[:200][list(ed.ESTRATEGIAS)] == 0).all().all()


def test_jurado_solo_usa_el_pasado():
    S, R, _C, _act, _fechas = lab78.panel(_barras())
    ap = lab78.jurado(S, R, 60, 0.0, "global")
    R2 = R.copy()
    R2[400:] = -R2[400:]  # cambiar el futuro
    ap2 = lab78.jurado(S, R2, 60, 0.0, "global")
    assert (ap[:401] == ap2[:401]).all()  # la apuesta del día 400 se decide antes de conocer R[400]


def test_jurado_aprende_una_estrategia_que_acierta():
    S, R, C, _act, fechas = lab78.panel(_barras())
    k = list(ed.ESTRATEGIAS).index("impulso_20")
    S[:, :, k] = np.sign(np.nan_to_num(R)).astype(np.int8)  # una estrategia «adivina» (trampa a propósito)
    ap = lab78.jurado(S, R, 60, 0.0, "global")
    m = lab78.medir(ap, R, C, fechas, ("2020-01-01", "2021-12-31"))
    assert m["acierto_%"] > 90
