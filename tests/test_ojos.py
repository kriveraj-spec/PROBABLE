import numpy as np
import pandas as pd
import pytest

from herramientas import laboj1
from probable import ojos


def barras(n=60, semilla=0, desde="2020-01-02"):
    rng = np.random.default_rng(semilla)
    filas, p = [], 100.0
    for d in pd.bdate_range(desde, periods=n, tz="America/New_York"):
        x = (p * np.exp(np.cumsum(rng.normal(0, 0.0005, 390)))).reshape(26, 15)
        p = x[-1, -1]
        filas.append(pd.DataFrame({
            "timestamp": [d + pd.Timedelta(minutes=570 + 15 * k) for k in range(26)], "open": x[:, 0],
            "high": x.max(1), "low": x.min(1), "close": x[:, -1], "volume": rng.lognormal(10, 0.3, 26)}))
    return pd.concat(filas, ignore_index=True)


@pytest.fixture(scope="module")
def paneles():
    return [ojos.panel(barras(260, i), a) for i, a in enumerate(["SPY", "AAA", "BBB"])]


@pytest.fixture(scope="module")
def prf(paneles):
    return ojos.perfil(paneles, "2030-01-01")


def test_no_mira_el_futuro(prf):
    """Cambiar todo lo posterior a la vela k de la última sesión no altera ningún rasgo hasta k."""
    b = barras(40)
    k = 11
    corte = b.timestamp.iloc[-26 + k]
    otro = b.copy()
    otro.loc[otro.timestamp > corte, ["open", "high", "low", "close"]] *= 1.2
    otro.loc[otro.timestamp > corte, "volume"] *= 9
    trunco = b.loc[b.timestamp <= corte]
    for lado in (1, -1):
        base = ojos.rasgos(ojos.panel(b, "X"), prf, lado)
        for x in (otro, trunco):
            r = ojos.rasgos(ojos.panel(x, "X"), prf, lado)
            for n in base:
                np.testing.assert_allclose(r[n][-1, :k + 1], base[n][-1, :k + 1], err_msg=n)


def test_minimo_es_el_maximo_de_cabeza(prf):
    """El mínimo de un gráfico es el máximo del gráfico invertido: mismas distancias y mismos resultados."""
    b = barras(40).drop(columns="volume").assign(volume=1.0)
    b["vwap"] = np.sqrt(b.high * b.low)
    inv = b.assign(open=1e4 / b.open, high=1e4 / b.low, low=1e4 / b.high, close=1e4 / b.close, vwap=1e4 / b.vwap)
    a, c = ojos.panel(b, "X"), ojos.panel(inv, "X")
    fa, fc = ojos.rasgos(a, prf, -1), ojos.rasgos(c, prf, 1)
    for n in ("d", "d_opuesto", "ap", "r4", "edad", "toques", "mecha", "gap", "ayer"):
        np.testing.assert_allclose(fa[n], fc[n], atol=1e-8, err_msg=n)
    np.testing.assert_allclose(ojos.resultado(a, -1)[0], ojos.resultado(c, 1)[0])


def test_resultado_contra_calculo_directo(paneles):
    p = paneles[0]
    y, sube = ojos.resultado(p, 1)
    for i, k in ((5, 3), (50, 12), (100, 24)):
        assert y[i, k] == float(p.h[i, k + 1:].max() <= p.h[i, :k + 1].max())
        assert sube[i, k] == pytest.approx(np.log(p.h[i, k + 1:].max() / p.c[i, k]))
    assert np.isnan(y[:, 25]).all()


def test_hueco_anula_las_miradas_siguientes(prf):
    b = barras(30)
    b = b.drop(index=b.index[-26 + 8])
    f = ojos.rasgos(ojos.panel(b, "X"), prf, 1)
    assert np.isfinite(f["d"][-1, :8]).all() and np.isnan(f["d"][-1, 8:]).all()


def test_dia_corto_termina_a_la_una(prf):
    b = barras(30)
    dia = b.timestamp.iloc[-1].date()
    p = ojos.panel(b, "X", {dia})
    assert p.velas_dia[-1] == 14 and np.isnan(p.c[-1, 14:]).all() and p.completa[-1]
    t = ojos.tabla([p], prf, 1)
    u = t.loc[t.fecha == pd.Timestamp(dia)]
    assert u.k.max() == 12 and u.franja.max() == ojos.HASTA  # 12:45, con una vela por delante, equivale a las 15:45


def test_con_precios_al_azar_los_detalles_no_ganan(paneles, prf):
    """Control negativo: en un paseo aleatorio la distancia ayuda frente a la hora; los detalles no añaden nada."""
    t = ojos.tabla(paneles, prf, 1)
    corte = t.fecha.quantile(0.6)
    m = ojos.entrenar(t.loc[t.fecha <= corte])
    e = laboj1.medir(ojos.mirar(t.loc[t.fecha > corte], m))
    assert e.b_distancia.mean() < 0.8 * e.b_hora.mean()
    assert e.b_ojos.mean() > 0.98 * e.b_distancia.mean()
    assert 0.8 < e.bajo90_q.mean() < 0.97


def test_banda_nunca_por_debajo_de_lo_ya_hecho(paneles, prf):
    t = ojos.tabla(paneles, prf, -1)
    v = ojos.mirar(t, ojos.entrenar(t))
    assert (v.q10 >= v.ext - 1e-12).all() and (v.q10 <= v.q50 + 1e-12).all() and (v.q50 <= v.q90 + 1e-12).all()


def test_holm():
    assert laboj1.holm({"a": 0.001, "b": 0.03, "c": 0.04}) == {"a": True, "b": False, "c": False}
