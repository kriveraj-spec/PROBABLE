from datetime import date

import numpy as np
import pandas as pd
import pytest

from herramientas import labmm4 as mm


def datos(extra=0.0, mes=1, semilla=4):
    ses = [t.date() for t in pd.bdate_range("1990-11-01", "2024-12-31")]
    rng = np.random.default_rng(semilla)
    m = pd.Series(rng.normal(3e-4, 0.01, len(ses)), ses)
    c = 1.3 * m + rng.normal(0, 0.004, len(ses))
    for i in range(1, len(ses)):
        if ses[i].month == mes and ses[i - 1].month != mes:
            c.iloc[i - 1:i + 6] += extra
    return c, m


def test_dias_sin_bolsa():
    assert mm.cerrado(date(2020, 1, 1), "Europe") and not mm.cerrado(date(2020, 1, 2), "Europe")
    assert mm.cerrado(date(2020, 1, 3), "Japan") and mm.cerrado(date(2019, 12, 31), "Japan")
    assert not mm.cerrado(date(2019, 12, 30), "Japan") and not mm.cerrado(date(2020, 7, 1), "Japan")


def test_julio_y_enero_usan_su_fecha():
    c, m = datos()
    e = mm.eventos(c, m, "Asia_Pacific_ex_Japan", 7)
    assert len(e) == 33 and {f.month for f in e.fecha} == {7}
    j = mm.eventos(c, m, "Japan", 1)
    assert len(j) == 33 and j.fecha.iloc[-1] == date(2024, 1, 9)  # 4, 5, 8 y 9 de enero


def test_juicio():
    si = {h: mm.eventos(*datos(0.01, mes, i), r, mes) for i, (h, (r, mes)) in enumerate(mm.PRUEBAS.items())}
    res, pasa = mm.juzgar(si)
    assert all(pasa.values()) and mm.lectura(res, pasa) == "se repite fuera de Estados Unidos"
    assert res["P1 Europa, enero"]["total"]["neto"] == pytest.approx(500 - 40, abs=80)
    no = {h: mm.eventos(*datos(-0.002, mes, i), r, mes) for i, (h, (r, mes)) in enumerate(mm.PRUEBAS.items())}
    res, pasa = mm.juzgar(no)
    assert not any(pasa.values()) and mm.lectura(res, pasa) == "no se repite"


def test_dato_faltante_no_pasa():
    c, m = datos(0.01)
    m[m.index[-300]] = np.nan
    e = mm.eventos(c, m, "Europe", 1)
    assert not mm.juzgar({"x": e})[1]["x"]


def test_rendimiento_faltante_no_corre_la_ventana():
    c, m = datos(0.01)
    d = date(2010, 1, 5)
    assert mm.huecos(c, m, "Europe") == 0
    c[d] = np.nan
    e = mm.eventos(c, m, "Europe", 1).set_index("fecha").neto
    assert date(2010, 1, 7) in e.index and np.isnan(e[date(2010, 1, 7)])
    assert mm.huecos(c, m, "Europe") == 1
    assert not mm.juzgar({"x": mm.eventos(c, m, "Europe", 1)})[1]["x"]


def test_nada_desde_2025():
    assert mm.JUICIO[1] == mm.MITADES[1][1] == date(2025, 1, 1)
