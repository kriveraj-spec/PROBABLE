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
    n = len(pd_.ACTIVOS) - len(pd_.VOL_PROPIA)  # bonos y oro esperan 20 sesiones de su propia volatilidad
    d = pd_.actualizar([], cierres.iloc[:1], vix, cal)
    assert len(d) == n and all("resultado" not in p for p in d)
    d = pd_.actualizar(d, cierres, vix, cal)
    assert len(d) == n and all(p["resultado"]["subio"] for p in d)
    assert pd_.agregados(d)["calificados"] == n


def test_bonos_y_oro_usan_su_propia_volatilidad_tras_calentar():
    idx = pd.bdate_range("2026-12-09", periods=30)
    rng = np.random.default_rng(4)
    cierres = pd.DataFrame({a: 100 * np.cumprod(1 + rng.normal(0, 0.01, 30)) for a in pd_.ACTIVOS}, index=idx)
    vix = pd.Series(20.0, index=idx)
    cal = {a: rng.standard_normal(3000) for a in pd_.ACTIVOS}
    d = pd_.actualizar([], cierres, vix, cal)
    oro = [p for p in d if p["activo"] == "GLD"]
    assert len(oro) == 1 and 5 < oro[0]["vix"] < 40 and oro[0]["vix"] != 20.0


def test_escala_aprendida_guarda_la_volatilidad_sin_corregir():
    z = np.random.default_rng(5).standard_normal(4000)
    diario = [{"fecha": f"2026-12-{i:02d}", "activo": "SPY", "h": 5, "vix": 20.0,
               "resultado": {"r": 2 * float(pn.escala(20.0)) * z[i]}} for i in range(60)]
    k = pn.ajuste_aprendido(z, np.array([p["resultado"]["r"] / float(pn.escala(p["vix"])) for p in diario]))
    assert 1.3 < k <= 1.5


def test_sorpresas_por_regimen_avisa_con_datos_suficientes():
    def p(vix, r):
        return {"vix": vix, "p05": -0.03, "p95": 0.03, "resultado": {"r": r}}
    diario = [p(35, -0.06)] * 8 + [p(35, 0.0)] * 17 + [p(12, 0.0)] * 25 + [p(18, 0.01)] * 5
    tabla, avisos = pn.sorpresas_por_regimen(diario, (15.0, 22.0))
    assert tabla["tensión"]["sorpresas_abajo"] == 8 and tabla["normal"]["calificados"] == 5
    assert any("tensión" in a and "se queda corto" in a for a in avisos)
    assert any("calma" in a and "demasiado ancho" in a for a in avisos)
    assert not any("normal" in a for a in avisos)


def test_calibracion_por_tramos():
    p = np.array([0.02] * 100 + [0.15] * 100)
    y = np.array([1] * 2 + [0] * 98 + [1] * 15 + [0] * 85)
    f = pn.calibracion(p, y)
    assert [x["casos"] for x in f] == [100, 100]
    assert np.isclose(f[0]["real"], 0.02) and np.isclose(f[1]["anunciada"], 0.15)


def test_horizonte_corto_se_pronostica_y_califica_al_dia_siguiente():
    idx = pd.bdate_range("2026-12-09", periods=3)
    cierres = pd.DataFrame({a: [100.0, 101.0, 102.0] for a in pd_.ACTIVOS}, index=idx)
    vix = pd.Series(20.0, index=idx)
    z = np.random.default_rng(9).standard_normal(3000)
    cal = {a: z for a in pd_.ACTIVOS}
    d = pd_.actualizar([], cierres.iloc[:1], vix, cal, {1: cal, 2: cal})
    corto = [p for p in d if p["h"] == pd_.CORTO]
    assert len(corto) == len(pd_.ACTIVOS) - len(pd_.VOL_PROPIA)
    largo = next(p for p in d if p["h"] == 5 and p["activo"] == "SPY")
    spy = next(p for p in corto if p["activo"] == "SPY")
    assert spy["p95"] < largo["p95"] and spy["tamano"] >= largo["tamano"] * 0.99
    d = pd_.actualizar(d, cierres.iloc[:2], vix, cal, {1: cal, 2: cal})
    assert all("resultado" in p for p in d if p["h"] == pd_.CORTO and p["fecha"] == "2026-12-09")
    assert not any("resultado" in p for p in d if p["h"] in (2, 5))
    assert len([p for p in d if p["h"] == 2]) == 2 * (len(pd_.ACTIVOS) - len(pd_.VOL_PROPIA))
