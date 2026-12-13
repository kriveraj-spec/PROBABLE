import numpy as np
import pandas as pd
import pytest

from herramientas.buscar_reglas_2h import (
    REGLAS,
    acciones,
    buscar,
    control_azar,
    estresar,
    resultado,
)


def panel():
    t = pd.bdate_range("2016-01-01", "2021-12-31", tz="UTC", name="decision")
    return pd.DataFrame(
        {
            "activo": "TEST",
            "entrada": t + pd.Timedelta("15min"),
            "salida": t + pd.Timedelta("135min"),
            "impulso": 0.02,
            "riesgo": 0.01,
            "ubicacion": 0.95,
            "vol_rel": np.log(3.0),
            "bruto": 0.01,
            "tarde": 0.0,
        },
        index=t,
    )


def test_reglas_independientes_del_resultado_y_corte_temporal():
    p = panel()
    assert len(set(REGLAS)) == 2160
    assert acciones(p.drop(columns="bruto")).shape == (len(p), 2160)
    d, _ = buscar(p)
    p.loc["2020", "bruto"] = -0.05
    otro, _ = buscar(p)
    pd.testing.assert_series_equal(otro.loc["2020", "regla"], d.loc["2020", "regla"])
    assert (otro.loc["2020", "neto"] < 0).all()


def test_efectivo_si_ninguna_regla_supera_costos():
    p = panel().assign(bruto=0.0)
    d, h = buscar(p)
    assert not h.candidata.any() and (d.regla == -1).all() and (d.neto == 0).all()
    assert not control_azar(d, 50).any()


def test_control_conserva_lados_por_mes_y_turno():
    t = pd.to_datetime(["2020-01-02", "2020-01-03", "2020-02-03", "2020-02-04"], utc=True)
    d = pd.DataFrame(
        {"bruto": [0.04, -0.02, 0.01, 0.03], "lado": [1, -1, 0, 0], "tarde": [1, 1, 0, 1]}, index=t
    )
    d["neto"] = resultado(d.lado, d.bruto)
    simulaciones = control_azar(d, 512)
    alternativas = [
        resultado(np.array(lados), d.bruto).mean() * 1e4 for lados in ([1, -1, 0, 0], [-1, 1, 0, 0])
    ]
    assert np.unique(simulaciones.round(8)).tolist() == sorted(np.round(alternativas, 8))
    assert np.array_equal(simulaciones, control_azar(d, 512))


def test_demora_usa_la_apertura_exacta_y_respeta_espera():
    p = panel().iloc[:2].assign(lado=[1, 0])
    indice = [p.entrada.iloc[0] + pd.Timedelta("15min"), p.salida.iloc[0]]
    precios = pd.Series([100.0, 102.0], index=indice)
    d = estresar(p, precios)
    assert d.demora_15.iloc[0] == pytest.approx(resultado(1, 0.02))
    assert d.demora_15.iloc[1] == 0.0
    assert np.isnan(estresar(p, precios.iloc[1:]).demora_15.iloc[0])
