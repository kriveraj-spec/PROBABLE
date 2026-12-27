"""LAB-TR1 con precios inventados: el azar no pasa, una ventaja plantada sí, y el futuro no se cuela."""

from datetime import date

import numpy as np
import pandas as pd

from herramientas import labtr1 as tr


def _precios(fuerza: float, semilla: int, anios: int = 14) -> pd.DataFrame:
    rng = np.random.default_rng(semilla)
    ses = pd.bdate_range("2003-01-01", periods=252 * anios)
    r = rng.normal(0, 0.01, (len(ses), 25)) + rng.normal(0, 0.008, (len(ses), 1))
    if fuerza:  # cada activo tiene una racha propia que dura meses
        racha = pd.DataFrame(rng.normal(0, 1, r.shape)).ewm(span=120).mean().to_numpy()
        r += fuerza * racha / racha.std()
    return pd.DataFrame((1 + r).cumprod(axis=0), index=ses)


def test_azar_pierde_su_costo_y_lo_plantado_se_ve():
    azar = tr.estudio(_precios(0, 1), date(2010, 1, 1))["todo_junto"]
    x = azar["bruto"]["1975–2024"]
    assert abs(x["pb"]) < 3 * x["error_pb"] and azar["neto"]["1975–2024"]["pb"] < x["pb"]
    assert tr.estudio(_precios(0.0015, 2), date(2010, 1, 1))["todo_junto"]["neto"]["1975–2024"]["p"] < 0.01


def test_no_mira_adelante():
    c = _precios(0.001, 3, 6)
    otro = c.copy()
    otro.iloc[1000:] *= np.random.default_rng(9).uniform(0.5, 1.5, otro.iloc[1000:].shape)
    a, b = tr.preparar(c), tr.preparar(otro)
    antes = np.asarray(a[4] <= c.index[999])
    assert antes.sum() > 100
    np.testing.assert_allclose(a[0][antes], b[0][antes])
    cierra = np.asarray(a[5] <= c.index[999])
    np.testing.assert_allclose(a[1][cierra], b[1][cierra])


def test_decide_antes_de_entrar_y_sin_dato_no_se_elige():
    c = _precios(0, 4, 3)
    k = tr.semanas(c.index)
    assert (c.index[k].weekday == 4).all()
    c.iloc[:, 0] = np.nan
    _, _, vale, *_ = tr.preparar(c)
    w = tr.elegir(np.random.default_rng(0).normal(size=vale.shape), vale)
    assert not w[:, 0].any() and set(np.round(w.sum(axis=1), 9)) <= {0.0, 1.0}


def test_el_ataque_mide_lo_mismo_que_la_regla():
    from herramientas import labtr1b as tb
    c = _precios(0.0015, 5)
    r = tb.ataques(c, c.mean(axis=1), date(2010, 1, 1))
    x = tr.estudio(c, date(2010, 1, 1))["solo_12_meses"]["neto"]["1975–2024"]
    assert round(r["la regla"]["1975–2024"][0], 2) == x["pb"]
    assert r["costo doble"]["1975–2024"][0] < r["la regla"]["1975–2024"][0]
