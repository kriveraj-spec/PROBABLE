import numpy as np
import pandas as pd

from probable import minutos as mn


def _barras(dias=25, simbolo="SPY", semilla=0):
    rng = np.random.default_rng(semilla)
    filas = []
    for d in pd.bdate_range("2022-01-03", periods=dias):
        t0 = pd.Timestamp(d.date()).tz_localize("America/New_York") + pd.Timedelta(hours=9, minutes=30)
        precio = 100 * np.exp(np.cumsum(rng.normal(0, 5e-4, mn.MINUTOS)))
        for k in range(mn.MINUTOS):
            o = precio[k - 1] if k else precio[0]
            c = precio[k]
            filas.append({"symbol": simbolo, "timestamp": (t0 + pd.Timedelta(minutes=k)).tz_convert("UTC"), "open": o,
                          "high": max(o, c) * 1.0001, "low": min(o, c) * 0.9999, "close": c, "volume": rng.integers(100, 1000)})
    return pd.DataFrame(filas)


def test_panel_y_futuro():
    p = mn.panel(_barras(3), "SPY")
    assert p.c.shape == (3, mn.MINUTOS)
    y = mn.futuro(p, 5)
    assert np.isclose(y[0, 10], p.c[0, 15] / p.o[0, 11] - 1)
    assert np.isnan(y[0, -5:]).all()


def test_rasgos_sin_mirar_adelante():
    p = mn.panel(_barras(25), "SPY")
    f1 = mn.rasgos(p)
    k = 200
    q = mn.Panel(p.simbolo, p.fechas, p.o.copy(), p.h.copy(), p.lo.copy(), p.c.copy(), p.v.copy())
    for arr in (q.o, q.h, q.lo, q.c):
        arr[:, k + 1:] *= 1.05
    q.v[:, k + 1:] *= 3
    f2 = mn.rasgos(q)
    for nombre in mn.RASGOS:
        a, b = f1[nombre][:, : k + 1], f2[nombre][:, : k + 1]
        assert np.allclose(a, b, equal_nan=True), nombre
    r1, r2 = mn.reglas(f1), mn.reglas(f2)
    for nombre in r1:
        assert np.allclose(r1[nombre][:, : k + 1], r2[nombre][:, : k + 1], equal_nan=True), nombre


def test_costo_acciones_medio_tick():
    p = mn.panel(_barras(2, "NVDA"), "NVDA")
    c = mn.costo(p, "NVDA")
    assert np.all(c >= 2 * (0.3e-4 + 1e-4) - 1e-12)
