from datetime import date

import numpy as np
import pandas as pd
import pytest

from herramientas import labmm7 as mm

SES = mm.calendario_nyse(date(2016, 1, 1), date(2024, 12, 31))


def precios(extra=0.0, n=120, semilla=7):
    """`extra` por noche para las primeras 20 acciones y en contra para las últimas 20; de día, al revés."""
    rng = np.random.default_rng(semilla)
    signo = np.r_[np.ones(20), np.zeros(n - 40), -np.ones(20)] * extra
    noche = rng.normal(0, 0.003, (len(SES), n)) + signo
    dia = rng.normal(0, 0.003, (len(SES), n)) - signo
    c = 100 * np.cumprod((1 + noche) * (1 + dia), axis=0)
    a = c / (1 + dia)
    col = [f"A{i:03d}" for i in range(n)]
    return pd.DataFrame(a, SES, col), pd.DataFrame(c, SES, col)


def barras(a, c):
    x = pd.concat([a.stack().rename("open"), c.stack().rename("close")], axis=1).reset_index()
    x.columns = ["fecha", "symbol", "open", "close"]
    return x.assign(timestamp=[pd.Timestamp(d, tz="America/New_York").tz_convert("UTC") for d in x.fecha])


def test_encuentra_la_persistencia():
    k, cuenta = mm.carteras(*precios(0.002))
    assert k.index[0] == date(2016, 2, 1) and len(k) == len([d for d in SES if d >= date(2016, 2, 1)])
    assert cuenta["min_acciones"] == 120 and cuenta["sin_precio"] == 0
    res, pasa = mm.juzgar(mm.pruebas(k, mm.COSTO), True)
    bruto, _ = mm.juzgar(mm.pruebas(k, 0.0), True)
    assert res[mm.P1]["total"]["neto"] == pytest.approx(40 - 8, abs=8) and all(pasa.values())
    assert mm.lectura(res, pasa, bruto).startswith("sirve")
    assert mm.lectura(*mm.juzgar(mm.pruebas(k, mm.COSTO), False), bruto) == "faltan datos"


def test_nada_y_solo_antes_de_costos():
    k, _ = mm.carteras(*precios())
    res, pasa = mm.juzgar(mm.pruebas(k, mm.COSTO), True)
    assert not any(pasa.values()) and mm.lectura(res, pasa, mm.juzgar(mm.pruebas(k, 0.0), True)[0]) == "no"
    k, _ = mm.carteras(*precios(0.0003))
    res, pasa = mm.juzgar(mm.pruebas(k, mm.COSTO), True)
    assert mm.lectura(res, pasa, mm.juzgar(mm.pruebas(k, 0.0), True)[0]) == "existe, pero no paga el costo"


def test_no_mira_el_mes_que_opera():
    a, c = precios(0.001)
    k, _ = mm.carteras(a, c)
    a2 = a.copy()
    mayo = [d for d in SES if (d.year, d.month) == (2018, 5)]
    a2.loc[mayo, "A050"] *= 1.05  # sube mucho de noche en mayo: puede entrar en junio, nunca en mayo
    k2, _ = mm.carteras(a2, c)
    assert k.loc[mayo].equals(k2.loc[mayo])
    junio = [d for d in SES if (d.year, d.month) == (2018, 6)]
    assert not k.loc[junio].equals(k2.loc[junio])


def test_hueco_largo_saca_y_corto_no():
    a, c = precios(n=45)
    b = barras(a, c)
    b = b[~((b.symbol == "A001") & (b.fecha >= SES[100]) & (b.fecha <= SES[112]))]
    b = b[~((b.symbol == "A002") & (b.fecha == SES[100]))]
    a2, c2 = mm.tablas(b)
    assert c2.A001.iloc[:100].notna().all() and c2.A001.iloc[100:].isna().all() and a2.A001.iloc[100:].isna().all()
    assert c2.A002.isna().sum() == 1 and list(c2.index) == SES


def test_lista_fija_y_sello():
    assert len(mm.ACCIONES) == 134 and "SPY" not in mm.ACCIONES
    assert mm.JUICIO[1] == mm.MITADES[1][1] == mm.RECIENTE[1] == date(2025, 1, 1)
