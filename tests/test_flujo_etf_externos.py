"""La lectura de series externas se prueba con respuestas inventadas, sin red."""

import json
from datetime import UTC, datetime
from urllib.parse import parse_qs, urlsplit

import pytest

from herramientas import flujo_etf_externos as etf

T = int(datetime(2024, 12, 31, 14, 30, tzinfo=UTC).timestamp())


def ejemplo(marcas=(T,), simbolo="VOO"):
    precios = {
        "quote": [{"open": [50], "close": [60], "volume": [2000]}],
        "adjclose": [{"adjclose": [30]}],
    }
    return json.dumps({"meta": {"symbol": simbolo}, "timestamp": marcas, "indicators": precios})


def test_intervalo_bloqueado_en_origen():
    for activo in etf.ACTIVOS:
        query = parse_qs(urlsplit(etf.url(activo)).query)
        assert query["period1"] == ["1451606400"]
        assert query["period2"] == ["1735689599"]
    with pytest.raises(ValueError):
        etf.url("VOO?range=max")


@pytest.mark.parametrize("t", [T + 86400, etf.PERIODO1 - 1, etf.PERIODO1, None, True])
def test_cortes_utc_y_nueva_york_antes_de_los_indicadores(t):
    sin_indicadores = json.dumps({"symbol": "VOO", "timestamp": [t]})
    with pytest.raises(ValueError, match="Fechas"):
        etf.filas(sin_indicadores, "VOO")


def test_ajuste_de_apertura_y_rechazo_de_identidad_ambigua():
    (fila,) = etf.filas(ejemplo(), "VOO")
    assert (fila["fecha"], fila["open"], fila["close"]) == ("2024-12-31", 25, 30)
    assert (fila["open_raw"], fila["close_raw"], fila["volume"]) == (50, 60, 2000)
    with pytest.raises(ValueError, match="Símbolo"):
        etf.filas(ejemplo(), "IEF")
    with pytest.raises(ValueError, match="repetidas"):
        etf.filas(ejemplo((T, T)), "VOO")
    with pytest.raises(ValueError):
        etf.filas(ejemplo((T - 86400, T)), "VOO")


def test_conserva_faltantes_y_no_reemplaza_series(tmp_path, monkeypatch):
    monkeypatch.setattr(etf, "descargar", lambda a: etf.filas(ejemplo(), a))
    calendario = {"2024-12-30", "2024-12-31"}
    ficha = etf.guardar("VOO", tmp_path, calendario)
    assert ficha["n"] == 1 and ficha["faltantes"] == ["2024-12-30"]
    monkeypatch.setattr(etf, "descargar", lambda _: pytest.fail("Descarga repetida"))
    assert etf.guardar("VOO", tmp_path, calendario) == ficha
