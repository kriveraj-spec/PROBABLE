import pandas as pd

from herramientas import lab44, lab44b
from probable import calendario
from tests.test_lab44 import _barras


def test_el_rango_que_aprende_cubre_cerca_del_90_en_dias_fomc():
    fomc = {pd.Timestamp(d) for d in calendario.FOMC}
    t = pd.concat([lab44.ventanas(_barras(a, fomc, i, desde="2016-01-04"), fomc) for i, a in enumerate(["SPY", "QQQ"])],
                  ignore_index=True)
    d = lab44b.caminar(t)
    r = lab44b.prueba(d)
    presentes = sorted(set(t.loc[t.evento, "fecha"]))
    assert d.fecha.nunique() == len(presentes[lab44b.MIN_PREVIAS:])
    assert 0.83 <= r["cob_w"] <= 0.97 and r["cob_a"] < r["cob_w"] and r["dif_pb"] > 0
