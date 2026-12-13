from datetime import date

import numpy as np
import pandas as pd

from herramientas import lab45, lab46, verificar_macro
from probable import calendario


def test_listas_bls_completas_y_ordenadas():
    for lista in (calendario.EMPLEO, calendario.IPC):
        assert len(lista) == 108 and list(lista) == sorted(lista)
        assert {d.year for d in lista} == set(range(2016, 2025))
        assert all(sum(d.year == y and d.month == m for d in lista) == 1 for y in range(2016, 2025) for m in range(1, 13))
    assert all(d.weekday() == 4 or d == date(2020, 7, 2) or d == date(2021, 7, 2) for d in calendario.EMPLEO)


def test_fechas_del_archivo_bls():
    crudo = '<a href="/news.release/archives/empsit_02052016.htm">x</a> cpi_01202016.htm'
    assert verificar_macro.fechas_en(crudo, "empsit") == {date(2016, 2, 5)}
    assert verificar_macro.fechas_en(crudo, "cpi") == {date(2016, 1, 20)}


def test_marca_y_detecta_un_premio_sembrado():
    dias = pd.Index([d.date() for d in pd.bdate_range("2016-01-01", "2024-12-31")])
    rng = np.random.default_rng(0)
    r = pd.Series(rng.normal(0, 0.005, len(dias)), index=dias)
    m = lab46.marcas(dias, set(calendario.EMPLEO), set(calendario.IPC))
    assert m.empleo.sum() == 108 and not (m.fomc & m.empleo_o_ipc).all()
    r[m.empleo_o_ipc] += 0.004
    base = ~m.empleo_o_ipc & ~m.fomc
    sel = m.empleo_o_ipc | base
    assert lab45.probar(r[sel], m.loc[sel, "empleo_o_ipc"], 1)["p"] < 0.01
