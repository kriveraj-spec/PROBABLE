from datetime import date

import pandas as pd
import pytest

from herramientas import costo_fondos as c
from probable.adaptador_comparador import calendario_nyse


def test_medio_ancho_en_pb_y_sin_cotizaciones_malas():
    q = [{"bp": 9.99, "ap": 10.01}, {"bp": 9.98, "ap": 10.02}, {"bp": 9.97, "ap": 10.03},
         {"bp": 0, "ap": 10}, {"bp": 10.1, "ap": 10.0}, {"bp": 5, "ap": 15}]
    assert c.medio_ancho(q) == pytest.approx(20)
    assert c.medio_ancho(q[3:]) is None
    assert c.medio_ancho([{"bp": 10, "ap": 10}]) == 0  # compra y venta iguales es un costo de cero, no un dato malo


def test_dias_son_cinco_por_anio_y_sin_enero():
    d = c.dias(calendario_nyse(date(2016, 1, 4), date(2024, 12, 31)))
    x = [f for f, _ in d if f.year == 2017]
    assert x == [date(2017, 2, 1), date(2017, 5, 1), date(2017, 8, 1), date(2017, 11, 1), date(2017, 12, 28)]
    fin = [f for f, t in d if t == "fin de año"]
    assert len(fin) == 9 and fin[-1] == date(2024, 12, 30)
    assert d[0][0] == date(2016, 2, 1)


def test_resumen_promedia_primero_por_fecha():
    t = pd.DataFrame({"fecha": [1, 1, 2], "pb": [10.0, 20.0, 35.0]})
    r = c.resumen(t)
    assert r["media"] == 25 and r["mediana"] == 20 and r["peor_fecha"] == 35 and r["caros_pct"] == pytest.approx(200 / 3)
