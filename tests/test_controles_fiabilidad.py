"""Casos adversos sintéticos para la réplica F1, sin archivos de mercado."""

import numpy as np
import pandas as pd
import pytest

from herramientas import integridad_sip as sip
from probable import fiabilidad


@pytest.fixture
def barras():
    return pd.DataFrame(
        {
            "timestamp": pd.date_range("2019-12-24 14:30", periods=14, freq="15min", tz="UTC"),
            "symbol": "SPY",
            "open": 10.0,
            "high": 10.0,
            "low": 10.0,
            "close": 10.0,
            "volume": 25.0,
            "trade_count": 4.0,
        }
    )


@pytest.mark.parametrize("lector", [sip.leer, lambda ruta: sip.leer_rango(ruta, sip.FIN)])
@pytest.mark.parametrize("fallo", ["nulo", "sin_estadisticas", "sin_zona"])
def test_rechaza_antes_de_filtrar_filas(barras, tmp_path, lector, fallo, monkeypatch):
    if fallo == "nulo":
        # La sesión ya está completa. El NaT extra quedaría invisible tras filtrar.
        barras = pd.concat([barras, barras.iloc[:1].assign(timestamp=pd.NaT)], ignore_index=True)
    if fallo == "sin_zona":
        barras["timestamp"] = barras.timestamp.dt.tz_localize(None)
    ruta = tmp_path / "muestra.parquet"
    barras.to_parquet(
        ruta, index=False, row_group_size=14, write_statistics=fallo != "sin_estadisticas"
    )
    monkeypatch.setattr(pd, "read_parquet", lambda *a, **kw: pytest.fail("Lectura de filas"))
    with pytest.raises(ValueError, match="nulos|zona"):
        lector(ruta)


def test_lectura_filtrada_conserva_solo_el_diseno(barras, tmp_path):
    ruta = tmp_path / "muestra.parquet"
    extra = barras.iloc[:2].copy()
    extra["timestamp"] = pd.to_datetime(["2015-12-31", "2022-01-01"], utc=True)
    pd.concat([extra, barras]).to_parquet(ruta, index=False)
    for b in (sip.leer(ruta), sip.leer_rango(ruta, sip.FIN)):
        assert b.timestamp.tolist() == barras.timestamp.tolist()


@pytest.mark.parametrize("fin", ["2025-01-02", "2016-01-01", "2020-01-01 12:00", pd.NaT])
def test_corte_historico_validado_incluso_sin_lector(barras, fin):
    with pytest.raises(ValueError, match="fuera"):
        sip.sesion_historica(barras, fin)
    with pytest.raises(ValueError, match="fuera"):
        sip.leer_rango(None, fin)


def test_auditoria_estricta_no_amplia_el_diseno(barras):
    with pytest.raises(ValueError, match="fuera"):
        sip.auditar(barras, "SPY", "2019-12-24", "2022-01-02")
    with pytest.raises(ValueError, match="fuera"):
        sip.auditar(barras, "SPY", "2015-12-31", "2019-12-25")


@pytest.mark.parametrize(
    ("campo", "valor"),
    [
        ("timestamp", pd.NaT),
        ("volume", np.inf),
        ("volume", np.nan),
        ("trade_count", np.inf),
        ("trade_count", 0.5),
        ("close", np.nan),
        ("close", np.inf),
    ],
)
def test_historico_rechaza_datos_invalidos(barras, campo, valor):
    barras.loc[5, campo] = valor
    with pytest.raises(ValueError):
        sip.sesion_historica(barras, sip.FIN)


@pytest.fixture
def panel():
    return fiabilidad.retrospectiva(pd.Series([0.3, 0.4] * 50))


@pytest.mark.parametrize("valor", [np.nan, np.inf, -0.1, 1.01])
def test_brier_invalido_no_produce_significacion(panel, valor):
    panel.loc[20, "brier_reciente"] = valor
    with pytest.raises(ValueError, match="Brier"):
        fiabilidad.contrastes(panel)


@pytest.mark.parametrize("periodo", [1, 2, 20])
def test_diferencias_sin_variacion_entre_bloques(panel, periodo):
    panel["brier_reciente"] = 0.1
    panel["brier_nominal"] = 0.2 + (np.arange(len(panel)) % periodo) / 100
    with pytest.raises(ValueError, match="degenerado"):
        fiabilidad.contrastes(panel)


def test_bloques_y_orden(panel):
    for n in (20, 39):
        with pytest.raises(ValueError, match="dos bloques"):
            fiabilidad.contrastes(panel.iloc[:n])
    for invalidas in (panel.iloc[::-1], pd.concat([panel, panel.iloc[[-1]]])):
        with pytest.raises(ValueError, match="orden"):
            fiabilidad.contrastes(invalidas)
    assert set(fiabilidad.contrastes(panel.iloc[:40])) == {"nominal", "acumulada"}
