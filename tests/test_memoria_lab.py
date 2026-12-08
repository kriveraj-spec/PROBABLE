from datetime import date

import numpy as np
import pandas as pd
import pytest

from probable.memoria_lab import contextos, registrar, resumen

DIAS = list(pd.bdate_range(end="2021-12-31", periods=60).date) + [
    date(2022, 1, 3),
    date(2022, 1, 4),
]
CIERRES = pd.Series(np.arange(len(DIAS)) + 100.0, index=DIAS)
CORTE = "2022-01-05T12:00Z"


def fila(i=55, **cambios):
    return {
        "sesion": DIAS[i],
        "activo": "SPY",
        "estrategia": "demo",
        "entrada_t": f"{DIAS[i + 1]} 14:30Z",
        "salida_t": f"{DIAS[i + 2]} 14:30Z",
        "r": 0.012,
    } | cambios


def guardar(p, *filas, version="v1"):
    return registrar(p, version, "SPY", pd.DataFrame(filas), CIERRES, DIAS)


def test_contexto_no_ve_el_mismo_dia_ni_el_futuro():
    antes = contextos(CIERRES, DIAS)
    assert antes.iloc[40].direccion == "sin_historia"
    assert antes.iloc[41].direccion == "alcista"
    otra = CIERRES.copy()
    otra.iloc[41:] = 1
    pd.testing.assert_frame_equal(antes.iloc[:42], contextos(otra, DIAS).iloc[:42])
    assert contextos(CIERRES.drop(DIAS[25]), DIAS).iloc[41].direccion == "sin_historia"


def test_lateral_bajista_y_volatilidad():
    assert contextos(CIERRES * 0 + 100, DIAS).iloc[-1].direccion == "lateral"
    assert contextos(200 - CIERRES, DIAS).iloc[-1].direccion == "bajista"
    c = CIERRES.copy()
    c.iloc[-5] = 900
    assert contextos(c, DIAS).iloc[-1].volatilidad == "mayor"


def test_corte_reinicio_y_versiones(tmp_path):
    p = tmp_path / "memoria.sqlite"
    assert guardar(p, fila())["nuevas"] == 1
    assert guardar(p, fila())["repetidas"] == 1
    guardar(p, fila(r=-0.1), version="v2")
    assert resumen(p, "v1", fila()["salida_t"]).empty
    registro = resumen(p, "v1", CORTE).iloc[0]
    assert registro.operaciones == registro.positivas == 1
    assert registro.media_neta == 0.012
    assert resumen(p, "v2", CORTE).iloc[0].peor == -0.1


def test_conflicto_revierte_lote(tmp_path):
    p = tmp_path / "m.db"
    guardar(p, fila())
    with pytest.raises(ValueError, match="incompatible"):
        guardar(p, fila(51), fila(r=0.09))
    assert resumen(p, "v1", CORTE).operaciones.sum() == 1


def test_fronteras(tmp_path):
    p = tmp_path / "m.db"
    validacion = fila(59, sesion=DIAS[60])
    assert guardar(p, fila(57), fila(58), fila(59), validacion) == {
        "nuevas": 1,
        "repetidas": 0,
        "cruces": 2,
        "validacion": 1,
    }
    assert resumen(p, "v1", CORTE).operaciones.sum() == 1


@pytest.mark.parametrize(
    "cambios",
    [
        {"activo": "QQQ"},
        {"entrada_t": "2021-12-28 14:30"},
        {"salida_t": "2025-01-02 15:00Z"},
        {"salida_t": fila()["entrada_t"]},
        {"r": np.nan},
        {"r": np.inf},
        {"r": -1.2},
        {"estrategia": ""},
    ],
)
def test_datos_invalidos(tmp_path, cambios):
    with pytest.raises(ValueError):
        guardar(tmp_path / "m.db", fila(**cambios))


def test_calendario():
    with pytest.raises(ValueError):
        contextos(CIERRES, DIAS[::-1])
    with pytest.raises(ValueError):
        contextos(CIERRES, DIAS[:-1])
