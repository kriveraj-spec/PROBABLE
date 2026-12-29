"""LAB-HL2: la nota no mira el futuro, las cerradas cuentan y sin habilidad no pasa."""

import numpy as np
import pandas as pd
import pytest

from herramientas import labhl2 as h


def _detalle(r, desde="2023-06-01", paso=14, valor=50_000.0):
    t = pd.date_range(desde, periods=len(r) + 1, freq=f"{paso}D")
    v = valor * np.cumprod(np.r_[1, 1 + np.array(r)])
    ms = [int(x.timestamp() * 1000) for x in t]
    return {"portfolio": [["allTime", {"accountValueHistory": [[m, str(x)] for m, x in zip(ms, v, strict=True)], "pnlHistory": [[m, str(x - valor)] for m, x in zip(ms, v, strict=True)]}]]}


def test_rendimiento_no_se_infla_con_depositos_y_corta_en_2024():
    c = h.curva(_detalle([0.1, -0.05] * 30))
    assert c.index.max() < h.SELLO and c.r.iloc[1] == pytest.approx(0.1) and c.r.iloc[2] == pytest.approx(-0.05)
    d = _detalle([0.0])
    d["portfolio"][0][1]["accountValueHistory"][1][1] = "1050000"  # entra un millón; gana 0
    assert h.curva(d).r.iloc[1] == 0


def test_la_nota_no_mira_el_futuro_y_la_cerrada_cuenta():
    r = [0.02] * 14 + [-0.9] + [0.0] * 20
    q = h.panel({"a": h.curva(_detalle(r)), "cierra": h.curva(_detalle([0.02] * 14 + [-0.5]))})
    a = q[q.boveda == "a"]
    assert (a.neto < -0.8).any() and a.ganancia[a.fecha <= "2023-12-10"].min() > 0
    assert (q[q.boveda == "cierra"].neto <= 0).any()


def test_la_que_cierra_antes_de_entrar_no_cuenta():
    d = _detalle([0.02] * 14)  # último punto con dinero: 2023-12-14
    p = d["portfolio"][0][1]
    p["accountValueHistory"][-1][1] = "0"
    q = h.panel({"a": h.curva(d), "b": h.curva(_detalle([0.02] * 20))})
    assert not (q[q.boveda == "a"].fecha >= "2023-12-01").any() and (q.boveda == "b").any()


def test_sin_habilidad_no_pasa_y_con_habilidad_si():
    g = np.random.default_rng(3)
    azar = {str(i): h.curva(_detalle(g.normal(0, 0.08, 40))) for i in range(400)}
    buenas = {str(i): h.curva(_detalle(g.normal(0.05 if i < 60 else -0.01, 0.03, 40))) for i in range(400)}
    for c, espera in ((azar, False), (buenas, True)):
        q = h.panel(c)
        res = {k: h.juicio(h.elegir(q, n)) for k, n in ((h.H1, "ganancia"), (h.H2, "pareja"))}
        pasa = h.veredicto(res)
        assert all(pasa.values()) == espera and any(pasa.values()) == espera and "H1" in h.informe(res, pasa, "")
