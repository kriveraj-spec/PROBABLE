from datetime import date

import pandas as pd

from herramientas import fin_mes_vivo as fm


def _barras():
    fechas = pd.bdate_range("2026-12-14", "2027-02-10")
    filas = []
    for i, d in enumerate(fechas):
        for s in fm.ACTIVOS:
            filas.append({"symbol": s, "timestamp": pd.Timestamp(d).tz_localize("America/New_York").tz_convert("UTC"),
                          "close": 100 + i})
    return pd.DataFrame(filas)


def test_solo_meses_completos_desde_inicio():
    x = fm.tabla(_barras(), date(2027, 2, 10))
    assert x.index.min() >= fm.INICIO
    assert max(x.index) < date(2027, 2, 1)
    dic = [d for d in x.index if d.month == 12]
    assert x.loc[dic, "fin_mes"].sum() == 3


def test_informe_vacio_y_con_datos():
    assert "Aún no hay" in fm.informe(fm.tabla(_barras(), date(2026, 12, 22)), date(2026, 12, 22))
    txt = fm.informe(fm.tabla(_barras(), date(2027, 2, 10)), date(2027, 2, 10))
    assert "| TLT |" in txt and "Meses completos: 2" in txt
