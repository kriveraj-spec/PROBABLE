"""Controles sintéticos del límite de lectura de LAB-54 a LAB-59."""

import pandas as pd
import pytest

from herramientas import integridad_sip as sip
from herramientas import lab54, lab56, lab59


@pytest.fixture
def archivo(tmp_path):
    return tmp_path / "spy_15m_sip_prueba.parquet"


def barras():
    t = pd.to_datetime(
        ["2015-12-31 23:45", "2016-01-01 00:00", "2024-12-31 23:45", "2025-01-01 00:00"],
        utc=True,
    )
    return pd.DataFrame(
        {
            "timestamp": t,
            "symbol": ["QQQ", "SPY", "SPY", "QQQ"],
            "open": 100.0,
            "high": 101.0,
            "low": 99.0,
            "close": 100.5,
            "volume": 14.0,
            "trade_count": 7,
            "vwap": 100.25,
            "sintetica": False,
        }
    )


def test_el_motor_recibe_ambos_limites_antes_de_los_rasgos(archivo, monkeypatch):
    barras().to_parquet(archivo, index=False, row_group_size=1)
    original = pd.read_parquet
    llamadas = []

    def vigilar(ruta, **kwargs):
        assert kwargs["engine"] == "pyarrow"
        assert kwargs["filters"] == [
            ("timestamp", ">=", pd.Timestamp("2016-01-01", tz="UTC")),
            ("timestamp", "<", pd.Timestamp("2025-01-01", tz="UTC")),
        ]
        llamadas.append(ruta)
        return original(ruta, **kwargs)

    def rasgos(b, activo):
        assert activo == "SPY" and len(b) == 2
        assert b.symbol.tolist() == ["SPY", "SPY"]
        assert {"vwap", "trade_count", "sintetica"} <= set(b)
        return pd.DataFrame({"inicio": b.timestamp, "decision": b.timestamp, "activo": activo})

    monkeypatch.setattr(pd, "read_parquet", vigilar)
    monkeypatch.setattr(lab54.velas, "rasgos_activo", rasgos)
    monkeypatch.setattr(lab54.velas, "con_mercado", lambda x, fed: x)
    monkeypatch.setattr(lab56.graficos, "RASGOS", ["dato"])
    monkeypatch.setattr(
        lab56.graficos,
        "rasgos",
        lambda b, a: rasgos(b, a)[["inicio", "activo"]].assign(dato=1),
    )
    monkeypatch.setattr(lab59.cb, "diario", lambda b: b)
    monkeypatch.setattr(lab59.cb, "preparar", lambda x, b: b)
    assert len(lab54.preparar(archivo.parent)) == 2
    diario = lab59.cargar(archivo.parent)
    assert diario.timestamp.tolist() == barras().timestamp.tolist()[1:3]
    assert llamadas == [archivo] * 3


def test_sin_columnas_opcionales_usa_simbolo_del_nombre_y_respeta_corte(archivo):
    barras().drop(columns=["symbol", "vwap", "trade_count", "sintetica"]).to_parquet(
        archivo, index=False
    )
    b = sip.leer_cerebro(archivo, "2022-01-01")
    assert b.symbol.tolist() == ["SPY"]
    assert "trade_count" not in b and "vwap" not in b


@pytest.mark.parametrize("simbolos", [["SPY", None], ["SPY", "QQQ"], ["QQQ", "QQQ"]])
def test_rechaza_simbolos_nulos_mezclados_o_incorrectos(archivo, simbolos):
    barras().iloc[1:3].assign(symbol=simbolos).to_parquet(archivo, index=False)
    with pytest.raises(ValueError, match="Símbolo"):
        sip.leer_cerebro(archivo, lab54.FIN)


@pytest.mark.parametrize("fin", ["2025-01-02", "2025-01-01 00:01", "2016-01-01", "NaT"])
def test_corte_invalido_se_rechaza_sin_abrir_el_archivo(archivo, fin):
    with pytest.raises(ValueError, match="Corte"):
        sip.leer_cerebro(archivo, fin)


def test_rechaza_simbolo_desconocido_y_serie_vacia(archivo):
    with pytest.raises(ValueError, match="universo"):
        sip.leer_cerebro(archivo.with_name("otro_15m_sip_prueba.parquet"), lab54.FIN)
    barras().iloc[[-1]].to_parquet(archivo, index=False)
    with pytest.raises(ValueError, match="Sin barras"):
        sip.leer_cerebro(archivo, lab54.FIN)


def test_defensa_si_el_lector_no_aplicara_filtros(archivo, monkeypatch):
    monkeypatch.setattr(sip, "_leer", lambda *args: barras().assign(symbol="SPY"))
    with pytest.raises(ValueError, match="fuera del intervalo"):
        sip.leer_cerebro(archivo, lab54.FIN)
