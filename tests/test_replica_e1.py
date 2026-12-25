"""Pruebas de LAB-M03 sin red y sin históricos privados."""

import json

import numpy as np
import pandas as pd
import pytest

from herramientas import replica_e1 as e


@pytest.mark.parametrize(
    ("formato", "ultimo"), [("%Y%m%d", b"20241231"), ("%Y-%m-%d", b"2024-12-31")]
)
def test_lector_se_detiene_sin_pedir_fila_siguiente(formato, ultimo):
    def filas():
        yield ultimo + b",1"
        raise AssertionError("Se pidió una fila de la reserva")

    assert list(e.acotar(filas(), formato)) == [ultimo + b",1"]
    with pytest.raises(ValueError):
        list(e.acotar([], formato))
    with pytest.raises(ValueError):
        e.curva(2025)


def test_bono_devengo_sin_mover_tasa_y_perdida_al_subir():
    r = e.bono(pd.Series([0.0, 0.0, 0.03, 0.03, 0.04])).pct_change()
    assert r[1] == 0
    assert r[2] == pytest.approx((1 + 0.03 / 2) ** -20 - 1)
    assert r[3] == pytest.approx(0.03 / 252)
    assert r[4] < 0


def test_fecha_exacta_filtro_y_diferencia_de_retornos():
    idx = pd.bdate_range("2004-01-01", periods=60)
    a = pd.Series(np.arange(100.0, 160.0), index=idx)
    b = pd.Series(100.0, index=idx)
    base = e.serie(e.par(a, b), idx)
    # Un festivo anterior a la ventana no elimina las 50 últimas cotizaciones comunes.
    remoto = e.serie(e.par(a, b.drop(idx[-20])), idx)
    assert remoto.d2.iloc[-1] and remoto.d1.iloc[-1]
    a.iloc[-2] = 50
    alterado = e.serie(e.par(a, b), idx)
    assert base.d1.iloc[-1] and not alterado.d1.iloc[-1]
    assert base.d2.iloc[-1] and alterado.d2.iloc[-1]
    assert alterado.pb.iloc[-1] == pytest.approx(10000 * (159 / 50 - 1))
    hueco = e.serie(e.par(a, b.drop(idx[-2])), idx)
    assert np.isnan(hueco.pb.iloc[-1])
    assert np.isfinite(e.serie(e.par(a, b.drop(idx[-2]))).pb.iloc[-1])


def test_mismo_filtro_en_comparacion_y_separacion_de_aciertos():
    idx = pd.bdate_range("2020-01-02", periods=4)
    a = pd.DataFrame({"pb": [1, 2, 12, 50], "d1": True, "d2": [True, True, True, False]}, index=idx)
    b = pd.DataFrame(
        {"pb": [7, -9, 8, 100], "d1": True, "d2": [False, False, False, True]}, index=idx
    )
    r = e.comparar(a, b, idx)
    assert r["etf_filtro_propio_d2"]["n"] == 1
    assert r["etf_comun"]["n"] == r["proxy_comun"]["n"] == 3
    assert r["proxy_comun"]["direcciones"] == 3
    assert r["proxy_comun"]["ganancias"] == 1
    assert r["etf_comun"]["doble_pb"] == pytest.approx(2 - 2 * 5.18)
    assert r["proxy_menos_etf"]["neto_pb"] == pytest.approx(3 - 8.36 + 5.18)


def test_influencia_ordena_por_aporte_neto_total():
    x = pd.Series(
        [10.0, 10.0, 11.0, 20.0, 40.0],
        index=pd.to_datetime(
            ["2011-01-03", "2011-02-03", "2012-01-03", "2013-01-03", "2014-01-03"]
        ),
    )
    r = e.influencia(x)
    assert r["mayores_aportes"] == [2014, 2013, 2011]
    assert r["sin_tres"]["n"] == 1
    assert r["sin_cada_anio_pb"]["2011"] == pytest.approx((11 + 20 + 40) / 3 - 8.36, abs=5e-5)


def test_calendario_bls_y_reproduccion_congelada():
    calendario = pd.read_csv(e.INV / "empleo.csv").fecha
    assert calendario.is_unique and calendario.is_monotonic_increasing
    assert len(calendario) == 372 and calendario.max() == "2024-12-06"
    original = set(json.loads((e.INV / "empleo_original.json").read_text("utf8"))["empleo"])
    assert original - set(calendario) == {"1997-07-09", "2000-01-19"}
    assert set(calendario[calendario < "2016"]) - original == {
        "1994-01-07",
        "1997-07-03",
        "2000-01-07",
        "2003-01-10",
    }
    r = json.loads((e.INV / "replica_e1.json").read_text("utf8"))
    assert r["replica"]["evento"]["n"] == 180
    assert r["replica"]["evento"]["ganancias"] == 108
    assert r["replica"]["h1"]["p"] == 6 / 20001
    assert r["replica"]["h2"]["p"] == 1 / 20001
    for nombre in ("extra", "diseno", "juicio"):
        s = r[nombre]
        assert s["etf_comun"]["n"] == s["proxy_comun"]["n"]
        assert s["proxy_comun"]["n"] <= s["filtro_d2"]["n"] <= s["sin_filtro"]["n"]
