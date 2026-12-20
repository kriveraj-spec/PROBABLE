from datetime import date

import numpy as np
import pandas as pd

from herramientas import lab77


def _ops():
    filas = []
    for i in range(12):
        filas.append({"activo": "AAA", "figura": "canal", "neto": 0.01 + 0.001 * i, "placebo": 0.0, "fecha": date(2017, 1 + i % 12, 1)})
        filas.append({"activo": "AAA", "figura": "bandera", "neto": -0.01, "placebo": 0.0, "fecha": date(2017, 1 + i % 12, 2)})
        filas.append({"activo": "BBB", "figura": "canal", "neto": 0.001 * (-1) ** i, "placebo": 0.0, "fecha": date(2017, 1 + i % 12, 3)})
    return pd.DataFrame(filas)


def test_elige_una_figura_por_activo_solo_si_es_buena():
    el = lab77.elegir(_ops())
    assert list(zip(el.activo, el.figura, strict=True)) == [("AAA", "canal")]


def test_juzga_solo_parejas_elegidas():
    el = lab77.elegir(_ops())
    j = _ops().assign(fecha=lambda x: [date(2023, d.month, d.day) for d in x.fecha])
    x, r = lab77.juzgar(j, el)
    assert set(x.activo) == {"AAA"} and r["n"] == 12 and r["neto_pb"] > 0 and r["p_neto"] < 0.05
    _, vacio = lab77.juzgar(j, el.iloc[0:0])
    assert vacio["n"] == 0 and vacio["p_neto"] == 1.0
    assert np.isfinite(r["sobre_placebo_pb"])
