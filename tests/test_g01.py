"""Reglas de G01 v1 con barras sintéticas. Sin red ni datos reales."""

import warnings

import numpy as np
import pandas as pd

from probable import g01

warnings.filterwarnings("ignore", category=FutureWarning)


def barras(dias=("2024-03-04", "2024-03-05"), alto=None, vol=None):
    filas = []
    for d in dias:
        for t in pd.date_range(f"{d} 09:30", f"{d} 15:45", freq="15min", tz="America/New_York"):
            filas.append({"timestamp": t.tz_convert("UTC"), "open": 100.0, "high": 100.5,
                          "low": 99.5, "close": 100.0, "volume": 1000.0})
    b = pd.DataFrame(filas)
    for i, h in (alto or {}).items():
        b.loc[i, ["high", "close"]] = [h, h - 0.1]
    for i, v in (vol or {}).items():
        b.loc[i, "volume"] = v
    return b


def test_sesion_regular_filtra_horario_extendido():
    b = barras()
    extra = b.iloc[[0]].assign(timestamp=b["timestamp"].iloc[0] - pd.Timedelta("1h"))
    r = g01.sesion_regular(pd.concat([extra, b]))
    assert len(r) == 52 and r["franja"].iloc[0] == "09:30"
    assert (r["disponible_desde"] - r["timestamp"]).eq(pd.Timedelta("15min")).all()


def test_ruptura_estricta_y_nivel_sin_barra_actual():
    b = g01.sesion_regular(barras(alto={30: 101.0}))
    op = g01.oportunidades(b)
    assert len(op) == 1
    assert op.loc[0, "nivel"] == 100.5 and op.loc[0, "close"] > 100.5


def test_cierre_igual_al_nivel_no_es_ruptura():
    b = barras()
    b.loc[30, ["high", "close"]] = [100.5, 100.5]
    assert g01.oportunidades(g01.sesion_regular(b)).empty


def test_ventana_incompleta_se_excluye():
    b = g01.sesion_regular(barras(alto={26 + 12: 101.0}))  # 12:30 ET: salida 16:45 > cierre
    assert g01.oportunidades(b).empty


def test_cierre_anticipado():
    # 28-nov-2025 cierra a las 13:00: una ruptura a las 9:45 no completa 4 h
    b = g01.sesion_regular(barras(dias=("2025-11-25", "2025-11-28"), alto={27: 101.0}))
    assert g01.oportunidades(b).empty


def test_reserva_de_cuatro_horas():
    b = g01.sesion_regular(barras(alto={27: 101.0, 28: 102.0}))
    op = g01.oportunidades(b)
    assert len(op) == 1  # la segunda ruptura cae dentro de la reserva


def test_volumen_relativo_solo_usa_sesiones_previas():
    dias = pd.bdate_range("2024-01-02", periods=22).strftime("%Y-%m-%d")
    b = g01.sesion_regular(barras(dias=tuple(dias)))
    v = g01.volumen_relativo(b)
    assert v.iloc[: 26 * 20].isna().all()  # sin 20 sesiones previas no hay dato
    b.loc[b.index[-1], "volume"] = 5000.0  # el futuro no altera barras previas
    v2 = g01.volumen_relativo(b)
    assert v.iloc[:-1].equals(v2.iloc[:-1])
    assert v2.iloc[-1] == 5.0


def test_control_igual_frecuencia_respeta_cuota_por_franja():
    op = pd.DataFrame({"franja": ["09:30"] * 10 + ["10:00"] * 10,
                       "regla_b": [True] * 2 + [False] * 8 + [True] + [False] * 9,
                       "rango": np.arange(20.0)})
    r = pd.Series(np.r_[np.ones(10), np.zeros(10)])
    medias = g01.control_igual_frecuencia(op, r, n_rep=200)
    assert np.allclose(medias, 2 / 3)  # siempre 2 de la franja 09:30 y 1 de la 10:00
    assert g01.placebo_rango(op, r) == 2 / 3
