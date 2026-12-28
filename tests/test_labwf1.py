"""LAB-WF1: revivir año por año la manera de elegir ideas."""

import numpy as np
import pandas as pd

from herramientas import labwf1 as wf
from probable import experimentador as ex
from probable import memoria_larga as ml


def _mercado(semilla: int, efecto: float = 0.0) -> ex.Mercado:
    rng = np.random.default_rng(semilla)
    ses = [d.date() for d in pd.bdate_range("2010-01-04", "2024-12-31")]
    cols = [*ml.REPRESENTANTES, *(f"I49_{k}" for k in range(12)), *(f"I12_{k}" for k in range(9))]
    r = rng.normal(0, 0.01, (len(ses), len(cols))) + rng.normal(0.0003, 0.008, (len(ses), 1))
    m = ex.Mercado(pd.DataFrame(100 * np.cumprod(1 + r, 0), index=ses, columns=cols), dict.fromkeys(cols, 4e-4))
    if efecto:  # una ganancia que dura: los cinco días después de cada fin de mes
        pos = {d: i for i, d in enumerate(ses)}
        for d in m.eventos["fin_mes"]:
            r[pos[d] + 1:pos[d] + 6, :len(ml.REPRESENTANTES)] += efecto
        m = ex.Mercado(pd.DataFrame(100 * np.cumprod(1 + r, 0), index=ses, columns=cols), m.costos)
    return m


def test_con_precios_al_azar_no_pasa_y_con_una_ganancia_que_dura_si():
    nada = wf.estudio(_mercado(1), 1000, tuple(range(2016, 2025)))
    algo = wf.estudio(_mercado(1, 0.004), 1000, tuple(range(2016, 2025)))
    assert not nada["pasa"] and nada["todo"]["media_pb"] < 10 and "No pasa" in wf.texto(nada)
    assert algo["un_activo"]["p"] < 0.05 and algo["un_activo"]["media_pb"] > nada["un_activo"]["media_pb"]


def test_elegir_no_mira_lo_que_viene():
    m = _mercado(2)
    e = ex.Espec("fin_mes", "SPY", 1, 5, "largo")
    i = wf.Idea(m, e, {})
    antes = wf.elegida(i, 0, 700, 1500)
    i.g[i.sal >= 1500] += 1
    assert wf.elegida(i, 0, 700, 1500) == antes
    ent, x = wf.siguiente(i, 1500, 1760)
    assert (ent >= 1500).all() and (ent < 1760).all() and len(x) == len(ent)


def test_los_meses_vacios_guardan_su_lugar():
    x = pd.Series(np.random.default_rng(0).normal(0.2, 1, 40).cumsum() / 5 + 0.1, index=range(40))
    lejos = pd.Series(x.to_numpy(), index=range(0, 400, 10))  # a diez meses uno de otro no hay vecinos que descontar
    t = x.mean() / (x.std(ddof=0) / np.sqrt(len(x)))
    assert abs(wf.p_meses(lejos) - wf.stats.t.sf(t, 39)) < 1e-12 and wf.p_meses(x) > wf.p_meses(lejos)
