from datetime import date

import pandas as pd

from herramientas import rebalanceo_vivo as rv


def test_dia_senal_diciembre_2026():
    senal, fin = rv.dia_senal(2026, 12)
    assert fin == date(2026, 12, 31) and senal == date(2026, 12, 23)


def _cierres():
    fechas = [d.date() for d in pd.bdate_range("2026-11-20", "2026-12-31") if d.date() not in (date(2026, 11, 26), date(2026, 12, 25))]
    spy = [100 + 0.5 * i for i in range(len(fechas))]  # acciones suben
    tlt = [100.0] * len(fechas)
    return pd.DataFrame({"SPY": spy, "TLT": tlt}, index=fechas)


def test_anotar_y_calificar():
    c = _cierres()
    reg = rv.anotar([], c, date(2026, 12, 22), "x")
    assert reg == []  # no es el día
    reg = rv.anotar([], c, date(2026, 12, 23), "x")
    assert len(reg) == 1 and reg[0]["posicion"] == "largo TLT / corto SPY" and reg[0]["mtd_pb"] > 0
    assert rv.anotar(reg, c, date(2026, 12, 23), "y") == reg  # una vez por mes
    reg = rv.calificar(reg, c)
    assert reg[0]["resultado_pb"] < 0  # SPY siguió subiendo: la apuesta contraria pierde
    assert "Meses calificados: 1" in rv.informe(reg, date(2026, 12, 31))
