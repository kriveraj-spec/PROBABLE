"""Controles de potencia con trayectorias sintéticas y calendario artificial."""

import numpy as np
import pytest

from herramientas import potencia_233 as p


def test_senal_persistente_y_senal_espuria_comparten_todo_el_diseno():
    espuria = p.probar(150, 0)
    real = p.probar(150, 150)
    assert espuria["diseno"] == real["diseno"]
    assert real["diseno"]["n"] == 72
    assert espuria["verificacion"]["n"] == real["verificacion"]["n"] == 36
    assert espuria["veredicto"] == "pasó el diseño, no la verificación"
    assert real["veredicto"].startswith("PASA")
    assert real["verificacion"]["media_pb"] - espuria["verificacion"]["media_pb"] == pytest.approx(
        150
    )
    assert real["verificacion"]["acierto"] > real["verificacion"]["acierto_base"]


def test_ruido_puro_y_coste_de_una_pata():
    assert p.probar(0, 0)["verificacion"] is None
    mercado = p.trayectoria(0, 0)
    netos = p.ex.ganancias(mercado, p.IDEA)
    brutos = mercado.cierres["SINT"].pct_change(fill_method=None).loc[netos.index]
    np.testing.assert_allclose((brutos - netos).to_numpy() * 1e4, p.COSTE_PB)


def test_limite_de_resolucion_del_placebo():
    r = p.fuera_de_resolucion()
    assert r["prueba"] == 42
    assert p.ex.nivel_lord(r["prueba"] - 1, []) >= r["suelo"] > r["nivel_lord"]
    # En la versión de #237 el redondeo produce un PASA espurio. Una versión
    # corregida debe comparar el p sin redondear y dejar de aprobar este caso.
    if r["p"] < r["suelo"]:
        assert r["p"] == 0 and r["veredicto"].startswith("PASA")
    else:
        assert not r["veredicto"].startswith("PASA")


def test_potencia_cuenta_tambien_descartes_de_diseno():
    assert p.potencia(0, 1)[:2] == (0, 0)
    assert p.potencia(150, 1)[:2] == (1, 1)
    assert p.wilson(0, 500)[1] == pytest.approx(0.00762, abs=0.00001)
    with pytest.raises(ValueError):
        p.potencia(0, 0)


def test_acierto_de_direccion_no_es_ganancia_tras_costes():
    direccion, neta, base = p.tasas_teoricas(0)
    assert direccion == 0.5 > neta
    assert base == pytest.approx(neta)
    direccion, neta, base = p.tasas_teoricas(75)
    assert direccion > neta > base
