import numpy as np
import pandas as pd

from herramientas import pronostico_diario as pd_
from probable import pronostico as pn


def test_tabla_z_alinea_el_futuro_solo_en_r():
    idx = pd.bdate_range("2020-01-01", periods=30)
    c = pd.Series(np.arange(100, 130, dtype=float), index=idx)
    v = pd.Series(20.0, index=idx)
    t = pn.tabla_z(c, v)
    assert len(t) == 25
    assert t["r"].iloc[0] == c.iloc[5] / c.iloc[0] - 1
    assert np.isclose(t["s"].iloc[0], 0.2 * np.sqrt(5 / 252))


def test_mas_vix_mas_rango_y_menos_tamano():
    z = np.random.default_rng(0).standard_normal(5000)
    a = pn.pronosticar(z, 15, 100, "2026-12-10", "SPY")
    b = pn.pronosticar(z, 40, 100, "2026-12-10", "SPY")
    assert b.p95 - b.p05 > a.p95 - a.p05 and b.tamano < a.tamano and b.p_caida > a.p_caida
    assert a.p05 < a.p50 < a.p95 and 0 < a.tamano <= 1


def test_aprende_solo_con_datos_suficientes():
    z = np.random.default_rng(1).standard_normal(5000)
    assert pn.ajuste_aprendido(z, 2 * z[:10]) == 1.0
    assert pn.ajuste_aprendido(z, 2 * z[:100]) > 1.3


def test_diario_califica_y_no_duplica():
    idx = pd.bdate_range("2026-12-09", periods=8)
    cierres = pd.DataFrame({a: np.linspace(100, 107, 8) for a in pd_.ACTIVOS}, index=idx)
    vix = pd.Series(20.0, index=idx[:1])
    cal = {a: np.random.default_rng(2).standard_normal(3000) for a in pd_.ACTIVOS}
    d = pd_.actualizar([], cierres.iloc[:1], vix, cal)
    assert len(d) == 4 and all("resultado" not in p for p in d)
    d = pd_.actualizar(d, cierres, vix, cal)
    assert len(d) == 4 and all(p["resultado"]["subio"] for p in d)
    assert pd_.agregados(d)["calificados"] == 4
