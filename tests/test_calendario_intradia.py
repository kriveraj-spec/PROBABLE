"""Simulación sintética. Las velas posteriores al cierre no aportan evidencia de riesgo."""

from copy import deepcopy

import numpy as np
import pandas as pd
import pytest

from herramientas import intradia_vivo as iv


@pytest.fixture
def mercado():
    dias = pd.date_range("2019-12-23", periods=4)
    reloj = pd.DatetimeIndex([
        t for dia in dias
        for t in pd.date_range(dia + pd.Timedelta("14h30min"), periods=26, freq="15min", tz="UTC")
    ])
    barras = pd.DataFrame({
        "symbol": "SPY", "timestamp": reloj, "close": 100 + np.sin(np.arange(len(reloj)))
    })
    perfil = pd.Series(1 / 25, index=range(26))
    perfil.iloc[0] = 0
    cal = {"SPY": {"z": np.linspace(-3, 3, 101), "perfil": perfil, "escala": iv.ESCALA_SESION}}
    return barras, pd.Series(20.0, index=dias), cal


def test_cierre_anticipado_feriado_y_futuro_oculto(mercado):
    barras, vix, cal = mercado
    completo = iv.actualizar([], barras, vix, cal)
    assert [p["fecha"] for p in completo] == ["2019-12-24"] * 6 + ["2019-12-26"] * 18
    assert pd.Timestamp(completo[5]["inicio"]) + iv.VELA + iv.HORIZONTE == pd.Timestamp(
        "2019-12-24 13:00", tz="America/New_York"
    )
    # A las 11:15 ET se conocen siete cierres. Solo seis horizontes caben y ninguno venció.
    temprano = iv.actualizar([], barras.iloc[:33], vix, cal)
    assert temprano == [{k: v for k, v in p.items() if k != "resultado"} for p in completo[:6]]
    alteradas = barras.copy()
    alteradas.loc[40:77, "close"] = 1e8  # postmercado del 24 y feriado del 25
    assert iv.actualizar(temprano, alteradas, vix, cal) == completo
    assert iv.actualizar([], barras.iloc[52:78], vix, cal) == []


def test_ventanas_antiguas_fuera_de_horario_se_conservan_sin_aprender(mercado):
    barras, vix, cal = mercado
    referencia = iv.actualizar([], barras, vix, cal)
    pendiente = dict(referencia[0], inicio="2019-12-24 11:00:00-05:00")
    pendiente.pop("resultado")
    vencida = dict(referencia[1], inicio="2019-12-24 11:15:00-05:00", ajuste_memoria=30.0)
    antiguos = [pendiente, vencida]
    assert not iv.vigentes(antiguos, pd.Timestamp("2019-12-24 11:20:00-05:00"))
    assert iv.agregados(antiguos) == {"pronosticos": 2, "calificados": 0, "excluidos": 2}
    assert iv.actualizar(deepcopy(antiguos), barras, vix, cal) == antiguos + referencia


def test_cripto_mantiene_el_dia_utc_incluso_en_feriado(mercado):
    _, vix, _ = mercado
    t = pd.date_range("2019-12-24", periods=192, freq="15min", tz="UTC")
    barras = pd.DataFrame({"timestamp": t, "symbol": "BTC/USD", "close": 100 + np.sin(range(192))})
    cal = {"BTC/USD": {"z": np.linspace(-3, 3, 101), "perfil": pd.Series(1 / 95, index=range(96))}}
    d = iv.actualizar([], barras, vix, cal)
    assert [p["fecha"] for p in d] == ["2019-12-25"] * 88
    assert pd.Timestamp(d[-1]["inicio"]) + iv.HORIZONTE == t[-1]
    assert iv.agregados(d)["calificados"] == 88


def test_recalibrar_aplica_calendario_y_conserva_cache_anterior(mercado, tmp_path, monkeypatch):
    barras, vix, _ = mercado
    cache = tmp_path / "anterior.npz"
    np.savez(cache, cal=np.array({}, dtype=object))
    anterior = cache.read_bytes()
    monkeypatch.setattr(iv, "CAL", cache)
    monkeypatch.setattr(iv, "CAL_REPO", tmp_path / "inexistente.npz")
    monkeypatch.setattr(iv, "SIMBOLOS", ["SPY"])
    monkeypatch.setattr(iv, "VOL_PROPIA", {"SPY"})
    monkeypatch.setattr(iv, "fred", lambda _: vix)
    monkeypatch.setattr(pd, "read_parquet", lambda *args, **kwargs: barras)

    def realizada(s):
        assert s.groupby("fecha").size().tolist() == [26, 14, 26]
        return None, pd.Series(20.0, index=s.fecha.unique())

    monkeypatch.setattr(iv, "realizada", realizada)
    assert len(iv.calibracion()["SPY"]["z"]) == 6 + 18
    assert cache.read_bytes() == anterior
