"""Pruebas sin cotizaciones ni acceso de red."""

import json
from io import BytesIO

import numpy as np
import pandas as pd
import pytest

from herramientas import lab_m03 as m
from investigacion.mente03 import datos


def test_cortes_detienen_lectura_antes_de_otra_fila():
    def tope(cuerpo):
        yield from BytesIO(cuerpo)
        raise AssertionError("Se solicitó una fila fuera de la muestra")

    ff = datos.french_filas(tope(b"20241230 ,0.35,0,0,0.04\n"))
    assert ff.iloc[0] == pytest.approx(1.0039)
    jp = datos.jgb_acotado(tope(b"Interest Rate\nDate,1Y,10Y\n2024/12/30,1,2\n"))
    assert jp.endswith(b"2024/12/30,1,2\n")


def test_series_no_admiten_duplicados_ni_faltantes():
    for muestra in (b"20241230,-99.99,0,0,0\n", b"20241227,1,0\n" * 2, b"20240105,1,0\n"):
        with pytest.raises(ValueError):
            datos.french_filas(BytesIO(muestra))
    with pytest.raises(ValueError):
        datos.validar(pd.Series([np.nan], index=[pd.Timestamp("2023-01-01")]))


def test_bono_admite_tipos_nulos_y_negativos():
    y = pd.Series([0.0, 0.0, -0.01, 0.0])
    for eur in [True, False]:
        p = datos.bono(y, eur)
        assert p.loc[1] == 1 and p.loc[2] > 1 and p.loc[3] < p.loc[2]
    assert datos.bono(y, False).loc[2] == pytest.approx((1 - 0.01 / 2) ** -20)


def test_ambos_calendarios_y_coincidencias():
    b = pd.read_csv(m.DIRECTORIO / "bancos.csv", parse_dates=["fecha"])
    assert b.groupby("banco").size().to_dict() == {"BCE": 72, "BoE": 75}
    assert not b.duplicated().any() and b.fecha.nunique() == 140
    assert b.fecha.dt.year.between(2016, 2024).all()


def test_vispera_no_ve_el_anuncio_ni_usa_el_otro_banco_como_control():
    s = pd.bdate_range("2021-12-30", "2022-01-31")
    x = pd.Series(100.0, index=s)
    x.loc["2022-01-12"] = 103
    x.loc["2022-01-13"] = 200
    x.loc["2022-01-19"] = 120
    d = pd.DatetimeIndex(["2022-01-13", "2022-01-20"])
    a = m.vispera(s, x, d[:1], d, 2022, 2024)
    assert a.r.iloc[0] == pytest.approx(0.03)
    assert a.base.iloc[0] == 0
    x.loc["2022-01-13"] = 10
    pd.testing.assert_frame_equal(m.vispera(s, x, d[:1], d, 2022, 2024), a)
    assert np.isnan(m.vispera(s, x, s[2:3], d, 2022, 2024).r.iloc[0])


def test_rebalanceo_decide_antes_de_la_entrada_y_no_mueve_huecos():
    s = pd.bdate_range("2021-12-01", "2022-12-31")
    ene = s[s.month == 1]
    a = pd.Series(100.0, index=s)
    b = a.copy()
    a[ene[-7]] = 110
    a[ene[-6]] = 90
    r = m.fin_mes(s, a, b, 2022, 2022)
    assert r.r.iloc[0] == pytest.approx(1 - 100 / 90)
    assert r.base.iloc[0] == 1 and r.r.iloc[1:].isna().all()
    assert pd.isna(m.fin_mes(s, a.drop(ene[-6]), b, 2022, 2022).r.iloc[0])


def test_gotobi_anticipa_domingo_y_no_salta_festivo():
    s = pd.bdate_range("2015-12-01", "2024-12-30").difference(pd.DatetimeIndex(["2022-06-09"]))
    d = m.gotobi(s)
    assert pd.Timestamp("2022-06-03") in d and pd.Timestamp("2022-06-06") not in d
    precios = pd.Series(np.arange(len(s)) + 100.0, index=s)
    x = m.divisas(s, precios, 2022, 2024)
    assert np.isnan(x.r.loc["2022-06-10"])


def test_signos_conservan_mes_y_empates():
    d = pd.Series(
        [1.0, 1.0, 1.0, -1.0],
        index=pd.to_datetime(["2022-01-01", "2022-01-02", "2022-02-01", "2022-02-02"]),
    )
    assert m.p_mensual(d) == 0.5
    assert m.p_mensual(d.iloc[2:]) == 1.0
    assert m.p_mensual(d.iloc[0:0]) == 1.0
    x = pd.Series(1.0, index=pd.date_range("2022-01-01", periods=20, freq="MS"))
    assert m.p_mensual(x) == m.p_mensual(x.copy()) >= 1 / 100001


def test_holm_mantiene_ausencias_y_no_omite_otros_requisitos():
    p = dict(zip(m.FAMILIA, [0.009, 0.01, 0.025, 0.8, 1]))
    assert list(m.holm(p).values()) == pytest.approx([0.045, 0.045, 0.075, 1, 1])
    with pytest.raises(ValueError):
        m.holm({"BCE": 0.001})
    r = {
        t: {
            k: {"n": 20, "cobertura": 0.8, "p": v, "acierto": 0.6, "control": 0.5, "neto_pb": 3}
            for k, v in p.items()
        }
        for t in m.TRAMOS
    }
    r["diseno"]["BoE"]["neto_pb"] = 0
    assert [k for k, v in m.decidir(r).items() if v] == ["BCE"]


def test_planificacion_y_resultado_agregado():
    assert m.sensibilidad(3) is None
    assert 10 < m.sensibilidad(213) < 11
    r = json.loads((m.DIRECTORIO / "resultado.json").read_text(encoding="utf8"))
    assert set(r["tramos"]) == set(m.TRAMOS)
    for tramo in r["tramos"].values():
        for ficha in tramo.values():
            assert ficha["n"] + len(ficha["omitidas"]) == ficha["calendario"]
            assert ficha["n"] == sum(y["n"] for y in ficha["anual"].values())
            assert ficha["doble_pb"] == pytest.approx(ficha["neto_pb"] - ficha["coste_pb"])
        assert m.holm({k: v["p"] for k, v in tramo.items()}) == {
            k: v["holm"] for k, v in tramo.items()
        }
    assert m.decidir(r["tramos"]) == r["pasa"]
