"""El seguimiento del desplome anota una vez, entra una hora tarde y no juzga antes de tiempo."""

import pandas as pd
import pytest

from herramientas import desplome_vivo as d


def _serie(n):
    s = pd.Series(100.0, pd.date_range("2026-12-20", periods=600, freq="h"))
    s.iloc[300:] = 80.0  # 1-ene 12:00
    s.iloc[301:] = 82.0
    s.iloc[320:] = 90.0
    return s.iloc[:n]


def test_anota_entra_tarde_y_cierra_despues():
    e = {}
    d.anotar("ETH", _serie(301), e)
    assert e["operaciones"] == []  # aún no hay precio de la hora siguiente
    d.anotar("ETH", _serie(305), e)
    assert e["operaciones"][0]["entra"] == 82.0 and "bruto" not in e["operaciones"][0]
    assert "ETH (cayó 20 %)" in d.informe(e)
    for _ in range(2):
        d.anotar("ETH", _serie(600), e)
    assert len(e["operaciones"]) == 1 and e["operaciones"][0]["bruto"] == pytest.approx(90 / 82 - 1, abs=1e-5)
    assert "van 1 de 60" in d.informe(e)


def test_lo_anterior_al_inicio_no_cuenta_y_una_falla_no_detiene():
    s = _serie(600)
    s.index = s.index - pd.Timedelta(days=30)

    def pedir(x):
        if x == "SOL":
            raise OSError
        return s
    e = d.seguir({}, pedir)
    assert e["operaciones"] == [] and e["sin_datos"] == ["SOL"]


def test_juzga_una_vez_con_60_dias():
    ops = [{"activo": "ETH", "senal": str(pd.Timestamp("2027-01-01") + pd.Timedelta(days=9 * i)), "bruto": 0.05 if i < 60 else -0.9, "azar": 0.0} for i in range(80)]
    assert "Se propone" in d.veredicto(d.tabla(ops)) and "60" in d.veredicto(d.tabla(ops[:59]))
    assert "Se descarta" in d.veredicto(d.tabla([o | {"bruto": 0.0} for o in ops]))
