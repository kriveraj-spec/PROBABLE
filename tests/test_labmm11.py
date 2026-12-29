from datetime import date

import numpy as np
import pandas as pd

from herramientas import labmm11 as m
from probable.adaptador_comparador import calendario_nyse

SES = calendario_nyse(date(2007, 9, 10), date(2010, 12, 31))


def mundo(n: int = 40):
    """El precio vaga alrededor del valor y siempre vuelve: comprar baratos debe ganar."""
    rng = np.random.default_rng(3)
    col = [f"A{i:02}" for i in range(n)]
    v = pd.DataFrame(100 * np.exp(rng.normal(0, 0.002, (len(SES), n)).cumsum(0)), index=SES, columns=col)
    d = np.zeros((len(SES), n))
    for t in range(1, len(SES)):
        d[t] = 0.97 * d[t - 1] + rng.normal(0, 0.01, n)
    p = v * np.exp(d)
    return p, p, v


def test_candidatos_deja_fuera_municipales_etf_y_empresas():
    t = ("symbolCode|issueName|marketClassCode\nADX|Adams Diversified Equity Fund|NYSE\nNEA|Nuveen AMT-Free Quality Municipal Income Fund|NYSE\n"
         "IBM|International Business Machines|NYSE\nSPY|SPDR S&P 500 ETF Trust|ARCA\nFAX|Aberdeen Asia-Pacific Income Fund|AMEX\n"
         "CRT|Cross Timbers Royalty Trust|NYSE\nVGM|Invesco Trust Investment Grade|NYSE\nGAMP|GAB Income Preferred Fund|NYSE\n")
    assert list(m.candidatos(t)) == ["ADX", "FAX"]


def test_un_salto_saca_al_fondo_solo_despues_de_ocurrir():
    _, p, v = mundo()
    v = v.copy()
    v.loc[SES[400]:, "A00"] /= 4
    assert "A00" in m.senales(p, v, SES[399]).index
    assert "A00" not in m.senales(p, v, SES[400]).index


def test_las_senales_no_miran_el_futuro():
    _, p, v = mundo()
    antes = m.senales(p, v, SES[400])
    p2, v2 = p.copy(), v.copy()
    p2.iloc[401:] *= 3
    v2.iloc[401:] *= 7
    pd.testing.assert_series_equal(antes, m.senales(p2, v2, SES[400]))


def test_las_mitades_reparten_todos_los_fondos():
    _, p, v = mundo()
    z = set(m.senales(p, v, SES[400]).index)
    baja, alta = (set(m.mitad(x)(p, v, SES[400]).index) for x in (False, True))
    assert baja | alta == z and not baja & alta and len(baja) == len(alta)


def test_gana_cuando_el_precio_vuelve_y_los_ataques_salen_completos():
    a, p, v = mundo()
    k = m.periodos(a, p, v, SES, 1, m.senales)
    assert (k.bajos - k.media).mean() > 0
    otros = m.ataques(k, a, p, v, pd.Series(np.linspace(100, 120, len(SES)), index=SES), SES)
    assert len(otros) == 6 and len(otros[m.A6]) == len(k)
    assert np.allclose(otros[m.A1].neto, k.bajos - k.media - 2 * k.costo_bajos)


def test_lectura():
    si, no = {"pasa": True}, {"pasa": False}
    assert m.lectura(False, si, si, {}) == "faltan datos"
    assert m.lectura(True, si, si, {"x": si}) == "pasa y aguanta"
    assert m.lectura(True, si, si, {"x": si, "y": no}).startswith("pasa, pero")
    assert m.lectura(True, no, si, {}).startswith("existe")
    assert m.lectura(True, no, no, {}) == "no"
