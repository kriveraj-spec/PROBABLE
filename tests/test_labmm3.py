from datetime import date

import numpy as np
import pandas as pd
import pytest

from herramientas import labmm3 as mm


def sesiones(a: str, b: str) -> list[date]:
    return [t.date() for t in pd.bdate_range(a, b)]


def bonos(extra: float, a="1990-01-02", b="2015-12-31", ruido=1e-3) -> pd.Series:
    ses = sesiones(a, b)
    r = pd.Series(np.random.default_rng(3).normal(1e-4, ruido, len(ses)), ses)
    return r + extra * mm.marca_fin_mes(ses)


def test_d1_descuenta_costo_y_lo_que_rinde_un_dia_normal():
    ses = sesiones("2001-03-01", "2001-03-30")
    r = pd.Series(1e-4, ses)
    r.iloc[-3:] = 10e-4
    e = mm.d1_bonos(r).iloc[0]
    assert e.fecha == date(2001, 3, 30)
    assert e.neto == pytest.approx(30e-4 - mm.COSTO_D1)
    assert e.x == pytest.approx(27e-4 - mm.COSTO_D1)


def test_d1_dia_faltante_no_cuenta_como_cero_y_mes_a_medias_se_omite():
    r = pd.Series(1e-4, sesiones("2001-03-01", "2001-04-06"))
    r[date(2001, 3, 29)] = np.nan
    e = mm.d1_bonos(r)
    assert len(e) == 1 and np.isnan(e.x[0])


def test_d2_usa_ultima_de_diciembre_y_cuatro_de_enero():
    ses = sesiones("2000-11-01", "2001-01-31")
    p = pd.Series(0.0, ses)
    dentro = [date(2000, 12, 29), date(2001, 1, 1), date(2001, 1, 2), date(2001, 1, 3), date(2001, 1, 4)]
    p[dentro] = 0.01
    p[[date(2000, 12, 28), date(2001, 1, 5)]] = 0.5
    e = mm.d2_enero(p, pd.Series(0.002, ses))
    assert len(e) == 1 and e.fecha[0] == dentro[-1]
    assert e.neto[0] == pytest.approx(5 * 0.008 - mm.COSTO_D2)


def test_juicio_pasa_con_efecto_y_no_pasa_sin_el():
    rng = np.random.default_rng(1)
    ene = pd.DataFrame({"fecha": [date(a, 1, 6) for a in range(1994, 2025)], "costo": 0.0})
    ene["neto"] = ene["x"] = rng.normal(0, 0.03, len(ene)) - 0.01
    res, pasa = mm.juzgar({mm.D1: mm.d1_bonos(bonos(8e-4)), mm.D2: ene})
    assert pasa == {mm.D1: True, mm.D2: False}
    assert res[mm.D1]["total"]["n"] == 312 and res[mm.D1]["datos"] and res[mm.D2]["datos"]
    _, pasa = mm.juzgar({mm.D1: mm.d1_bonos(bonos(0.0)), mm.D2: ene})
    assert not pasa[mm.D1]


def test_una_mitad_en_contra_no_pasa():
    b = bonos(20e-4)
    fin = mm.marca_fin_mes(list(b.index)).to_numpy()
    tarde = np.array([d >= date(2003, 1, 1) for d in b.index])
    b[fin & tarde] -= 25e-4
    assert not mm.juzgar({mm.D1: mm.d1_bonos(b)})[1][mm.D1]


def test_faltan_datos_no_pasa():
    b = bonos(20e-4, a="1995-01-02")
    res, pasa = mm.juzgar({mm.D1: mm.d1_bonos(b)})
    assert not res[mm.D1]["datos"] and not pasa[mm.D1]


def test_nada_desde_2025():
    assert max(t[1] for v in mm.TRAMOS.values() for t in v) == date(2025, 1, 1) == mm.VISTO[1]
    assert mm.french.CORTE < pd.Timestamp("2025-01-01")


def test_informe_y_notas():
    b = bonos(8e-4)
    ev = mm.d1_bonos(b)
    res, pasa = mm.juzgar({mm.D1: ev})
    txt = mm.informe(res, pasa, res[mm.D1]["total"], mm.notas_d1(ev, b * 0, b))
    assert "D1 bonos a fin de mes: **PASA**" in txt and "nan" not in txt.split("## Detalle")[0]
