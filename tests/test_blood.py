"""Blood (compilado, opcional) debe dar lo mismo que Python. Sin compilar, solo se prueba que el respaldo funciona."""

import numpy as np
import pytest

from probable import blood, mundos
from probable import cuentas as cu
from probable import laboratorio as lab
from probable import miles as mi
from tests.test_miles import _inventar

compilado = pytest.mark.skipif(blood.biblioteca() is None, reason="Blood no está compilado (herramientas/compilar_blood.sh)")


def _las_dos(monkeypatch, f):
    out = []
    for k in "01":
        monkeypatch.setenv("PROBABLE_BLOOD", k)
        out.append(f())
    return out


@compilado
@pytest.mark.parametrize(("n", "k", "reps", "p"), [(2, 1, 3, 0.2), (60, 5, 41, 1.0), (333, 24, 202, 0.2), (1000, 49, 100, 0.05)])
def test_el_remuestreo_es_el_mismo(monkeypatch, n, k, reps, p):
    x = np.random.default_rng(1).normal(0, 0.01, (n, k))
    a, b = _las_dos(monkeypatch, lambda: lab._remuestrear(x, np.random.default_rng(7), reps, p))
    np.testing.assert_allclose(a, b, rtol=0, atol=1e-13)


@compilado
@pytest.mark.parametrize("vivo", [False, True])
@pytest.mark.parametrize("cripto", [False, True])
def test_las_cuentas_salen_identicas(monkeypatch, cripto, vivo):
    s, v = _inventar()
    u = mi.BOLSA
    if cripto:  # mismas velas con las reglas de cripto: sin ventas en corto y pagando el primer precio que aparece
        u = mi.Mundo("prueba", mi.BOLSA.ambitos, mi.SESION, 78, 78, 2.5, mundos.CRIPTO.costo, cortos=False, huecos=True)
    m = cu.mercado(v, s)
    hasta = int(np.flatnonzero(m.dia == 14)[40]) if vivo else None
    a, b = _las_dos(monkeypatch, lambda: mi.correr(m, [11, 12, 13, 14], hasta, u))
    assert a["ops"].sum() > 0
    for c in a:
        np.testing.assert_array_equal(a[c], b[c], err_msg=c)
    filas = [np.flatnonzero(m.dia == d) for d in range(m.dia[-1] + 1)]
    sen = mi.senales(m, u)
    a, b = _las_dos(monkeypatch, lambda: mi.sesion(m, 12, filas, np.stack(list(sen.values())), mi.caminos(tuple(sen), u))["duermen"])
    assert len(a[0]) and all(np.array_equal(x, y) for x, y in zip(a, b, strict=True))


def test_sin_blood_se_usa_python(monkeypatch):
    monkeypatch.setenv("PROBABLE_BLOOD", "0")
    x = np.ones((50, 2))
    assert blood.remuestreo(x, np.random.default_rng(1), 5, 0.2) is None
    np.testing.assert_allclose(lab._remuestrear(x, np.random.default_rng(1), 5, 0.2), 50)


def test_una_biblioteca_vieja_no_se_usa():
    assert blood.huella() in blood.ruta().name
