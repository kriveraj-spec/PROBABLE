"""El seguimiento del desplome anota una vez, entra una hora tarde y no juzga antes de tiempo."""

import numpy as np
import pandas as pd
import pytest

from herramientas import desplome_vivo as d

HOY = pd.Timestamp("2027-01-03")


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
    assert "ETH (cayó 20 %)" in d.informe(e, HOY)
    for _ in range(2):
        d.anotar("ETH", _serie(600), e)
    assert len(e["operaciones"]) == 1 and e["operaciones"][0]["bruto"] == pytest.approx(90 / 82 - 1, abs=1e-5)
    assert "van 1 de 60" in d.informe(e, HOY)


def test_lo_anterior_al_inicio_no_cuenta_y_una_falla_no_detiene():
    s = _serie(600)
    s.index = s.index - pd.Timedelta(days=30)

    def pedir(x):
        if x == "SOL":
            raise OSError
        return s
    e = d.seguir({}, HOY, pedir)
    assert e["operaciones"] == [] and e["sin_datos"] == ["SOL"]


def test_sin_precio_de_salida_queda_pendiente_y_luego_sale_en_el_ultimo():
    e, s = {}, _serie(600)
    s.iloc[310:] = np.nan  # deja de cotizar antes de la salida
    d.anotar("ETH", s, e)
    o = e["operaciones"][0]
    assert "bruto" not in o and o["ultimo"] == 82.0
    d.cerrar_perdidas(e["operaciones"], pd.Timestamp(o["sale"]) + pd.Timedelta(days=6))
    assert "bruto" not in o
    d.anotar("ETH", _serie(600), e)  # si el dato aparece, se usa
    assert o["bruto"] == pytest.approx(90 / 82 - 1, abs=1e-5)
    del o["bruto"]
    o["ultimo"] = 8.2
    d.cerrar_perdidas(e["operaciones"], pd.Timestamp(o["sale"]) + pd.Timedelta(days=8))
    assert o["bruto"] == pytest.approx(-0.9) and o["sin_salida"]


def test_juzga_una_vez_con_60_dias_completos():
    def caso(n, gana=0.05):
        return {"operaciones": [{"activo": "ETH", "senal": str(pd.Timestamp("2027-01-01") + pd.Timedelta(days=9 * i)), "bruto": gana, "azar": 0.0} for i in range(n)]}
    tarde = pd.Timestamp("2029-01-01")
    assert "van 59 de 60" in d.veredicto(caso(59), tarde)
    e = caso(60)
    ultimo = e["operaciones"][-1]
    assert "falta" in d.veredicto(e, pd.Timestamp(ultimo["senal"]) + pd.Timedelta(hours=30))
    abierta = {k: v for k, v in ultimo.items() if k != "bruto"} | {"activo": "SOL"}
    e["operaciones"].append(abierta)
    assert "falta" in d.veredicto(e, tarde) and "juicio" not in e
    abierta["bruto"] = 0.05
    assert "Se propone" in d.veredicto(e, tarde)
    abierta["bruto"] = -0.99
    e["operaciones"] += [o | {"bruto": -0.9} for o in caso(80)["operaciones"][60:]]
    assert "Se propone" in d.veredicto(e, tarde)  # ya quedó escrito
    assert "Se descarta" in d.veredicto(caso(60, 0.0), tarde)
