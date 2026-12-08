from datetime import date
from decimal import Decimal

import pandas as pd
import pytest

from probable.adaptador_comparador import calendario_nyse, neto_por_operaciones
from probable.control_horario import ControlHorario, separar
from probable.laboratorio import costo_lado

DIAS = calendario_nyse(date(2021, 11, 22), date(2021, 12, 1))
CAP = Decimal(1000)


def barras():
    return pd.DataFrame(
        [
            (d, h, p, p)
            for i, d in enumerate(DIAS)
            for h, p in [("09:30", 100 + i), ("11:00", 100), ("12:45", 300), ("15:45", 101 + i)]
            if not (d == date(2021, 11, 26) and h == "15:45")
        ],
        columns=["sesion", "franja", "open", "close"],
    )


def op(i=0, salto=0):
    def hora(d, h):
        return pd.Timestamp(f"{d} {h}", tz="America/New_York")

    return pd.DataFrame(
        [
            {
                "activo": "SPY",
                "sesion": DIAS[i],
                "d0": DIAS[i + int(salto > 0)],
                "d1": DIAS[i + int(salto > 0) + salto],
                "entrada": 100,
                "salida": 101,
                "entrada_t": hora(DIAS[i + int(salto > 0)], "09:30" if salto else "11:00"),
                "salida_t": hora(DIAS[i + int(salto > 0) + salto], "09:30" if salto else "16:00"),
            }
        ]
    )


def test_control_horario_excluye_cierres_tempranos():
    c = ControlHorario(DIAS, {"SPY": barras()}, CAP)
    costo = costo_lado("SPY")
    medias = [
        (101 + i) / 100 * (1 - costo) - (1 + costo) for i, d in enumerate(DIAS) if d.day != 26
    ]
    assert float(c.neto(pd.concat([op(), op(1)]))) == pytest.approx(
        2000 * sum(medias) / len(medias)
    )


@pytest.mark.parametrize("salto", [1, 3])
def test_apertura_a_apertura(salto):
    c = ControlHorario(DIAS, {"SPY": barras()}, CAP)
    costo = costo_lado("SPY")
    valores = [
        (100 + i + salto) / (100 + i) * (1 - costo) - (1 + costo)
        for i in range(1, len(DIAS) - salto)
    ]
    assert float(c.neto(op(0, salto))) == pytest.approx(1000 * sum(valores) / len(valores))


def test_sin_ventaja_si_todas_las_fechas_son_iguales():
    b = barras()
    b.loc[b.franja == "15:45", "close"] = 101
    c = ControlHorario(DIAS, {"SPY": b}, CAP)
    assert abs(c.neto(op()) - neto_por_operaciones(op(), CAP)) < Decimal("1e-8")


def test_no_ignorar_huecos():
    b = barras()
    c = ControlHorario(DIAS, {"SPY": b[~((b.sesion == DIAS[-1]) & (b.franja == "11:00"))]}, CAP)
    with pytest.raises(ValueError, match="cobertura"):
        c.neto(op())


def test_cortes_incluyen_senal_y_ambos_bordes():
    ops = pd.concat([op(0, 1), op(1), op(2, 1), op(5)])
    dentro, n = separar(ops, DIAS[1], DIAS[3])
    assert n == 2 and dentro.sesion.tolist() == [DIAS[1]]


def test_identidad_costos():
    c = costo_lado("SPY")
    r = 101 * (1 - c) / (100 * (1 + c)) - 1
    assert float(neto_por_operaciones(op(), CAP)) == pytest.approx(1000 * r * (1 + c))
