"""LAB-ER1: sale antes del reporte, encuentra una subida plantada y no inventa otra."""

from datetime import date, timedelta

import numpy as np
import pandas as pd

from herramientas import laber1 as er

SES = [d.date() for d in pd.bdate_range("2016-07-01", "2024-12-31")]


def _mundo(planta: float, semilla: int = 0) -> dict:
    rng, n = np.random.default_rng(semilla), 200
    r = rng.normal(0, 0.015, (len(SES), n))
    ev = [(f"S{j}", i, True) for j in range(n) for i in range(20 + int(rng.integers(60)), len(SES), 63)]
    for s, i, _ in ev:
        r[i - 5 : i, int(s[1:])] += planta / 5
    c = pd.DataFrame(100 * np.cumprod(1 + r, 0), index=SES, columns=[f"S{j}" for j in range(n)])
    return er.estudio(er.medir(pd.DataFrame(ev, columns=["simbolo", "i", "previsible"]), c, c > 0))


def test_senal_plantada_y_azar():
    x = _mundo(0.006)
    assert x["pasa"] and x["tablas"]["todo"]["bruto_pb"] > 40
    assert not any(_mundo(0.0, s)["pasa"] for s in range(1, 5))


def test_no_toca_el_salto_del_reporte():
    c = pd.DataFrame({"A": 100.0, "B": 100.0}, index=SES[:20])
    c.loc[SES[10]:, "A"] = 150.0  # salta con el reporte de la sesión 10
    t = er.medir(pd.DataFrame([("A", 10, True)], columns=["simbolo", "i", "previsible"]), c, c > 0)
    assert t.exceso[0] == 0 and t.entrada[0] == SES[4] and t.salida[0] == SES[9]


def test_hora_repetidos_previsible_e_ingreso():
    e = pd.DataFrame({"simbolo": ["A", "B"], "desde": [date(2010, 1, 1), date(2030, 1, 1)]})
    d = SES[30]
    filas = [("A", f"{d} 16:05", "2.02,9.01"), ("A", f"{SES[35]} 08:00", "2.02"), ("A", f"{d + timedelta(days=364)} 07:00", "2.02"),
             ("A", f"{SES[100]} 07:00", "8.01"), ("B", f"{d} 07:00", "2.02")]
    a = pd.DataFrame(filas, columns=["simbolo", "hora", "items"])
    x = er.reportes(a, pd.to_datetime(a.hora), e, SES)
    assert list(x.i) == [31, SES.index(d + timedelta(days=364))] and list(x.previsible) == [False, True]
