from datetime import date

import numpy as np
import pandas as pd

from herramientas import labr3 as r3
from herramientas.labfd1 import juzgar
from probable import minutos as mn


def _paseo(semilla: int, n: int = 900, iman: float = 0.0) -> mn.Panel:
    """Precio al azar con volumen al azar. Con `iman`, esa fracción de los POC intactos se toca al día siguiente."""
    g = np.random.default_rng(semilla)
    fechas = np.array([d.date() for d in pd.bdate_range(date(2020, 6, 1), periods=n)])
    c = 100 * np.exp(np.cumsum(g.normal(0, 5e-4, n * 390)).reshape(n, 390))
    o = np.concatenate([[100.0], c.ravel()[:-1]]).reshape(n, 390)
    h, lo = np.maximum(o, c) * 1.0001, np.minimum(o, c) * 0.9999
    v = g.exponential(1000, (n, 390))
    if iman:
        for d in range(1, n - 1):
            x = r3.poc(h[d - 1], lo[d - 1], v[d - 1])
            if not lo[d].min() <= x <= h[d].max() and g.random() < iman:
                h[d + 1, 200], lo[d + 1, 200] = max(h[d + 1, 200], x), min(lo[d + 1, 200], x)
    return mn.Panel("QQQ", fechas, o, h, lo, c, v)


def test_poc_es_el_precio_con_mas_volumen():
    h, lo, v = np.array([100.5, 101.5, 102.5]), np.array([100.0, 101.0, 102.0]), np.array([10.0, 50.0, 20.0])
    assert 101 <= r3.poc(h, lo, v) <= 101.5
    # un minuto ancho reparte su volumen: gana el estrecho aunque tenga menos
    assert 100 <= r3.poc(np.array([100.05, 110.0]), np.array([100.0, 101.0]), np.array([10.0, 50.0])) <= 100.1


def test_vuelta_a_mano():
    o, h = np.full(8, 100.0), np.full(8, 101.0)
    lo, c = np.full(8, 99.0), np.full(8, 100.0)
    assert not r3.vuelta(o, h, lo, c, 0, 103)[0]
    h[4] = 103.5
    toca, g = r3.vuelta(o, h, lo, c, 0, 103)
    assert toca and np.isclose(g, 0.03)
    h[4], h[6] = 101, 104  # sexta sesión: ya no cuenta
    assert not r3.vuelta(o, h, lo, c, 0, 103)[0]
    lo[2] = 96
    assert np.isclose(r3.vuelta(o, h, lo, c, 0, 97)[1], 0.03)  # hacia abajo se gana vendiendo
    o[1] = 104
    toca, g = r3.vuelta(o, h, lo, c, 0, 103)
    assert toca and np.isnan(g)  # abre ya pasado el nivel: sin operación


def test_solo_cuenta_los_intactos_y_no_mira_despues_del_periodo():
    p = _paseo(1, 700)
    ev = r3.eventos(p, np.random.default_rng(0))
    i = {f: k for k, f in enumerate(p.fechas)}
    for f in ev.fecha:
        x = r3.poc(p.h[i[f] - 1], p.lo[i[f] - 1], p.v[i[f] - 1])
        assert x < p.lo[i[f]].min() or x > p.h[i[f]].max()
    assert not any(f < date(2022, 1, 1) <= p.fechas[i[f] + r3.ESPERA] for f in ev.fecha)


def test_al_azar_no_hay_iman_y_uno_plantado_se_ve():
    nada = pd.concat([r3.eventos(_paseo(s), np.random.default_rng(s)) for s in range(4)])
    dif = nada.toca - nada.esperado
    assert abs(dif.mean()) < 3.5 * dif.std() / np.sqrt(len(dif))
    si = r3.eventos(_paseo(9, iman=0.6), np.random.default_rng(9))
    res, _ = juzgar({k: (x, True) for k, x in r3.pruebas(si).items()})
    assert res[r3.M1]["juicio"]["x"] > 10 and res[r3.M1]["juicio"]["p"] < 0.05
    txt = r3.informe(res, {r3.M1: True, r3.M2: False}, si, res)
    assert "puntos" in txt and "| nan" not in txt.lower()
