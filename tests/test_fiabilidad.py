import numpy as np
import pandas as pd
import pytest

from probable import fiabilidad as f


def test_cautela_solo_con_sesiones_cerradas():
    assert not f.pronosticar([1] * 19)["cautela"]
    assert f.pronosticar([1] * 4 + [0] * 16)["cautela"]
    assert not f.pronosticar([1] * 10 + [0] * 20)["cautela"]
    assert f.pronosticar([])["reciente"] == 0.1


def test_sin_futuro_y_brier_individual():
    y = pd.Series([0.5] * 40)
    previo = f.retrospectiva(y)
    y.iloc[20:] = 0
    nuevo = f.retrospectiva(y)
    cols = ["nominal", "acumulada", "reciente", "cautela"]
    pd.testing.assert_frame_equal(previo[cols].iloc[:21], nuevo[cols].iloc[:21])
    assert previo.brier_nominal.iloc[0] == pytest.approx(0.41)
    assert nuevo.reciente.iloc[21] != previo.reciente.iloc[21]


@pytest.mark.parametrize(
    "y",
    [
        pd.Series([np.nan]),
        pd.Series([-0.01]),
        pd.Series([1.1]),
        pd.Series([0, 0], index=[1, 1]),
        pd.Series([0, 0], index=[1, 0]),
    ],
)
def test_rechazo(y):
    with pytest.raises(ValueError):
        f.retrospectiva(y)


def test_holm_y_repeticion():
    panel = f.retrospectiva(pd.Series([0.0, 0.5] * 50))
    test = f.contrastes(panel)
    assert test == f.contrastes(panel)
    assert all(0 < r["p"] <= r["holm"] <= 1 for r in test.values())


def test_estres_con_recuperacion_lenta():
    r = f.estres()
    assert r["estable"]["alertas_dias_61_90"] < 0.05
    assert r["cambio"]["alertas_dias_61_90"] > r["cambio"]["alertas_dias_91_120"] > 0.1
