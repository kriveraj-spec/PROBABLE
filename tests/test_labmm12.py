from datetime import date

import numpy as np
import pandas as pd

from herramientas import labmm12 as m
from probable.adaptador_comparador import calendario_nyse

SES = [d for d in calendario_nyse(date(2012, 4, 2), date(2024, 12, 31)) if d < m.CORTE]


def precios(extra: float = 0.0) -> pd.DataFrame:
    rng = np.random.default_rng(5)
    h, i = rng.normal(0, 0.004, len(SES)), rng.normal(0, 0.004, len(SES))
    r = {m.HYG: h, m.IEF: i, m.JNK: h, m.ANGL: 0.9 * h + 0.3 * i + extra + rng.normal(0, 0.0003, len(SES))}
    r[m.FALN] = r[m.ANGL]
    p = pd.DataFrame({k: 100 * np.cumprod(1 + x) for k, x in r.items()}, index=SES)
    p.loc[: date(2016, 6, 15), m.FALN] = np.nan
    return p


def test_meses_llega_hasta_el_cierre_de_2024():
    z = m.meses(SES)
    assert z[0] == (date(2012, 4, 30), date(2012, 5, 31)) and z[-1] == (date(2024, 11, 29), date(2024, 12, 31))


def test_pesos_recupera_la_mezcla_y_no_mira_la_entrada():
    p = precios()
    d = date(2015, 6, 30)
    w = m.pesos(p, m.ANGL, [m.HYG, m.IEF], d)
    assert np.allclose(w, [0.9, 0.3], atol=0.05)
    q = p.copy()
    q.loc[d:] *= 5
    assert np.allclose(w, m.pesos(q, m.ANGL, [m.HYG, m.IEF], d))
    assert m.pesos(p, m.ANGL, [m.HYG, m.IEF], date(2012, 12, 31)) is None


def test_encuentra_una_ventaja_puesta_a_mano_y_no_la_inventa():
    con = m.serie(precios(0.0002), SES, m.ANGL, [m.HYG, m.IEF])
    sin = m.serie(precios(), SES, m.ANGL, [m.HYG, m.IEF], 0.0)
    assert 0.0025 < con.neto.mean() < 0.0048 and abs(sin.neto.mean()) < 0.001
    r = m.ataques(precios(0.0002), SES)
    assert len(r) == 5 and r[m.A1]["pasa"] and r[m.A5]["pasa"] and r[m.A2]["total"]["n"] < len(con)


def test_sin_riesgo_resta_hyg_entero():
    p = precios()
    e = m.serie(p, SES, m.ANGL, [m.HYG, m.IEF], 0.0, riesgo=False).iloc[-1]
    a, b = m.meses(SES)[-1]
    r = p.loc[b] / p.loc[a] - 1
    assert np.isclose(e.neto, r[m.ANGL] - r[m.HYG])


def test_lectura():
    si, no = {"pasa": True}, {"pasa": False}
    assert [m.lectura(False, si, {}), m.lectura(True, no, {}), m.lectura(True, si, {"a": si}), m.lectura(True, si, {"a": no})] == \
        ["faltan datos", "no", "pasa y aguanta", "pasa, pero no aguanta los ataques"]


def test_un_hueco_en_jnk_o_faln_impide_que_el_ataque_pase():
    p = precios(0.0002)
    p.loc[date(2020, 6, 30), [m.JNK, m.FALN]] = np.nan
    r = m.ataques(p, SES)
    assert r[m.A1]["pasa"] and not r[m.A3]["pasa"] and not r[m.A5]["pasa"]
