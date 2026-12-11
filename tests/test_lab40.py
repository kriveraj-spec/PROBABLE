import numpy as np
import pandas as pd

from herramientas import lab40


def test_toma_la_primera_ruptura_y_las_dos_horas_siguientes():
    filas = []
    for f in range(18):
        r = 0.0
        if f == 2:
            r = 0.05  # ruptura al alza, se confirma en la franja 10
        if f == 3:
            r = 0.06  # segunda ruptura del mismo día: se ignora
        if f == 10:
            r = -0.01  # lo que pasa después: revierte
        filas.append({"fecha": pd.Timestamp("2023-01-03"), "franja": f, "franja_fin": f + 8, "r": r, "s": 0.01})
    e = lab40.eventos(pd.DataFrame(filas), (-1.6, 1.6))
    assert len(e) == 1
    assert e.franja.iloc[0] == 2
    assert np.isclose(e.firmado.iloc[0], 0.01)


def test_sin_ventana_siguiente_no_hay_evento():
    t = pd.DataFrame({"fecha": pd.Timestamp("2023-01-03"), "franja": [16, 17], "franja_fin": [24, 25],
                      "r": [0.05, 0.0], "s": 0.01})
    assert lab40.eventos(t, (-1.6, 1.6)).empty
