"""LAB-MM1: ninguna señal mira adelante, costos y juicio."""

import itertools
from datetime import date, timedelta

import numpy as np
import pandas as pd
import pytest

from herramientas import labmm1 as mm


def _ses(a="2016-01-04", z="2024-12-31"):
    return [d.date() for d in pd.bdate_range(a, z)]


def _aperturas(ses, semilla=0):
    x = 100 * np.exp(np.cumsum(np.random.default_rng(semilla).normal(0, 1e-3, len(ses) * 26)))
    return pd.DataFrame(x.reshape(len(ses), 26), index=ses, columns=range(0, 390, 15))


def test_velas_separa_minutos_y_respeta_el_sello():
    t = pd.to_datetime(["2024-07-01T13:30Z", "2024-07-01T19:45Z", "2024-07-01T20:00Z", "2025-01-02T14:30Z"], utc=True)
    o, c = mm.velas(pd.DataFrame({"timestamp": t, "open": [1.0, 2, 3, 4], "close": [5.0, 6, 7, 8]}))
    assert list(o.index) == [date(2024, 7, 1)]
    assert o.loc[date(2024, 7, 1), 0] == 1 and c.loc[date(2024, 7, 1), 375] == 6


def test_m1_va_contra_spy_y_cuenta_patas_faltantes():
    ses = _ses("2022-01-03", "2022-01-05")
    base = pd.DataFrame(100.0, index=ses, columns=range(0, 390, 15))
    ab = {a: base.copy() for a in ["SPY", *mm.CIERRE_LOCAL]}
    ab["SPY"].loc[ses[0], [120, 375]] = [101.0, 101.0]  # sube 1 % antes de las 11:30: solo Asia tiene señal
    ab["SPY"].loc[ses[1], 0] = 101.0
    for a in mm.ASIA:
        ab[a].loc[ses[1], 0] = 99.0  # el fondo cae 1 % de noche: ganar contra la subida
    ab["EWJ"].loc[ses[0], 375] = np.nan
    ev = mm.m1_paises(ab)
    fila = ev.loc[ev.fecha == ses[0]].iloc[0]
    assert fila.esperados == 6 and fila.validos == 5
    assert fila.neto == pytest.approx(0.01 - fila.costo)


def test_m2_decide_con_la_sesion_anterior_y_cubre_el_indice():
    ses = _ses("2022-01-03", "2022-12-30")
    m = np.random.default_rng(1).normal(0, 0.01, len(ses))
    r = pd.DataFrame({"SPY": m, "VIXY": -4 * m - 0.002}, index=ses)
    bajo, alto = pd.Series(15.0, index=ses), pd.Series(18.0, index=ses)
    ev = mm.m2_volatilidad(r, bajo, alto)
    assert ev.neto.mean() > 0.001  # beta exacta: queda la caída fija de 20 pb al día sobre 5 unidades de capital
    assert mm.m2_volatilidad(r, alto, bajo).empty
    largo = pd.concat([pd.Series(15.0, index=_ses("2021-11-01", "2021-12-31")), bajo])  # Cboe: otra fecha de inicio
    pd.testing.assert_frame_equal(ev, mm.m2_volatilidad(r, largo, alto))
    i = ses.index(ev.fecha.iloc[10])
    r2 = r.copy()
    r2.iloc[i + 1:] = 0.05
    pd.testing.assert_series_equal(ev.neto.iloc[:11], mm.m2_volatilidad(r2, bajo, alto).neto.iloc[:11])


def test_m3_solo_paga_al_cambiar_y_resta_la_subida_media():
    dias = [date(2022, 1, 2) + timedelta(days=k) for k in range(7 * 60)]
    c = pd.DataFrame({m: 1.01 ** np.arange(len(dias)) for m in mm.MONEDAS}, index=dias)
    ev = mm.m3_cripto(c)
    assert ev.costo.iloc[0] == pytest.approx(mm.COSTO_CRIPTO) and (ev.costo.iloc[1:] == 0).all()
    assert abs(ev.x.iloc[1:]).max() < 1e-9 and (ev.neto > 0).all()
    assert ev.fecha.iloc[0] == date(2022, 1, 2) + timedelta(days=7 * (mm.SEMANAS + 1))


def test_m4_sigue_la_reaccion_y_omite_semanas_con_feriado():
    f = mm.miercoles_de_petroleo(_ses("2023-01-02", "2023-02-28"))
    assert date(2023, 1, 18) not in f and date(2023, 1, 11) in f and date(2023, 2, 22) not in f
    o = _aperturas([date(2023, 1, 11)])
    c = o.copy()
    o[60], o[90], c[375] = 100.0, 99.0, 98.0
    x = mm.m4_inventario(o, c, f, "USO").iloc[0]
    assert x.s == -1 and x.bruto == pytest.approx(98 / 99 - 1)


def test_m5_entra_despues_de_la_senal_y_no_se_encima():
    ses = _ses("2022-01-03", "2022-12-30")
    n = sorted({a for p in mm.PAREJAS for a in p})
    rng = np.random.default_rng(3)
    c = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.01, (len(ses), len(n))), axis=0)), index=ses, columns=n)
    ev = mm.m5_parejas(c, c)
    for _, g in ev.groupby("pareja"):
        pos = [ses.index(d) for d in g.fecha]
        assert all(b - a >= mm.DURACION for a, b in itertools.pairwise(pos))
    corte = ses[150]
    c2 = c.copy()
    c2.loc[c2.index > corte] *= rng.uniform(0.5, 2, (sum(d > corte for d in ses), len(n)))
    a, b = (e.loc[e.fecha <= corte].reset_index(drop=True) for e in (ev, mm.m5_parejas(c2, c2)))
    pd.testing.assert_frame_equal(a, b)


def test_juicio_detecta_lo_grande_y_exige_datos_y_diseno():
    ses = _ses()
    rng = np.random.default_rng(5)
    bueno = pd.DataFrame({"fecha": ses, "neto": rng.normal(0.002, 0.01, len(ses)), "costo": 0.0})
    nada = bueno.assign(neto=rng.normal(-0.0005, 0.01, len(ses)))
    hueco = bueno.assign(neto=bueno.neto.where(rng.random(len(ses)) > 0.3))
    al_reves = bueno.assign(neto=np.where(bueno.fecha < date(2022, 1, 1), -0.001, bueno.neto))
    res, pasa = mm.juzgar({"bueno": bueno, "nada": nada, "hueco": hueco, "al_reves": al_reves})
    assert pasa == {"bueno": True, "nada": False, "hueco": False, "al_reves": False}
    assert not res["hueco"]["datos"]
    assert "**faltan datos**" in mm.informe(res, pasa, ["nota"])
