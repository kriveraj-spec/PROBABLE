import numpy as np
import pandas as pd
import pytest

from herramientas import labpv1
from probable import ojos
from probable import previsor as pv
from tests.test_ojos import barras


@pytest.fixture(scope="module")
def mundo():
    paneles = [ojos.panel(barras(320, i, "2020-09-01"), a) for i, a in enumerate(["SPY", "AAA", "BBB"])]
    prf = ojos.perfil(paneles, "2030-01-01")
    return paneles, prf


def test_resultados_a_mano(mundo):
    paneles, prf = mundo
    p, i, k = paneles[1], 100, 11
    for lado in (1, -1):
        f = pv.futuros(p, prf, lado).set_index(["fecha", "k"]).loc[(p.fechas[i], k)]
        c = np.log(p.c[i, k])
        alto = np.log(np.r_[p.h[i, k + 1:], p.h[i + 1]]) - c
        bajo = c - np.log(np.r_[p.lo[i, k + 1:], p.lo[i + 1]])
        a, b = (alto, bajo) if lado > 0 else (bajo, alto)
        assert f.subem == pytest.approx(a.max()) and f.fin == pytest.approx(lado * (np.log(p.c[i, -1]) - c))
        ia, ib = (next((j for j, x in enumerate(z) if x >= pv.BARRERA * f.sm), 99) for z in (a, b))
        assert np.isnan(f.primero) if ia == ib else f.primero == float(ia < ib)


def test_no_mira_el_futuro(mundo):
    """Cambiar lo que viene después de la hora no mueve el movimiento normal ni los rasgos."""
    _, prf = mundo
    b = barras(40)
    k = pv.HORAS[2]
    corte = b.timestamp.iloc[-52 + k]  # penúltima sesión
    otro = b.copy()
    otro.loc[otro.timestamp > corte, ["open", "high", "low", "close"]] *= 1.2
    x, y = (f.loc[f.k == k].iloc[-2] for f in (pv.futuros(ojos.panel(z, "X"), prf, 1) for z in (b, otro)))
    assert x.sm == pytest.approx(y.sm) and x.fecha == y.fecha and x.subem != y.subem


def test_vecinos_iguales_a_la_busqueda_directa():
    r = np.random.default_rng(0)
    z, d = r.normal(size=(50, 4)).astype(np.float32), r.normal(size=(500, 4)).astype(np.float32)
    v = pv.vecinos(z, d, 7, lote=13)
    for i in range(50):
        assert set(v[i]) == set(np.argsort(((d - z[i]) ** 2).sum(axis=1))[:7])


def test_esperar_no_gana_en_un_paseo_al_azar_y_paga_lo_que_dice():
    t = pd.DataFrame({"activo": "A", "fecha": pd.Timestamp("2022-01-03"), "lado": -1, "s": 0.01,
                      "sube": [0.0052, 0.004, 0.02], "fin": [-0.003, -0.002, 0.01]})
    p = np.tile(np.where(pv.REJILLA <= 0.5, 0.7, 0.3), (3, 1))
    p[2] = 0.1  # nada llega a 60 %: entra ya
    w = pv.esperar(t, p)
    assert w.espera.tolist() == [True, True, False] and w.llego.tolist() == [True, False, False]
    np.testing.assert_allclose(w.gana, [50.0, -20.0, 0.0])


def falsa(efecto, semilla=0, n=520, activos=6):
    """Tabla inventada: `u` depende de la tendencia del día si hay efecto; nadie sabe qué toca primero."""
    r = np.random.default_rng(semilla)
    fechas = pd.bdate_range("2020-06-01", "2022-12-30")[:n + 160]
    idx = pd.MultiIndex.from_product([[f"A{i}" for i in range(activos)], fechas, pv.HORAS[:2], [1, -1]],
                                     names=["activo", "fecha", "k", "lado"])
    t = idx.to_frame(index=False)
    for c in pv.RASGOS:
        t[c] = r.normal(size=len(t)).astype(np.float32)
    for u in ("u_hoy", "u_manana"):
        t[u] = np.abs(r.normal(size=len(t))) * np.exp(efecto * t.ap)
    t["s"], t["sube"] = 0.01, 0.01 * t.u_hoy
    t["fin"], t["primero"] = r.normal(0, 0.01, len(t)), r.integers(0, 2, len(t)).astype(float)
    return t


@pytest.mark.parametrize("efecto", [0.0, 0.5])
def test_azar_no_pasa_y_un_efecto_plantado_se_ve(efecto, monkeypatch):
    monkeypatch.setattr(pv, "VECINOS", 300)
    r = labpv1.estudiar(falsa(efecto), vueltas=40, hoja=100)
    assert r["pasa"]["H1"] == r["pasa"]["H2"] == bool(efecto) and not r["pasa"]["H3"]
    assert any("Holm" in x for x in labpv1.escribir(r, 1))


def test_no_aprende_de_respuestas_que_aun_no_se_saben():
    t = pd.DataFrame({"fecha": pd.to_datetime(["2021-12-30", "2021-12-31", "2021-12-31"])})
    assert len(labpv1.conocido(t, "hoy")) == 3 and len(labpv1.conocido(t, "manana")) == 1
