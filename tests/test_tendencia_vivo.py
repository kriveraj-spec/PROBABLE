from datetime import UTC, datetime

import numpy as np
import pandas as pd

from herramientas import tendencia_vivo as tv
from probable import zona_ruido as zr
from tests.test_zona_ruido import _velas


def _barras(dias: int = 40) -> pd.DataFrame:
    deriva = np.where(np.arange(dias) % 2 == 0, 0.02, -0.02)
    partes = []
    for s, a in enumerate(tv.ACTIVOS):
        b = _velas(dias, deriva, semilla=s)
        partes.append(b.assign(symbol=a))
    return pd.concat(partes, ignore_index=True)


def test_anota_una_vez_y_califica_con_retraso(monkeypatch):
    b = _barras()
    fechas = sorted(pd.to_datetime(b.timestamp).dt.tz_convert("America/New_York").dt.date.unique())
    monkeypatch.setattr(tv, "INICIO", str(fechas[-2]))
    tarde = datetime.combine(fechas[-1], datetime.min.time(), UTC) + pd.Timedelta(hours=23)
    nuevas = tv.anotar(b, [], tarde)
    assert nuevas and all(r["clase"] == "decision" for r in nuevas)
    assert tv.anotar(b, nuevas, tarde) == []  # no repite
    notas = tv.calificar(b, nuevas)
    assert {n["fecha"] for n in notas} == {str(fechas[-2]), str(fechas[-1])}
    # vistas después del cierre: no se pudieron ejecutar en vivo
    assert all(n["ops_real"] == 0 and n["real_pb"] == 0 for n in notas)
    assert any(n["ops"] > 0 for n in notas)
    # vistas a tiempo (al cierre de la vela): real = ideal
    a_tiempo = [dict(r, visto=tv.hora_vela(r["fecha"], r["vela"]).isoformat()) for r in nuevas]
    notas2 = tv.calificar(b, a_tiempo)
    assert all(np.isclose(n["ideal_pb"], n["real_pb"]) for n in notas2)
    assert tv.calificar(b, a_tiempo + notas2) == []
    assert "Tendencia intradía" in tv.informe(a_tiempo + notas2, b, tarde)


def test_dia_a_medias_solo_usa_velas_cerradas():
    b = _barras(30)
    m = zr.matrices(b.loc[b.symbol == "SPY"], parciales=True)
    hoy = len(m["c"]) - 1
    m["c"] = m["c"].copy()
    m["c"][hoy, 10:] = np.nan
    arriba, abajo = zr.bordes(m)
    assert all(k < 10 for k, _, _ in zr.eventos(m, hoy, arriba, abajo))


def test_combinar_usa_iex_hoy_si_trae_mas():
    b = _barras(3)
    hoy = pd.Timestamp(pd.to_datetime(b.timestamp).max()).tz_convert("America/New_York").normalize()
    de_hoy = pd.to_datetime(b.timestamp, utc=True) >= hoy.tz_convert("UTC")
    sip = b.loc[~de_hoy | (pd.to_datetime(b.timestamp, utc=True) < hoy.tz_convert("UTC") + pd.Timedelta(hours=15))]
    iex = b.loc[de_hoy].assign(close=lambda x: x.close * 1.001)
    c = tv.combinar(sip, iex, hoy)
    assert len(c) == len(b)
    assert (c.loc[pd.to_datetime(c.timestamp, utc=True) >= hoy.tz_convert("UTC"), "close"].values
            == iex.close.values).all()
