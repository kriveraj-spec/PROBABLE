"""Retador (LAB-RT1): ataques sobre señales fabricadas donde se sabe la respuesta."""

from datetime import date

import numpy as np
import pandas as pd

from herramientas import labrt1
from probable import consejo as co
from probable import experimentador as ex
from probable import retador as rt


def _mercado(desde: str, hasta: str, efecto: float, semilla: int, ultimos: int = 5) -> ex.Mercado:
    ses = [d.date() for d in pd.bdate_range(desde, hasta)]
    rng = np.random.default_rng(semilla)
    r = pd.DataFrame(rng.normal(0, 0.004, (len(ses), 2)), index=ses, columns=["SPY", "TLT"])
    c = (1 + r).cumprod()
    if efecto:  # las últimas `ultimos` sesiones del mes van contra lo que hizo el mes hasta la víspera de entrar
        pos = {d: i for i, d in enumerate(ses)}
        rr = r.to_numpy(copy=True)
        for f in ex.calendarios(ses)["fin_mes"]:
            i = pos[f] - ultimos
            j = max((k for k in range(i) if ses[k].month != ses[i].month), default=None)
            if j is None or i < 1:
                continue
            p = np.cumprod(1 + rr[: i + 1], axis=0)
            gana = p[i - 1, 0] / p[j, 0] > p[i - 1, 1] / p[j, 1]
            rr[i + 1: i + 1 + ultimos, 0] += (-1 if gana else 1) * efecto / ultimos
        c = pd.DataFrame(np.cumprod(1 + rr, axis=0), index=ses, columns=["SPY", "TLT"])
    return ex.Mercado(c, {"SPY": 2e-4, "TLT": 2e-4})


REB = rt.Senal("rebalanceo", "rebalanceo", "fin_mes", -5, 0, (("SPY", "TLT"),), "contra_mes")


def test_la_verdadera_aguanta_y_el_ruido_se_rompe():
    viejo, real = _mercado("1993-06-01", "2015-12-31", 0.012, 1), _mercado("2015-10-01", "2024-12-31", 0.012, 2)
    r = rt.atacar(REB, viejo, real)
    assert r["resistencia"] == 7, r["ataques"]
    assert "no pude romperla" in rt.frase(r)
    n = rt.atacar(REB, _mercado("1993-06-01", "2015-12-31", 0, 3), _mercado("2015-10-01", "2024-12-31", 0, 4))
    assert not n["ataques"]["viejos"]["aguanta"] and n["resistencia"] < 6 and "la rompo con" in rt.frase(n)


def test_el_lado_no_mira_el_cierre_de_entrada_ni_despues():
    m = _mercado("2015-10-01", "2024-12-31", 0, 5)
    antes = rt.casos(m, REB, m.eventos["fin_mes"])
    f = m.eventos["fin_mes"][40]
    i = m.ses.index(f) - 5
    c = m.cierres.copy()
    c.iloc[i:, 0] *= 1.5  # salto en el cierre mismo de entrada
    despues = rt.casos(ex.Mercado(c, m.costos), REB, m.eventos["fin_mes"])
    assert antes.loc[antes.fecha == f, "lado"].iloc[0] == despues.loc[despues.fecha == f, "lado"].iloc[0]


def test_coincide_con_el_experimentador_sin_filtro():
    m = _mercado("2015-10-01", "2024-12-31", 0, 6)
    e = ex.Espec("fin_mes", "SPY", -2, 3, "vs_TLT")
    d = rt.casos(m, rt.de_espec(e), m.eventos["fin_mes"])
    g = ex.ganancias(m, e)
    assert np.allclose((d.bruto - d.costo).to_numpy(), g.reindex(d.fecha).to_numpy())


def test_lee_las_piezas_del_consejo_y_lo_confirmado():
    p = {x["id"]: x for x in co.leer_piezas()}
    assert rt.de_pieza(p["fed"]) is None  # entra a las 14:00: no se juzga con cierres
    e = rt.de_pieza(p["empleo"])
    assert (e.pares, e.filtro, e.entra, e.sale) == ((("SPY", "TLT"),), "tend_arriba", -1, 0)
    assert len(rt.de_pieza(p["rebalanceo_pares"]).pares) == 4
    ids = [s.id for s in labrt1.senales()]
    assert "rebalanceo" in ids and "X-84fd881af1" in ids and len(ids) == len(set(ids))


def test_fecha_viva_del_filtro():
    m = _mercado("2015-10-01", "2024-12-31", 0, 7)
    s = rt.Senal("x", "x", "fin_mes", -1, 0, (("SPY", ""),), filtro="tend_arriba", filtro_activo="SPY")
    d = rt.casos(m, s, m.eventos["fin_mes"])
    va = m.condicion("SPY", "tend_arriba")
    assert all(va[m.ses.index(f) - 2] for f in d.fecha) and d.fecha.iloc[0] > date(2015, 11, 1)


def test_contra_el_movimiento_previo_mide_lo_mismo_que_el_experimentador():
    m = _mercado("2015-10-01", "2024-12-31", 0.0, 5)
    for modo in ("revierte5", "sigue5"):
        e = ex.Espec("cupones", "TLT", -3, 2, modo, "tend_abajo")
        g = ex.ganancias(m, e)
        c = rt.casos(m, rt.de_espec(e), m.eventos["cupones"])
        assert list(c.fecha) == list(g.index)
        assert np.allclose(c.bruto - c.costo, g.to_numpy())
