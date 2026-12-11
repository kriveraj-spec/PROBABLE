import numpy as np
import pandas as pd
import pytest

from herramientas.valor_esperado_2h import decidir, evaluar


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
