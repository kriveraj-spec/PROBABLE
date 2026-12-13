import numpy as np
import pandas as pd
import pytest

from herramientas.valor_esperado_2h import (
    _corregir_optimismo,
    decidir,
    evaluar,
    resumir,
)


def test_una_clase_mas_probable_puede_perder_por_magnitud_o_costos():
    historial = [[1.0] * 10, [-5.0] * 10, [0.0] * 10]
    probs = [0.6, 0.3, 0.1]
    bruto, lado = decidir(historial, probs, 0.01)
    assert bruto == pytest.approx(-0.009)
    assert lado == -1
    assert decidir(historial, probs, 0.0001)[1] == 0
    assert decidir(historial, [0.95, 0.03, 0.02], 0.01)[1] == 1
    assert np.isnan(decidir([[], *historial[1:]], probs, 0.01)[0])


def test_solo_aprende_al_vencimiento_incluso_si_espero():
    t = pd.date_range("2020-01-01", periods=36, freq="h", tz="UTC")
    panel = pd.DataFrame(
        {
            "activo": "SPY",
            "riesgo": 0.01,
            "tarde": 0,
            "bruto": np.tile([0.01, -0.02, 0], 12),
            "salida": t + pd.Timedelta("3h"),
        },
        index=t,
    )
    pron = (
        panel[["activo", "salida"]]
        .rename(columns={"salida": "vence"})
        .assign(largo=0.9, corto=0.05, sin_margen=0.05)
    )
    anterior = evaluar(panel, pron)
    assert anterior.bruto_esperado.iloc[:32].isna().all()
    assert anterior.iloc[32].lado == 1
    assert anterior.iloc[32].n_sin_margen == 10
    revisado = panel.copy()
    revisado.loc[t[32], "bruto"] = -0.15
    nuevo = evaluar(revisado, pron)
    pd.testing.assert_series_equal(
        anterior.bruto_esperado.iloc[:35], nuevo.bruto_esperado.iloc[:35]
    )
    assert nuevo.bruto_esperado.iloc[35] != anterior.bruto_esperado.iloc[35]
    with pytest.raises(ValueError, match="alineado"):
        evaluar(panel, pron.iloc[::-1])


def test_optimismo_respeta_vencimientos_y_aprende_de_propuestas_vetadas():
    t = pd.date_range("2020-01-01", periods=6, freq="h", tz="UTC")
    d = pd.DataFrame(
        {
            "salida": [t[2], t[3], t[4], t[5], t[5], t[5] + pd.Timedelta("1h")],
            "lado": [1, 1, 1, -1, 1, 1],
            "neto_esperado": 0.001,
            "neto": [-0.12, 0.001, 0.20, -0.1, 0.001, 0.001],
        },
        index=t,
    )
    m = _corregir_optimismo(d)
    assert m.lado_filtrado.tolist() == [1, 1, 0, -1, 1, 1]
    assert m.experiencias_lado.tolist() == [0, 0, 1, 0, 3, 4]
    assert m.neto_propuesta_ajustado.iloc[2] == pytest.approx(0.001 - 0.121 / 11)
    assert m.neto_filtrado.iloc[2] == 0


def test_sin_propuestas_reporta_efectivo_y_error_indefinido():
    t = pd.date_range("2020-01-01", periods=2, freq="D", tz="UTC")
    d = pd.DataFrame(
        {
            "activo": "A",
            "tarde": 0,
            "salida": t + pd.Timedelta("2h"),
            "bruto": 0.0,
            "riesgo": 0.01,
        },
        index=t,
    )
    p = d.rename(columns={"salida": "vence"}).assign(
        largo=0.3, corto=0.3, sin_margen=0.4
    )
    r = resumir(evaluar(d, p))
    assert r["propuestas_aceptadas"] == 0
    assert r["filtrado_pb_turno"] == r["control_aceptacion_pb_turno"] == 0
    assert np.isnan(r["error_absoluto_ajustado_pb"])
