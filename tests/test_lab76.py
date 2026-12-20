from datetime import date

import numpy as np
import pandas as pd

from herramientas import lab76 as L


def _barras(dias=3, simbolo="SPY", subir_final=True):
    filas = []
    for k, d in enumerate(pd.bdate_range("2023-03-01", periods=dias)):
        precio = 100.0 + k
        for i in range(26):
            t = pd.Timestamp(d.date()).tz_localize("America/New_York") + pd.Timedelta(minutes=570 + 15 * i)
            o = precio + 0.01 * i
            c = o + (0.5 if (subir_final and i >= 24) else 0.01)
            filas.append({"symbol": simbolo, "timestamp": t.tz_convert("UTC"), "open": o, "high": c, "low": o, "close": c,
                          "volume": 1000})
    return pd.DataFrame(filas)


def test_tabla_intradia_toma_velas_correctas():
    t = L.tabla_intradia(_barras())
    x = t.iloc[1]
    assert x.completa and x.n == 26
    assert x.a1530 == 101.0 + 0.24 and x.cierre == round(101.0 + 0.25 + 0.5, 10)
    assert x.c1515 == 101.0 + 0.22 + 0.01


def test_permutacion_enumera_y_sortea():
    f = [date(2023, m, 1) for m in range(1, 5)]
    assert L.permutacion(f, np.array([1.0, 1, 1, 1])) == 1 / 16
    f2 = [date(2020 + i // 12, i % 12 + 1, 1) for i in range(40)]
    p = L.permutacion(f2, np.ones(40))
    assert p == 1 / 20001
    assert L.permutacion([], np.array([])) == 1.0


def test_p1_continua_el_signo_del_dia():
    it = L.tabla_intradia(_barras(30))
    act = pd.Series(np.r_[np.ones(25), 10.0, np.ones(4)], index=list(it.index))
    ev, n = L.p1_apalancados(it, act)
    assert n == 1 and len(ev) == 1 and ev.bruto.iloc[0] > 0


def test_tercer_viernes_y_vencimiento_vx():
    assert L.tercer_viernes(2024, 6) == date(2024, 6, 21)
    ses = {d.date() for d in pd.bdate_range("2023-01-01", "2023-12-31")}
    assert date(2023, 5, 17) in L.vencimientos_vx(ses)


def test_p5_trimestre_y_reembolso_y_vx():
    idx = [d.date() for d in pd.bdate_range("2016-01-04", "2016-12-30")]
    c = pd.DataFrame({"SPY": np.linspace(100, 120, len(idx)), "TLT": np.linspace(100, 90, len(idx))}, index=idx)
    ev, n = L.p5_trimestre(c)
    assert n == 3 and len(ev) == 3  # sin el primer trimestre de 2016
    html = "Statement May 1, 2024 ... May 1, 2024 ... May 8, 2024 ... July 31, 2024 ... March 6, 2024"
    assert L.fechas_reembolso(html) == [date(2024, 5, 1), date(2024, 7, 31)]
    ses = [d.date() for d in pd.bdate_range("2023-01-02", "2023-03-31")]
    v1, v2 = date(2023, 2, 15), date(2023, 3, 22)
    f1 = pd.Series(20.0, index=ses)
    f2 = pd.Series(21.0, index=ses)
    f1[ses[ses.index(v1) - 1]] = 19.0  # el que vence baja: el corto gana
    ev, n = L.p4_vx([v1, v2], {v1: f1, v2: f2}, ses)
    assert len(ev) == 1 and ev.bruto.iloc[0] > 0 and ev.costo.iloc[0] > 0


def test_par_intradia_signo_fijo():
    a, b = L.tabla_intradia(_barras(3, "IWM")), L.tabla_intradia(_barras(3, "SPY", subir_final=False))
    ev, n = L.par_intradia(list(a.index)[1:], a, b, 1, "IWM", "SPY")
    assert n == 2 and (ev.bruto > 0).all()
