from datetime import date

import pandas as pd
import pytest

from probable.control_mensual import control_mensual
from probable.laboratorio import costo_lado


def datos():
    filas = []
    for activo in ("QQQ", "SPY"):
        for i in range(4):
            dia = date(2021, 1 + i // 2, 4 + i)
            r = (1 if activo == "SPY" else -1) * (i + 1) / 100 / (1 + costo_lado(activo))
            filas.append([activo, dia, "A", i % 2 == 0, r, r if i % 2 == 0 else 0.0])
    return pd.DataFrame(
        filas, columns=["activo", "sesion", "estrategia", "operar", "referencia", "r"]
    )


def test_preserva_simultaneidad_y_se_reproduce():
    x = datos()
    a = control_mensual(x)
    pd.testing.assert_frame_equal(a, control_mensual(x.sample(frac=1, random_state=4)))
    assert a.p05_control[0] == pytest.approx(0)
    assert a.p95_control[0] == pytest.approx(0)


def test_un_dia_por_mes_y_activo():
    x = datos().query("activo=='SPY'")
    a = control_mensual(x).iloc[0]
    assert a.neto == pytest.approx(40)
    assert a.p05_control == pytest.approx(40)
    assert a.p95_control == pytest.approx(60)
    assert a.control_medio == pytest.approx(50, abs=1)
    assert a.sin_mejor_propio == pytest.approx(10)
    assert a.mejor_fecha_propia == date(2021, 2, 6)


def test_no_mueve_una_senal_a_dias_sin_cobertura():
    x = datos().drop(0)
    a = control_mensual(x).iloc[0]
    assert a.p05_control == pytest.approx(10)
    assert a.p95_control == pytest.approx(10)


def test_rechaza_duplicados_y_validacion():
    x = datos()
    with pytest.raises(ValueError):
        control_mensual(pd.concat([x, x]))
    x.loc[0, "sesion"] = date(2022, 1, 3)
    with pytest.raises(ValueError):
        control_mensual(x)
