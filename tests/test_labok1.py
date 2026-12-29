"""LAB-OK1: lee la lista, no entra antes de saber, y encuentra una señal plantada sin inventar otra."""

from datetime import date

import numpy as np
import pandas as pd

from herramientas import labok1 as ok

WIKI = """{| class="wikitable"
! Symbol
|-
|{{NyseSymbol|MMM}}
|[[3M]]||[[Industrials]]||x||[[Saint Paul, Minnesota]]
|1957-03-04||0000066740||1902
|-
|{{NasdaqSymbol|APP}}
|[[AppLovin]]||[[Information Technology]]||x||y
|2025-09-22||0001751008||2012
|}"""


def test_lista():
    e = ok.empresas(WIKI)
    assert list(e.simbolo) == ["MMM", "APP"] and e.cik[0] == 66740 and e.desde[1] == date(2025, 9, 22)


def _mundo(planta: float, semilla: int = 0):
    rng = np.random.default_rng(semilla)
    ses = [d.date() for d in pd.bdate_range("2016-06-01", "2024-12-31")]
    n = 40
    r = rng.normal(0, 0.015, (len(ses), n))
    e = pd.DataFrame({"simbolo": [f"S{j}" for j in range(n)], "cik": range(n), "desde": date(2010, 1, 1)})
    filas = []
    for _ in range(6000):
        i, j = int(rng.integers(2, len(ses) - 30)), int(rng.integers(n))
        k = str(rng.choice(["5.02", "8.01", "1.01,9.01", "7.01"]))
        filas.append((f"S{j}", pd.Timestamp(ses[i]) + pd.Timedelta(hours=int(rng.choice([8, 17]))), k))
        if k == "5.02":
            i0 = i + (filas[-1][1].hour >= 16)
            r[i0 + 1 : i0 + 6, j] += np.sign(r[i0, j]) * planta / 5
    c = pd.DataFrame(100 * np.cumprod(1 + r, 0), index=ses, columns=e.simbolo)
    o = c.shift(1).bfill()
    a = pd.DataFrame(filas, columns=["simbolo", "hora", "items"])
    ev = ok.eventos(a, a.hora, e, ses)
    miembros = pd.DataFrame(True, index=c.index, columns=c.columns)
    return ok.estudio({p: ok.medir(ev, o, c, miembros, p) for p in ok.PLAZOS})


def test_senal_plantada_y_azar():
    r = _mundo(0.02)
    assert r["elegida"][:2] == ["5.02", "seguir"] and r["pasa"]
    assert sum(_mundo(0.0, s)["pasa"] for s in range(1, 9)) <= 1


def test_hora_resultados_e_ingreso_al_indice():
    ses = [date(2020, 1, d) for d in (6, 7, 8, 9, 10, 13, 14)]
    e = pd.DataFrame({"simbolo": ["A", "B"], "desde": [date(2010, 1, 1), date(2020, 1, 9)]})
    a = pd.DataFrame([("A", "2020-01-06 09:00", "8.01"), ("A", "2020-01-06 16:05", "7.01,9.01"), ("B", "2020-01-08 09:00", "8.01"),
                      ("A", "2020-01-10 09:00", "2.02,9.01"), ("A", "2020-01-11 10:00", "5.02"), ("A", "2020-01-14 17:00", "8.01")],
                     columns=["simbolo", "hora", "items"])
    ev = ok.eventos(a, pd.to_datetime(a.hora), e, ses)
    assert [tuple(x) for x in ev.to_numpy()] == [("A", 0, "8.01"), ("A", 1, "7.01")]


def test_entra_despues_de_la_reaccion():
    ses = [d.date() for d in pd.bdate_range("2020-01-06", periods=12)]
    c = pd.DataFrame({"A": 100.0, "B": 100.0}, index=ses)
    c.loc[ses[2]:, "A"] = 110.0
    o = c.copy()
    c.loc[ses[7]:, "A"] = 121.0
    t = ok.medir(pd.DataFrame([("A", 2, "8.01")], columns=["simbolo", "i", "clase"]), o, c, c > 0, 5)
    assert t.entrada[0] == ses[3] and abs(t.reaccion[0] - 0.05) < 1e-9 and abs(t.exceso[0] - 0.05) < 1e-9


def test_cierre_corto_y_tramos_que_no_se_tocan():
    ses = [date(2020, 11, 25), date(2020, 11, 27), date(2020, 11, 30)]
    e = pd.DataFrame({"simbolo": ["A"], "desde": [date(2010, 1, 1)]})
    a = pd.DataFrame({"simbolo": "A", "hora": pd.to_datetime(["2020-11-25 14:00", "2020-11-27 14:00"]), "items": "8.01"})
    assert list(ok.eventos(a, a.hora, e, ses).i) == [0, 2]
    t = pd.DataFrame({"clase": "8.01", "entrada": [date(2021, 12, 20), date(2021, 12, 29)], "salida": [date(2021, 12, 27), date(2022, 1, 4)],
                      "reaccion": 0.01, "exceso": 0.01, "costo": 0.0})
    assert ok.resumen(t, "8.01", "seguir", ok.ELEGIR)["casos"] == 1 and ok.resumen(t, "8.01", "seguir", ok.VERIFICAR)["casos"] == 0
