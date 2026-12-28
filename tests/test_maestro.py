import numpy as np
import pandas as pd
import pytest

from herramientas import maestro as h
from probable import maestro


def tabla(sesiones=30, activos=8, semilla=0):
    rng = np.random.default_rng(semilla)
    filas = []
    for d in pd.bdate_range("2027-01-04", periods=sesiones):
        dia = rng.normal(0, 0.003)
        for hora in (10, 12, 14):
            m = dia + rng.normal(0, 0.001)
            filas += [{"inicio": d + pd.Timedelta(hours=hora), "fecha": str(d.date()), "activo": f"A{a}", "r": m + rng.normal(0, 0.002), "costo": 3e-4} for a in range(activos)]
    return pd.DataFrame(filas)


def test_reparte_el_acierto_a_mano():
    t = pd.DataFrame({"inicio": [1, 1, 2, 2], "fecha": ["a", "a", "b", "b"], "activo": list("xyxy"), "r": [0.02, 0.01, -0.02, -0.01], "costo": 0.0})
    e = maestro.explicar(maestro.ventanas(t), pd.Series([1, 1, 1, 1]))
    assert e["acierto"] == e["azar"] == 0.5 and e["errores_del_mercado"] == 1 and e["sobre_azar"] == 0
    e = maestro.explicar(maestro.ventanas(t), pd.Series([1, 1, -1, -1]))
    assert e["acierto"] == 1 and e["elegir_dia"] == pytest.approx(0.5) and e["elegir_activo"] == pytest.approx(0)
    assert e["errores_del_mercado"] is None


def test_el_azar_no_es_habilidad_y_saber_el_activo_si():
    v = maestro.ventanas(tabla())
    rng = np.random.default_rng(1)
    falsos = 0
    for s in range(100):
        w = maestro.ventanas(tabla(semilla=s))
        e = maestro.explicar(w, pd.Series(rng.choice([-1, 1], len(w)), w.index))
        falsos += e["sobre_azar"] > 2 * e["error"]
    assert falsos <= 7
    e = maestro.explicar(v, np.sign(v.propio))
    assert e["elegir_activo"] > 0.1 and "Es más que suerte" in maestro.leccion("x", e)


def test_pocas_sesiones_no_concluyen():
    v = maestro.ventanas(tabla(5))
    e = maestro.explicar(v, np.sign(v.r))
    assert "Faltan 15" in maestro.leccion("x", e)
    assert set(maestro.examen({"x": e}).values()) == {None}
    assert maestro.explicar(v, pd.Series(0, v.index)) is None


def test_informe_sin_y_con_examen():
    v = maestro.ventanas(tabla())
    e = {"x": maestro.explicar(v, pd.Series(1, v.index))}
    ex = maestro.examen(e)
    assert ex["mercado"] is True and ex["sin_habilidad"] is True and ex["baja"] is None
    texto = h.informe(e, e, ex)
    assert "30 de 20 sesiones" in texto and "**se cumple**" in texto and "**pendiente**" in texto
    assert "Llevan 0 de" in h.informe(e, {}, maestro.examen({}))
