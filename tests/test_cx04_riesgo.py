"""Controles de información, costes, tamaño y calendario. Sin datos externos."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pandas_market_calendars as mc
import pytest

from herramientas import cx04_riesgo as lab


def precios():
    dias = pd.bdate_range("2016-01-04", "2024-12-31")
    r = np.random.default_rng(261).normal(0.0002, 0.014, len(dias))
    return pd.Series(100 * np.cumprod(1 + r), index=dias)


def test_fronteras_y_espera():
    q = pd.Series([np.nan, 0, 0.01, 0.012, 0.02, 0.04, 0.04001])
    assert lab.dimensionar(q).tolist() == [0, 1, 1, 0.75, 0.5, 0.25, 0]
    assert lab.grupos(q).tolist() == [-1, 0, 0, 1, 1, 2, 2]
    with pytest.raises(ValueError):
        lab.dimensionar(q, 0)


def test_sombras_no_liquidan_al_final_y_sufren_pese_a_abstencion():
    r = np.array([0.03, -0.03, 0.02, -0.02])
    assert not lab.sombras(r, True)[:, 0].any()
    assert lab.sombras(r, True)[:, 4].tolist() == [False, True, False, True]
    np.testing.assert_allclose(lab.sombras(r)[:-1], lab.sombras(r[:-1]))


def test_veto_solo_al_vencer_y_recupera():
    r = pd.Series([-0.03] * 3 + [0.01] * 12)
    q = pd.Series(0.02, index=r.index)
    assert np.flatnonzero(lab.vetar(r, q)).tolist() == [11]


@pytest.mark.parametrize("k", [8, 9, 11, 12])
def test_decidir_sin_cierre_de_entrada_y_sin_salida(k):
    x = precios()
    i = 1580
    y = x.copy()
    y.iloc[i:] *= 1.31
    a, b = lab.preparar(x, k), lab.preparar(y, k)
    pd.testing.assert_frame_equal(
        a.iloc[: i + 2].drop(columns="r"), b.iloc[: i + 2].drop(columns="r")
    )
    if k >= 11:
        s = lab.explicar(y, k, x.index[i])
        assert s == lab.explicar(x, k, x.index[i])
        assert s["objetivo_pct"] == a.w.iloc[i + 1] * 100
        assert s["informacion_hasta"] == str(x.index[i - 1].date())
        assert s["ejemplos_previos"] <= 126
        assert len(s["por_fraccion"]) == 5


def test_memoria_aprende_a_esperar_y_reingresar():
    r = pd.Series([np.nan] + [-0.06] * 160 + [0.002] * 160)
    q = pd.Series(0.03, index=r.index)
    for frecuencia in (True, False):
        a = lab.elegir(r, q, frecuencia)
        assert a.w.iloc[100] == 0
        assert a.w.iloc[-1] == 1
        assert a.recuerdos.max() == 126


def test_incertidumbre_no_aumenta_exposicion():
    p = np.array([0, 0.01, 0.03, 0.06, 0.1])
    assert lab.admisible(p) == 1
    assert lab.admisible(lab.superior(p, 50)) < 1
    assert lab.admisible(lab.superior(p, 1000)) >= lab.admisible(lab.superior(p, 50))


def test_compra_y_venta_respetan_el_presupuesto():
    c = 0.003
    for antes, fin in [(0, 1), (1, 0.5), (0.4, 0.5), (0.25, 0)]:
        cantidad = lab.negociar(antes, fin, c)
        assert (antes + cantidad) / (1 - abs(cantidad) * c) == pytest.approx(fin)
    r = np.array([0.1, -0.1, 0.05])
    np.testing.assert_allclose(lab.cartera(r, np.ones(3)), lab.mantener(r, 1), atol=1e-14)
    np.testing.assert_allclose(lab.cartera(r, np.zeros(3)), 0)
    for malo in (-0.1, 1.1, np.nan):
        with pytest.raises(ValueError):
            lab.cartera(r, np.full(3, malo))


def test_deriva_con_un_libro_independiente():
    c = lab.COSTE
    r = np.array([0.04, -0.03, 0.1, -0.08, 0.02])
    w = np.array([0.75, 0.75, 0.25, 0.0, 1.0])
    cuenta, acciones = 1.0, 0.0
    historial = []
    for a, b in zip(r, w, strict=True):
        capital = cuenta + acciones
        # Resolver por bisección cuánto conservar tras pagar la operación.
        bajo, alto = 0.0, capital
        for _ in range(60):
            meta = (bajo + alto) / 2
            if meta < b * (capital - c * abs(meta - acciones)):
                bajo = meta
            else:
                alto = meta
        cuenta = capital - meta - c * abs(meta - acciones)
        acciones = meta * (1 + a)
        historial.append(cuenta + acciones)
    historial[-1] -= acciones * c
    np.testing.assert_allclose(np.exp(lab.cartera(r, w).cumsum()), historial, atol=1e-14)


def test_pausa_separa_retorno_total_y_ventana():
    r = np.array([0.01, 0.02])
    tramo = np.array([-0.02, 0.04])
    np.testing.assert_allclose(lab.pausa(r, tramo, np.ones(2)), lab.mantener(r, 1), atol=1e-14)
    np.testing.assert_allclose(lab.pausa(r, tramo, np.zeros(2), 0), np.log((1 + r) / (1 + tramo)))


def test_sip_no_usa_velas_despues_de_las_1115():
    h = mc.get_calendar("NYSE").schedule("2016-01-04", "2016-12-30")
    tramos = [
        pd.date_range(a, b, freq="15min", inclusive="left")
        for a, b in h.itertuples(index=False, name=None)
    ]
    t = tramos[0].append(tramos[1:])
    s = pd.DataFrame(
        {
            "inicio": t,
            "fecha": t.tz_localize(None).normalize(),
            "close": 100 * np.exp(np.cumsum(np.random.default_rng(261).normal(0, 0.001, len(t)))),
        }
    )
    s["franja"] = s.groupby("fecha").cumcount()
    spy = s.groupby("fecha").close.last()
    a = lab.dos_horas(s, spy)
    assert a.w.loc["2016-11-25"] == 1
    dia = spy.index[-2]
    s.loc[(s.fecha == dia) & (s.franja == 16), "close"] *= 1.5
    b = lab.dos_horas(s, spy)
    assert a.intra.loc[dia] != b.intra.loc[dia]
    assert a.q.loc[dia] == b.q.loc[dia] and a.w.loc[dia] == b.w.loc[dia]


def test_nulo_cuenta_empates_y_no_inventa_resolucion(monkeypatch):
    monkeypatch.setattr(lab, "SORTEOS", 512)
    y = np.repeat([2019, 2020], 5)
    r = np.arange(10) / 10000
    w = np.ones(10)
    d = lab.azar(y, r, w, 8, lab.cartera(r, w).sum())
    assert d["p"] == 1 and d["posibles"] == 1
    assert not lab.presupuesto(8, d["posibles"])["resolucion_suficiente"]
    assert lab.periodo(np.array([0, 1] * 3)) == 2


def test_cortes_y_registro():
    x = precios()
    with pytest.raises(ValueError):
        lab.explicar(x, 11, "2021-12-31")
    with pytest.raises(ValueError):
        lab.preparar(x.iloc[::-1], 12)
    for k in range(8, 13):
        f = (
            Path(__file__).resolve().parents[1]
            / "investigacion"
            / f"CX04-{chr(64 + k)}_resultado.json"
        )
        d = json.loads(f.read_text(encoding="utf8"))
        assert d["alfa"] == pytest.approx(0.05 / (k * (k + 1)))
        assert d["minimo_p"] < d["alfa"] and not d["pasa"]
        for tramo in ("diseno", "juicio"):
            v = d[tramo]
            assert sum(v["pesos"].values()) == v["n"]
            assert v["p"] == pytest.approx((1 + v["igualan"]) / 20001)
            assert v["hasta"] <= ("2021-12-31" if tramo == "diseno" else "2024-12-31")
            if k >= 11:
                assert sum(a["dias"] for a in v["grupos"].values()) == v["n"]
