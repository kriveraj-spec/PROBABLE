from datetime import date

import numpy as np
import pandas as pd
import pytest

from probable import lab4


def _panel(n=400, semilla=1):
    ses = pd.Index([d.date() for d in pd.bdate_range("2016-01-04", periods=n)], name="sesion")
    rng = np.random.default_rng(semilla)
    activos = ["SPY", "QQQ", "TLT"]
    ap = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.01, (n, 3)), 0)), index=ses, columns=activos)
    ci = ap * (1 + rng.normal(0, 0.002, ap.shape))
    return ap, ci


def test_catalogo_tiene_12_variantes_unicas():
    nombres = [v.nombre for v in lab4.catalogo()]
    assert len(nombres) == 12 and len(set(nombres)) == 12


def test_rotacion_elige_el_mayor_rendimiento_pasado_y_entra_despues_de_la_senal():
    ap, ci = _panel()
    ci["QQQ"] = 100 * np.exp(0.02 * np.arange(len(ci)))  # siempre el mejor en el pasado
    v = lab4.Variante("R_L1_N1", "R", meses=1, n=1)
    op = lab4.operaciones(v, ap, ci)
    assert (op["activo"] == "QQQ").all()
    assert (op["entrada"] < op["salida"]).all()
    fm = lab4.fin_de_mes(ap.index)
    assert set(op["entrada"]) <= {ap.index[e + 1] for e in fm}


def test_el_futuro_no_cambia_senales_pasadas():
    ap, ci = _panel()
    v = lab4.Variante("R_L3_N1", "R", meses=3, n=1)
    a = lab4.operaciones(v, ap, ci)
    ap2, ci2 = ap.copy(), ci.copy()
    ci2.iloc[-30:] *= 3
    ap2.iloc[-30:] *= 3
    b = lab4.operaciones(v, ap2, ci2)
    corte = ap.index[-31]
    pd.testing.assert_series_equal(a.loc[a["salida"] < corte, "activo"], b.loc[b["salida"] < corte, "activo"])


def test_costo_hace_neto_menor_que_bruto():
    ap, ci = _panel()
    for v in lab4.catalogo():
        op = lab4.operaciones(v, ap, ci)
        if not op.empty:
            assert (op["neto"] < op["bruto"]).all(), v.nombre


def test_vispera_detecta_festivos_entre_semana():
    ses = pd.Index([date(2016, 7, 1), date(2016, 7, 5), date(2016, 7, 6), date(2016, 7, 8)])
    assert list(lab4.visperas(ses)) == [0, 2]


def test_prueba_final_prohibida():
    with pytest.raises(ValueError):
        lab4.periodo(date(2024, 12, 31), date(2025, 1, 2))
    assert lab4.periodo(date(2021, 12, 30), date(2022, 1, 3)) == "cruce"
