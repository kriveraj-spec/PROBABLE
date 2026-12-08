"""Pruebas de aceptación de la guía de Codex (PR #39) para el diagnóstico de decisiones."""

import numpy as np
import pandas as pd
import pytest

from probable import diagnostico, lab11

PROBS = [0.99, 0.90, 0.80, 0.70, 0.60, 0.55]


def _pr(fechas, futuros=None, probs=PROBS):
    filas = []
    for i, f in enumerate(fechas):
        for j, p in enumerate(probs):
            fut = futuros[i][j] if futuros is not None else (0.01 if j == 0 else -0.01)
            filas.append({"fecha": f, "activo": f"A{j}", "sigma": 0.01, "futuro": fut, "bloque": "2000", "GBM": p})
    return pd.DataFrame(filas)


def test_el_motor_elige_uno_y_se_mide_ese():
    pr = _pr(pd.bdate_range("2000-01-03", periods=1))
    w = lab11.posiciones(pr, "GBM", 1)
    pos, inv = diagnostico.posiciones_tomadas(pr, w, "GBM")
    assert list(pos["activo"]) == ["A0"] and inv == []
    assert diagnostico.resumen(pos).iloc[0]["acierto %"] == 100.0


def test_fechas_intermedias_no_cambian_el_diagnostico():
    fechas = pd.bdate_range("2000-01-03", periods=11)
    pr = _pr(fechas)
    w = lab11.posiciones(pr, "GBM", 5)
    assert list(w.index) == [fechas[0], fechas[5], fechas[10]]
    a = diagnostico.resumen(diagnostico.posiciones_tomadas(pr, w, "GBM")[0])
    pr2 = pr.copy()
    intermedias = ~pr2["fecha"].isin(w.index)
    pr2.loc[intermedias, "futuro"] = -pr2.loc[intermedias, "futuro"]
    b = diagnostico.resumen(diagnostico.posiciones_tomadas(pr2, w, "GBM")[0])
    pd.testing.assert_frame_equal(a, b)


def test_pendiente_no_se_sustituye_y_la_etiqueta_no_mueve_pesos():
    f = pd.bdate_range("2000-01-03", periods=1)
    pr = _pr(f, futuros=[[np.nan, 0.01, 0.01, 0.01, 0.01, 0.01]])
    w = lab11.posiciones(pr, "GBM", 1)
    pos, _ = diagnostico.posiciones_tomadas(pr, w, "GBM")
    assert list(pos["resultado"]) == ["pendiente"]
    assert diagnostico.resumen(pos).iloc[0]["acierto %"] == "sin evidencia"
    pr2 = _pr(f, futuros=[[np.nan, -0.01, 0.01, 0.01, 0.01, 0.01]])
    pd.testing.assert_frame_equal(w, lab11.posiciones(pr2, "GBM", 1))


def test_corta_que_cae_acierta_y_planos_no_inventan_tasas():
    f = pd.bdate_range("2000-01-03", periods=1)
    probs = [0.01, 0.5, 0.5, 0.5, 0.5, 0.5]
    pr = _pr(f, futuros=[[-0.02, 0, 0, 0, 0, 0]], probs=probs)
    w = lab11.posiciones(pr, "GBM", 1)
    pos, _ = diagnostico.posiciones_tomadas(pr, w, "GBM")
    assert pos.iloc[0]["peso"] < 0 and pos.iloc[0]["resultado"] == "acierto"
    pr_plano = _pr(f, futuros=[[0.0] * 6], probs=probs)
    r = diagnostico.resumen(diagnostico.posiciones_tomadas(pr_plano, w, "GBM")[0]).iloc[0]
    assert r["acierto %"] == "sin evidencia" and r["planos"] == 1


def test_duplicados_rechazados():
    pr = _pr(pd.bdate_range("2000-01-03", periods=1))
    with pytest.raises(ValueError):
        diagnostico.posiciones_tomadas(pd.concat([pr, pr.iloc[:1]]), lab11.posiciones(pr, "GBM", 1), "GBM")
