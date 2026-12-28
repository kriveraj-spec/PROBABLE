"""LAB-MM10: fechas, distancia al valor, carteras y veredicto, con fondos inventados."""

import itertools
from datetime import date

import numpy as np
import pandas as pd

from herramientas import labmm10 as mm
from herramientas import labmm10b as mb
from probable.adaptador_comparador import calendario_nyse

SES = calendario_nyse(date(2007, 9, 10), date(2024, 12, 31))


def mercado(vuelta: float, semilla: int = 1) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """40 fondos cuya distancia al valor vuelve a lo normal a esa velocidad diaria (0: nunca vuelve)."""
    azar = np.random.default_rng(semilla)
    v = 100 * np.exp(np.cumsum(azar.normal(0, 0.002, (len(SES), 40)), axis=0))
    d, x = np.zeros((len(SES), 40)), np.zeros(40)
    for i in range(len(SES)):
        x = x * (1 - vuelta) + azar.normal(0, 0.004, 40)
        d[i] = x
    col = [f"F{i}" for i in range(40)]
    valor = pd.DataFrame(v, index=SES, columns=col)
    precio = valor * np.exp(d)
    return precio, precio, valor


def test_entra_despues_de_la_senal_y_no_toca_2025():
    f = mm.fechas(SES)
    assert f[0] == (date(2009, 1, 30), date(2009, 2, 2), date(2009, 3, 2))
    assert all(s < e < z < mm.CORTE for s, e, z in f)
    assert all(a[2] == b[1] for a, b in itertools.pairwise(f))


def test_la_senal_no_mira_el_futuro_y_pide_historia():
    _, p, v = mercado(0.02)
    dia = date(2015, 6, 30)
    antes = mm.baratos(p, v, dia)
    p2 = p.copy()
    p2.loc[[d for d in SES if d > dia]] *= 3
    pd.testing.assert_series_equal(antes, mm.baratos(p2, v, dia))
    v2 = v.copy()
    v2.loc[[d for d in SES if d < date(2015, 3, 1)], "F0"] = np.nan
    assert "F0" not in mm.baratos(p, v2, dia)


def test_veredicto():
    def corre(vuelta):
        k = mm.periodos(*mercado(vuelta), SES)
        return mm.juzgar(mm.pruebas(k), True)[1], k
    pasa, k = corre(0.03)
    assert all(pasa.values()) and len(k) == len(mm.fechas(SES)) and k.n.min() == 40
    assert not any(corre(0.0)[0].values())
    assert not any(mm.juzgar(mm.pruebas(k), False)[1].values())  # sin datos completos no pasa nada


def test_ataques():
    azar = np.random.default_rng(9)
    mub = pd.Series(100 * np.exp(np.cumsum(azar.normal(0, 0.002, len(SES)))), index=SES)
    a, p, v = mercado(0.03)
    ev = mb.ataques(a, p, v, mub, SES)
    assert all(mb.juzgar({h: e for h, e in ev.items() if h != mb.A5})[1].values())  # aquí MUB no tiene relación con el grupo
    assert not any(d.month == 1 or d.year == 2009 for d in ev[mb.A2].fecha)
    assert not any(mb.juzgar(mb.ataques(*mercado(0.0), mub, SES))[1].values())


def test_contra_mub_quita_el_riesgo_y_limpiar_quita_el_salto():
    mub = pd.Series(np.exp(np.cumsum(np.random.default_rng(2).normal(0, 0.003, len(SES)))), index=SES)
    f = mm.fechas(SES)
    m = pd.Series([mub[z] / mub[e] - 1 for _, e, z in f])
    k = pd.DataFrame({"fecha": [e for _, e, _ in f], "salida": [z for *_, z in f], "bajos": 2 * m, "media": 2 * m})
    assert mb.contra_mub(k, mub).iloc[12:].abs().max() < 1e-9
    v = pd.DataFrame({"A": [10, 10, 10, 13, 10, 10.0]})
    assert list(mb.limpiar(v).A.isna()) == [False, False, False, True, False, False]
