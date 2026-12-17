"""cerebro-v1 (LAB-59): no mira adelante, espera sin evidencia, encuentra una señal plantada y la explica."""

import numpy as np
import pandas as pd

from probable import cerebro_integrado as cb
from probable import graficos, velas
from tests.test_autoaprendiz import barras


def tabla(dias: int = 80) -> pd.DataFrame:
    bs = pd.concat([barras(dias, i, s) for i, s in enumerate(["SPY", "QQQ", "TLT", "GLD"])], ignore_index=True)
    x = velas.con_mercado(pd.concat([velas.rasgos_activo(b, a) for a, b in bs.groupby("symbol")], ignore_index=True), fed=set())
    g = pd.concat([graficos.rasgos(b, a) for a, b in bs.groupby("symbol")], ignore_index=True)
    x = x.merge(g, on=["activo", "inicio"], how="left")
    x[graficos.RASGOS] = x[graficos.RASGOS].fillna(0.0)
    return cb.preparar(x, cb.diario(bs)), bs


def test_rasgos_diarios_son_de_ayer():
    _, bs = tabla()
    d = cb.diario(bs)
    r = cb.rasgos_diarios(d)
    corte = d.fecha.sort_values().unique()[60]
    d2 = d.copy()
    d2.loc[d2.fecha >= corte, ["close", "high", "low"]] *= 1.3
    r2 = cb.rasgos_diarios(d2)
    a = r.loc[r.fecha <= corte].set_index(["fecha", "activo"])[cb.RASGOS_DIARIOS].sort_index()
    b = r2.loc[r2.fecha <= corte].set_index(["fecha", "activo"])[cb.RASGOS_DIARIOS].sort_index()
    pd.testing.assert_frame_equal(a, b)  # lo del día de corte solo cambia los rasgos del día siguiente


def test_encuentra_y_explica_una_senal_y_no_mira_adelante():
    x, _ = tabla()
    s = np.sign(x.d_tendencia50).replace(0, 1)
    x["R_al cierre de mañana"] = s * 0.02
    out = cb.recorrer(x, cb.Cerebro())
    v = out.loc[(out.dir != 0) & ~out.explora].iloc[-200:]
    assert (v.plazo == "al cierre de mañana").mean() > 0.6
    assert v.porque.str.contains("tendencia de 50 días").mean() > 0.5
    # Cambiar resultados que aún no vencieron no cambia decisiones pasadas.
    k = len(x) // 2
    y = x.copy()
    for p in cb.PLAZOS:
        y.loc[pd.to_datetime(y[f"fin_{p}"], utc=True) > pd.to_datetime(y.decision.iloc[k], utc=True), f"R_{p}"] *= -1
    out2 = cb.recorrer(y, cb.Cerebro())
    assert (out2.iloc[:k].dir == out.iloc[:k].dir).all()
    c = cb.Cerebro()
    cb.recorrer(x, c)
    assert np.allclose(cb.Cerebro.de_dict(c.a_dict()).pesos("2 h"), c.pesos("2 h"))


def test_vivo_decide_en_plazo_una_vez_y_escribe_informe(monkeypatch):
    from herramientas import cerebro_vivo as cv
    monkeypatch.setattr(cv, "ENTRADA", "2000-01-01")
    x, _ = tabla()
    ahora = pd.to_datetime(x.decision.iloc[-3]) + pd.Timedelta(minutes=21)
    xx, nuevas = cv.correr(x, cb.Cerebro(), [], ahora)
    assert nuevas and all(n["plazo"] in (*cb.PLAZOS, "esperar") and 0 <= n["p_sube_2h"] <= 1 for n in nuevas)
    _, otra = cv.correr(x, cb.Cerebro(), nuevas, ahora)
    assert otra == []
    texto = cv.informe(cv.calificar(nuevas, xx), cb.Cerebro(), "prueba", ahora)
    assert "Últimas decisiones" in texto


def test_v2_espera_sin_senal_y_entra_cuando_demostro_que_acierta():
    x, _ = tabla(120)
    rng = np.random.default_rng(1)
    for p in cb.PLAZOS:
        x[f"R_{p}"] = rng.normal(0, 0.01, len(x))
    ruido = cb.recorrer(x, cb.Cerebro(version=cb.VERSION2))
    assert (ruido.dir != 0).mean() < 0.05  # sin señal no se convence: espera
    s = np.sign(x.d_tendencia50).replace(0, 1)
    x["R_al cierre de mañana"] = s * 0.02
    c = cb.Cerebro(version=cb.VERSION2)
    out = cb.recorrer(x, c)
    assert c.calibracion("al cierre de mañana")[2] > 0  # ya demostró que su predicción se cumple
    v = out.iloc[-300:]
    assert (v.plazo == "al cierre de mañana").mean() > 0.5 and not out.explora.any()
    c2 = cb.Cerebro.de_dict(c.a_dict())
    assert c2.autocalibra and np.isclose(c2.calibracion("2 h")[1], c.calibracion("2 h")[1])


def test_vivo_v2_firma_con_su_version_y_muestra_calibracion(monkeypatch):
    from herramientas import cerebro_vivo as cv
    monkeypatch.setattr(cv, "ENTRADA", "2000-01-01")
    x, _ = tabla()
    ahora = pd.to_datetime(x.decision.iloc[-3]) + pd.Timedelta(minutes=21)
    c = cb.Cerebro(version=cb.VERSION2)
    xx, nuevas = cv.correr(x, c, [], ahora)
    assert nuevas and {n["autor"] for n in nuevas} == {cb.VERSION2}
    texto = cv.informe(cv.calificar(nuevas, xx), c, "prueba", ahora)
    assert "Límite bajo" in texto and "cerebro-v2" in texto


def test_v3_jurado_solo_deja_votar_al_rasgo_que_acierta():
    x, _ = tabla(120)
    rng = np.random.default_rng(2)
    for p in cb.PLAZOS:
        x[f"R_{p}"] = rng.normal(0, 0.01, len(x))
    assert (cb.recorrer(x, cb.Cerebro(version=cb.VERSION3)).dir != 0).mean() < 0.05
    x["R_al cierre de mañana"] = np.sign(x.d_tendencia50).replace(0, 1) * 0.02
    c = cb.Cerebro(version=cb.VERSION3)
    out = cb.recorrer(x, c)
    _beta, bajo = c.veredicto("al cierre de mañana")
    assert bajo[c.nombres.index("d_tendencia50")] > 0 and (bajo > 0).sum() < 10
    v = out.iloc[-300:]
    assert (v.plazo == "al cierre de mañana").mean() > 0.5
    assert v.loc[v.dir != 0].porque.str.contains("tendencia de 50 días").mean() > 0.8
    c2 = cb.Cerebro.de_dict(c.a_dict())
    assert c2.jurado and np.allclose(c2.veredicto("2 h")[0], c.veredicto("2 h")[0])


def test_vivo_v3_muestra_jurado(monkeypatch):
    from herramientas import cerebro_vivo as cv
    monkeypatch.setattr(cv, "ENTRADA", "2000-01-01")
    x, _ = tabla()
    ahora = pd.to_datetime(x.decision.iloc[-3]) + pd.Timedelta(minutes=21)
    c = cb.Cerebro(version=cb.VERSION3)
    xx, nuevas = cv.correr(x, c, [], ahora)
    assert {n["autor"] for n in nuevas} == {cb.VERSION3}
    assert "Jurado de rasgos" in cv.informe(cv.calificar(nuevas, xx), c, "prueba", ahora)
