from datetime import UTC, datetime

import numpy as np
import pandas as pd

from herramientas import escenarios


def _pron():
    return [{"fecha": "2026-12-14", "activo": a, "h": h, "cierre": 100.0, "p05": -0.02 * h ** 0.5, "p95": 0.02 * h ** 0.5,
             "vix": 18} for a in ("SPY", "TLT") for h in (1, 2)]


def test_genera_todas_las_justificaciones_con_mil_caminos():
    filas = escenarios.generar(_pron(), {"SPY": 0.01}, {"noticias": {"SPY": 3}, "fed_en": 0, "dias_subasta": 2},
                               datetime(2026, 12, 14, 21, tzinfo=UTC))
    assert len(filas) == 4 * len(escenarios.JUSTIFICACIONES)
    f = {(x["activo"], x["h"], x["familia"]): x for x in filas}
    assert f[("SPY", 1, "sigue_hoy")]["media"] > 0 > f[("SPY", 1, "revierte_hoy")]["media"]
    assert f[("SPY", 1, "fed")]["media"] > 0 and f[("TLT", 1, "fed")]["media"] == 0
    assert f[("TLT", 2, "subasta")]["media"] < 0 and f[("SPY", 2, "noticias")]["media"] > 0
    assert f[("SPY", 1, "volatil")]["q"][-1] > f[("SPY", 1, "calma")]["q"][-1]


def test_califica_solo_lo_vencido_y_premia_al_que_acierta():
    filas = escenarios.generar(_pron(), {"SPY": 0.01}, {}, datetime(2026, 12, 14, 21, tzinfo=UTC))
    cierres = pd.DataFrame({"SPY": [100.0, 103.0], "TLT": [100.0, 99.0]},
                           index=pd.to_datetime(["2026-12-14", "2026-12-15"]))
    d = escenarios.calificar(filas, cierres)
    vencidos = [e for e in d if "real" in e]
    assert vencidos and all(e["h"] == 1 for e in vencidos)
    spy = {e["familia"]: e for e in vencidos if e["activo"] == "SPY"}
    assert spy["sigue_hoy"]["perdida"] < spy["revierte_hoy"]["perdida"]
    texto = "\n".join(escenarios.resumen(d))
    assert "Ranking general" in texto and "sigue_hoy" in texto


def test_pinball_cero_si_todos_los_cuantiles_aciertan_exacto():
    assert escenarios.pinball([0.01] * len(escenarios.Q), 0.01) == 0
    assert np.isclose(escenarios.pinball([0.0] * len(escenarios.Q), 0.0), 0)
