from datetime import date

import numpy as np
import pandas as pd

from herramientas import lab45


def test_marcas_del_calendario_real():
    m = lab45.marcas(lab45.sesiones("2019-03-01", "2024-12-31")).set_index("fecha")
    assert m.loc[date(2024, 3, 11), "semana_vencimiento"] and m.loc[date(2024, 3, 15), "semana_vencimiento"]
    assert m.loc[date(2024, 3, 18), "semana_siguiente"] and not m.loc[date(2024, 3, 18), "semana_vencimiento"]
    assert m.loc[date(2019, 4, 18), "semana_vencimiento"]  # Viernes Santo: vence el jueves
    assert m.loc[date(2024, 7, 3), "vispera_feriado"] and m.loc[date(2024, 5, 24), "vispera_feriado"]
    assert not m.loc[date(2024, 7, 5), "vispera_feriado"] and not m.loc[date(2024, 3, 15), "vispera_feriado"]


def test_probar_y_holm():
    rng = np.random.default_rng(0)
    r = pd.Series(rng.normal(0, 0.01, 2000))
    marca = pd.Series(np.arange(2000) % 5 == 0)
    r[marca] += 0.004
    assert lab45.probar(r, marca, 1)["p"] < 0.01 and lab45.probar(r, marca, -1)["p"] > 0.9
    assert lab45.holm({"a": 0.01, "b": 0.02, "c": 0.5}) == {"a": True, "b": True, "c": False}
    assert lab45.holm({"a": 0.03, "b": 0.02, "c": 0.5}) == {"b": False, "a": False, "c": False}
