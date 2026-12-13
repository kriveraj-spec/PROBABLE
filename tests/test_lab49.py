import numpy as np
import pandas as pd

from herramientas import lab49


def _matriz(n=60, semilla=0):
    rng = np.random.default_rng(semilla)
    fechas = pd.bdate_range("2021-01-04", periods=n)
    v = 100 * np.exp(np.cumsum(rng.normal(0, 0.002, (n, 26)), axis=1) + np.arange(n)[:, None] * 0.001)
    return pd.DataFrame(v, index=fechas, columns=range(26))


def test_rasgos_no_miran_el_futuro():
    m = _matriz()
    d1 = lab49.decisiones(m, "SPY", m)
    m2 = m.copy()
    m2.loc[:, 18:] *= 1.5  # cambia velas posteriores a la última decisión (franja 17)
    d2 = lab49.decisiones(m2, "SPY", m2)
    cols = [c for c in lab49.RASGOS if c not in ("ayer", "gap")]  # ayer/gap usan el cierre previo, que sí cambió
    hoy = d1.fecha == d1.fecha.min()
    pd.testing.assert_frame_equal(d1.loc[hoy & (d1.franja == 17), cols].reset_index(drop=True),
                                  d2.loc[hoy & (d2.franja == 17), cols].reset_index(drop=True))
    assert not np.allclose(d1.loc[hoy & (d1.franja == 17), "r"], d2.loc[hoy & (d2.franja == 17), "r"])


def test_aprende_en_linea_una_regla_sembrada():
    rng = np.random.default_rng(1)
    n = 20000
    fechas = np.repeat(pd.bdate_range("2018-01-01", periods=n // 20), 20)
    x = rng.normal(0, 1, (n, len(lab49.RASGOS)))
    r = 0.001 * np.sign(x[:, 0]) * (rng.random(n) < 0.7) - 0.001 * np.sign(x[:, 0]) * (rng.random(n) < 0.3) + rng.normal(0, 1e-4, n)
    d = pd.DataFrame({"fecha": fechas, "franja": 5, "activo": "SPY", "r": r, "costo": 0.0})
    o = lab49.simular(d, x, np.column_stack([np.ones(n), np.sign(x[:, 0])]), "2018-01-01", 0.1, 0.02)
    tarde = o.fecha >= o.fecha.iloc[n // 2]
    voto = np.where(o.p_log >= 0.5, 1, -1)[tarde]
    assert lab49.medir(o.loc[tarde], voto)["acierto"] > 0.6
    vh = np.where(o.p_hedge >= 0.5, 1, -1)[tarde]
    assert lab49.medir(o.loc[tarde], vh)["acierto"] > 0.6
    # el primer día no sabe nada: probabilidad 0,5 exacta
    assert np.allclose(o.p_log.iloc[:20], 0.5)


def test_analisis_completo_con_datos_sinteticos():
    mats = {a: _matriz(1100, i) for i, a in enumerate(["SPY", "QQQ", "GLD", "TLT"])}
    for m in mats.values():
        m.index = pd.bdate_range("2017-06-01", periods=len(m))
    texto = "\n".join(lab49.analizar(mats, 3))
    assert "Corrida principal" in texto and "3 simulaciones" in texto and "nan" not in texto.split("## 3")[0].lower()
