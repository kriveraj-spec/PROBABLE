from datetime import date
from decimal import Decimal as D

import pytest

from probable.comparador import Jornada, comparar

DIAS = [date(2026, 12, i) for i in (1, 2, 3)]
CERO = [Jornada(d, D(0), D(0)) for d in DIAS]


def test_costos_y_concentracion():
    a = [Jornada(d, D(x), D("0.50")) for d, x in zip(DIAS, ["10", "-2", "-1"], strict=True)]
    r = comparar(DIAS, reversed(a), CERO)
    assert r.sesiones == 3
    assert r.neto_a == r.diferencia == D("5.50")
    assert r.neto_b == r.caida_maxima_b == 0
    assert r.caida_maxima_a == 4
    assert r.mejor_fecha_relativa_a == DIAS[0]
    assert r.diferencia_sin_mejor_fecha == -4


def test_mejor_relativo_no_coincide_con_mayor_ganancia():
    a = [Jornada(d, D(x), D(0)) for d, x in zip(DIAS, [-3, 10, 4], strict=True)]
    b = [Jornada(d, D(x), D(0)) for d, x in zip(DIAS, [-8, 9, 0], strict=True)]
    r = comparar(DIAS, a, reversed(b))
    assert r.mejor_fecha_relativa_a == DIAS[0]
    assert r.diferencia_sin_mejor_fecha == 5
    assert (r.caida_maxima_a, r.caida_maxima_b) == (3, 8)
    assert comparar(DIAS, b, a).diferencia == -r.diferencia


def test_sin_actividad_y_empate():
    r = comparar(DIAS, CERO, CERO)
    assert r.mejor_fecha_relativa_a == DIAS[0]
    assert r.diferencia == r.diferencia_sin_mejor_fecha == 0


@pytest.mark.parametrize("dias", [[], DIAS[:1], DIAS[::-1], DIAS + DIAS])
def test_calendario_invalido(dias):
    with pytest.raises(ValueError):
        comparar(dias, CERO, CERO)


@pytest.mark.parametrize(
    "a,b",
    [
        (CERO[:2], CERO[:2]),
        (CERO, CERO[1:]),
        (CERO + CERO, CERO),
        (CERO, CERO + [Jornada(date(2026, 12, 4), D(0), D(0))]),
    ],
)
def test_cobertura_invalida(a, b):
    with pytest.raises(ValueError):
        comparar(DIAS, a, b)


@pytest.mark.parametrize(
    "bruto,costos", [(D("NaN"), D(0)), (D(1), D("Infinity")), (D(0), D(-1)), (0.1, D(0))]
)
def test_importes_invalidos(bruto, costos):
    with pytest.raises(ValueError):
        comparar(DIAS, CERO, [Jornada(DIAS[0], bruto, costos), *CERO[1:]])
