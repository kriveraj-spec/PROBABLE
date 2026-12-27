from datetime import date

import numpy as np
import pandas as pd
import pytest

from herramientas import labmm6 as mm


def meses(extra=0.0, semilla=6):
    """17 sectores; cada mes del año, dos sectores fijos ganan `extra` y otros dos lo pierden."""
    idx = pd.period_range("1927-01", "2024-12", freq="M")
    rng = np.random.default_rng(semilla)
    x = rng.normal(0.008, 0.03, (len(idx), 17))
    for i, t in enumerate(idx):
        x[i, [t.month, t.month + 1]] += extra
        x[i, [t.month - 1, (t.month + 7) % 17]] -= extra
    return pd.DataFrame(x, idx, [f"S{i}" for i in range(17)])


def test_encuentra_el_mes_que_se_repite():
    res, pasa = mm.juzgar({mm.P1: mm.eventos(meses(0.03), 0.0), mm.P2: mm.eventos(meses(0.03), mm.COSTO)}, [])
    assert res[mm.P1]["total"]["n"] == 348 and res[mm.P2]["total"]["n"] == 156
    assert res[mm.P1]["total"]["neto"] == pytest.approx(600, abs=60)
    assert all(pasa.values()) and mm.lectura(res, pasa).startswith("sirve")
    res, pasa = mm.juzgar({mm.P1: mm.eventos(meses(), 0.0), mm.P2: mm.eventos(meses(), mm.COSTO)}, [])
    assert not any(pasa.values()) and mm.lectura(res, pasa) == "no"


def test_solo_mira_el_pasado():
    m = meses()
    antes = mm.eventos(m, 0.0).set_index("fecha").neto
    m2 = m.copy()
    m2.loc["2015-03":] = -m2.loc["2015-03":]
    despues = mm.eventos(m2, 0.0).set_index("fecha").neto
    assert antes[antes.index < date(2015, 3, 1)].equals(despues[despues.index < date(2015, 3, 1)])
    assert despues[date(2015, 3, 31)] == pytest.approx(-antes[date(2015, 3, 31)])  # mismo orden, signo cambiado


def test_primer_evento_y_saltar_un_anio():
    m = meses()
    assert mm.eventos(m, 0.0).fecha.iloc[0] == date(1947, 1, 31)
    m2 = m.copy()
    m2.loc["2014-03", "S9"] = 50.0  # solo pesa en el orden de marzo de 2015 si se cuenta el año anterior
    f = date(2015, 3, 31)
    con = [mm.eventos(x, 0.0).set_index("fecha").neto[f] for x in (m, m2)]
    sin = [mm.eventos(x, 0.0, saltar=1).set_index("fecha").neto[f] for x in (m, m2)]
    assert con[0] != con[1] and sin[0] == sin[1]


def test_mes_compuesto_y_dato_faltante():
    dias = [date(2020, 1, 2), date(2020, 1, 3), date(2020, 2, 3)]
    m = mm.mensual(pd.DataFrame({"a": [0.1, 0.1, np.nan], "b": [0.0, 0.1, 0.2]}, dias))
    assert m.loc["2020-01", "a"] == pytest.approx(0.21) and np.isnan(m.loc["2020-02", "a"])
    assert m.loc["2020-02", "b"] == pytest.approx(0.2)
    x = meses(0.03)
    x.loc["2016-05", "S3"] = np.nan
    res, pasa = mm.juzgar({mm.P1: mm.eventos(x, 0.0), mm.P2: mm.eventos(x, mm.COSTO)}, [])
    assert not any(pasa.values()) and mm.lectura(res, pasa) == "faltan datos"


def test_sesion_ausente_invalida():
    ses = mm.calendario_nyse(mm.INICIO, date(2024, 12, 31))
    d = pd.DataFrame({"a": 0.0}, ses)
    assert mm.ausentes(d) == [] and mm.ausentes(d.drop(date(1950, 6, 1))) == [date(1950, 6, 1)]
    res, pasa = mm.juzgar({mm.P1: mm.eventos(meses(0.03), 0.0), mm.P2: mm.eventos(meses(0.03), mm.COSTO)}, [date(1950, 6, 1)])
    assert mm.lectura(res, pasa) == "faltan datos"


def test_mes_entero_ausente_dice_faltan_datos():
    ses = mm.calendario_nyse(mm.INICIO, date(2024, 12, 31))
    rng = np.random.default_rng(1)
    d = pd.DataFrame(rng.normal(0, 0.01, (len(ses), 17)), ses)
    d = d[[not (x.year == 2016 and x.month == 5) for x in ses]]
    m = mm.mensual(d)
    assert m.loc["2016-05"].isna().all()
    res, pasa = mm.juzgar({mm.P1: mm.eventos(m, 0.0), mm.P2: mm.eventos(m, mm.COSTO)}, mm.ausentes(d))
    assert not any(pasa.values()) and mm.lectura(res, pasa) == "faltan datos"
