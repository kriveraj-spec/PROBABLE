from dataclasses import replace

import pytest

from probable.cerebro import Registro
from probable.propuestas import Propuesta, efecto_minimo, revisar

BASE = Propuesta("LAB-X", "Flujos de fondos de pensiones al cambio de mes compran acciones",
                 "Lakonishok y Smidt 1988", "calendario largo", "mensual", 2,
                 n_esperado=380, sigma=0.03, efecto_esperado=0.006)


def test_efecto_minimo_baja_con_mas_datos_y_sube_con_variantes():
    assert efecto_minimo(0.03, 400) < efecto_minimo(0.03, 100)
    assert efecto_minimo(0.03, 100, variantes=12) > efecto_minimo(0.03, 100)
    with pytest.raises(ValueError):
        efecto_minimo(0.03, 1)


def test_propuesta_bien_fundada_pasa():
    assert revisar(BASE, Registro.cargar()) == []


def test_rechazos():
    r = Registro.cargar()
    assert any("mecanismo" in m for m in revisar(replace(BASE, mecanismo="sí"), r))
    assert any("referencia" in m for m in revisar(replace(BASE, referencia=""), r))
    assert any("ya existe" in m for m in revisar(replace(BASE, id="LAB-4"), r))
    assert any("ya se probó" in m for m in revisar(replace(BASE, informacion="precio propio"), r))
    assert any("12 variantes" in m for m in revisar(replace(BASE, variantes=36), r))
    assert any("potencia" in m for m in revisar(replace(BASE, n_esperado=60), r))
