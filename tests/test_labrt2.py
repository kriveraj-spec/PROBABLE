"""Reto a la víspera de la Fed: el truco del mercado de vísperas mide exactamente la ventana de la regla."""

from datetime import date

import numpy as np
import pandas as pd

from herramientas import labrt2 as lab
from probable import experimentador as ex
from probable import retador as rt


def _tabla(efecto, malo=None):
    ses = pd.bdate_range("2015-12-01", "2024-12-31")
    fomc = set(ex.calendarios([d.date() for d in ses])["fomc"])
    rng = np.random.default_rng(3)
    return pd.DataFrame([{"fecha": d, "activo": a, "r": rng.normal(0, 0.001) + (efecto if a != malo else -efecto) * (d.date() in fomc)}
                         for a in lab.INDICES for d in ses])


def test_mide_la_ventana_de_las_14_a_las_1345():
    t = _tabla(0.003)
    m = lab.mercado_de_visperas(t)
    f = next(d for d in m.eventos["fomc"] if d > date(2016, 1, 1))
    c = rt.casos(m, lab.FED, [f])
    esperado = t.loc[t.fecha == pd.Timestamp(f), "r"].mean()
    assert np.isclose(c.bruto.iloc[0], esperado) and c.sale.iloc[0] == f


def test_sin_muletas_exige_que_gane_en_los_cuatro_indices():
    ses = pd.bdate_range("1993-06-01", "2015-12-31")
    viejo = ex.Mercado(pd.DataFrame(1.0, index=[d.date() for d in ses], columns=list(lab.INDICES)), {})
    bien = lab.retar(viejo, lab.mercado_de_visperas(_tabla(0.003)))
    mal = lab.retar(viejo, lab.mercado_de_visperas(_tabla(0.003, malo="IWM")))
    assert bien["ataques"]["muletas"]["aguanta"] and not mal["ataques"]["muletas"]["aguanta"]
    assert not bien["ataques"]["viejos"]["aguanta"]  # un pasado plano no la respalda
    assert "Aguanta" in lab.informe(bien) and "2012–2015" in lab.informe(bien)
