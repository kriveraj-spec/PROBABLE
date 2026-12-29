"""Laboratorio de simulaciones con barras sintéticas. Sin red ni datos reales."""

import warnings

import numpy as np
import pandas as pd

from probable import g01
from probable import laboratorio as lab

warnings.filterwarnings("ignore", category=FutureWarning)


def barras(cierres, caida_intradia=None):
    """Una sesión por cierre diario; cada sesión abre y cierra al precio dado (velas planas).
    caida_intradia = (sesión, barra, precio) pone una vela baja dentro de esa sesión."""
    dias = pd.bdate_range("2024-01-02", periods=len(cierres) * 2 + 20)
    cal = g01.sesion_regular(pd.DataFrame({"timestamp": pd.to_datetime(
        [f"{d.date()} 15:00" for d in dias], utc=True), "open": 1.0, "high": 1.0, "low": 1.0,
        "close": 1.0, "volume": 1.0}))["sesion"].unique()[: len(cierres)]
    filas = []
    for s, px in zip(cal, cierres, strict=True):
        for t in pd.date_range(f"{s} 09:30", f"{s} 15:45", freq="15min", tz="America/New_York"):
            filas.append({"timestamp": t.tz_convert("UTC"), "open": px, "high": px * 1.001,
                          "low": px * 0.999, "close": px, "volume": 1000.0})
    b = pd.DataFrame(filas)
    if caida_intradia:
        s, i, px = caida_intradia
        b.loc[s * 26 + i, ["low", "close"]] = [px, px]
    return g01.sesion_regular(b)


def test_diario_no_mira_el_futuro():
    rng = np.random.default_rng(3)
    cierres = 100 * np.cumprod(1 + rng.normal(0, 0.01, 300))
    d1 = lab.diario(barras(cierres))
    cierres[-1] *= 1.2
    d2 = lab.diario(barras(cierres))
    cols = ["z", "sigma20", "tendencia", "vol_baja", "rsi2", "rango20"]
    pd.testing.assert_frame_equal(d1[cols].iloc[:-1], d2[cols].iloc[:-1])


def test_reversion_diaria_entra_en_la_apertura_siguiente_y_no_se_solapa():
    cierres = [100.0] * 25 + [95.0, 94.0, 96.0, 97.0, 98.0, 99.0]
    b = barras(cierres)
    d = lab.diario(b)
    est = lab.Estrategia("t", "diaria", "z", 1.5, dias=3)
    op = lab.operaciones(est, b, d, "SPY")
    assert len(op) == 1  # la señal del día 26 cae dentro de la operación abierta
    assert op.loc[0, "sesion"] == d.index[25]
    assert op.loc[0, "entrada"] == 94.0 and op.loc[0, "salida"] == 98.0
    assert op.loc[0, "entrada_t"] == b.loc[d.iloc[26]["i_ini"], "timestamp"]
    c = lab.costo_lado("SPY")
    assert np.isclose(op.loc[0, "r"], 98 * (1 - c) / (94 * (1 + c)) - 1)


def test_costos_hacen_perder_en_precio_plano():
    c = lab.costo_lado("XLF")
    assert 3e-4 > c > 2.5e-4  # 4,26/2 + 0,5 pb
    b = barras([100.0] * 25 + [90.0] + [90.0] * 5)
    op = lab.operaciones(lab.Estrategia("t", "diaria", "z", 1.5, 1), b, lab.diario(b), "XLF")
    assert (op["r"] < 0).all()


def test_intradia_entra_tras_la_vela_y_sale_al_cierre():
    cierres = [100.0] * 30
    b = barras(cierres, caida_intradia=(25, 4, 99.0))  # 10:30 ET de la sesión 25
    d = lab.diario(b)
    op = lab.operaciones(lab.Estrategia("t", "intradia", "caida", 0.5), b, d, "SPY")
    assert len(op) == 1
    assert op.loc[0, "entrada_t"] == b.loc[25 * 26 + 5, "timestamp"]
    assert op.loc[0, "salida"] == 100.0
    # la franja 09:30 no dispara aunque caiga
    b2 = barras(cierres, caida_intradia=(25, 0, 99.0))
    assert lab.operaciones(lab.Estrategia("t", "intradia", "caida", 0.5), b2,
                           lab.diario(b2), "SPY").empty


def test_catalogo_es_fijo_y_sin_duplicados():
    nombres = [e.nombre for e in lab.catalogo()]
    assert len(nombres) == 24 == len(set(nombres))


def test_bootstrap_max_t_separa_senal_de_ruido():
    rng = np.random.default_rng(7)
    filas = []
    for j in range(8):
        for s in range(600):
            if rng.random() < 0.3:
                x = rng.normal(0.004 if j == 0 else 0.0, 0.01)
                filas.append({"estrategia": f"e{j}", "sesion": s, "x": x})
    res = lab.bootstrap_max_t(pd.DataFrame(filas), n_rep=500).set_index("estrategia")
    assert res.loc["e0", "p_ajustado"] < 0.01
    assert (res.drop("e0")["p_ajustado"] > 0.05).all()
    assert (res["p_ajustado"] >= res["p_bruto"] - 1e-12).all()


def _excesos_sinteticos(medias, n=400, semilla=0):
    rng = np.random.default_rng(semilla)
    filas = [pd.DataFrame({"estrategia": f"e{k:02d}", "sesion": np.arange(n),
                           "x": rng.normal(m, 1.0, n)}) for k, m in enumerate(medias)]
    return pd.concat(filas, ignore_index=True)


def test_spa_no_es_mas_conservador_que_reality_check_con_variantes_pesimas():
    ex = _excesos_sinteticos([0.15] + [-1.0] * 40)
    r = lab.bootstrap_max_t(ex, n_rep=500, bloque=1.0).set_index("estrategia")
    assert r.loc["e00", "p_spa"] <= r.loc["e00", "p_ajustado"]
    assert r.loc["e00", "p_spa"] < 0.05
    assert (r.drop("e00")["p_spa"] == 1).all()


def test_spa_controla_el_error_global_bajo_la_nula():
    rechazos = 0
    for s in range(40):
        r = lab.bootstrap_max_t(_excesos_sinteticos([0.0] * 8, n=200, semilla=s), n_rep=300, bloque=1.0)
        rechazos += r["p_spa"].min() < 0.05
    assert rechazos <= 5  # 5 % esperado; holgura por 40 simulaciones


def test_bootstrap_por_lotes_da_lo_mismo_que_sumar_fila_por_fila():
    # 501 repeticiones: dos lotes completos y uno de una sola fila. Una estrategia sin huecos evita divisiones por cero.
    n, n_rep, semilla = 60, 501, 3
    r = np.random.default_rng(0)
    x, hay = r.normal(0.001, 0.01, (n, 4)), r.random((n, 4)) < 0.6
    hay[:, 0] = True
    s, k = np.nonzero(hay)
    res = lab.bootstrap_max_t(pd.DataFrame({"estrategia": k, "sesion": s, "x": x[s, k]}), n_rep=n_rep, semilla=semilla)

    rng, medias = np.random.default_rng(semilla), np.empty((n_rep, 4))
    for rep in range(n_rep):
        salto, inicio = rng.random(n) < 1 / 5.0, rng.integers(n, size=n)
        suma, cuenta, q = np.zeros(4), np.zeros(4), 0
        for i in range(n):
            q = inicio[i] if i == 0 or salto[i] else (q + 1) % n
            suma, cuenta = suma + np.where(hay[q], x[q], 0), cuenta + hay[q]
        medias[rep] = suma / cuenta
    media = np.where(hay, x, 0).sum(0) / hay.sum(0)
    t = media / medias.std(0)
    maximo = ((medias - media) / medias.std(0)).max(1)
    np.testing.assert_allclose(res["t"], t, rtol=1e-12)
    np.testing.assert_array_equal(res["p_ajustado"], [(maximo >= v).mean() for v in t])
