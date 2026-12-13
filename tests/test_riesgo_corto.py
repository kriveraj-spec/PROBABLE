import numpy as np
import pandas as pd
import pytest

from probable.riesgo_corto import evaluar


@pytest.mark.parametrize(("cierre", "caida"), [(95, 0), (94.99, 1), (95.01, 0)])
def test_umbral_y_vencimiento_de_una_hora(cierre, caida):
    inicio = pd.Timestamp("2020-01-06 09:30", tz="America/New_York")
    indice = pd.date_range(inicio, periods=13, freq="15min")
    precios = pd.Series([101, 99, 102, 101, 100, 99, 98, 97, cierre, 96, 98, 97, 99], index=indice)
    vence = inicio + pd.Timedelta(minutes=135)
    antes = evaluar(precios, "hora", vence - pd.Timedelta(seconds=1))
    despues = evaluar(precios, "hora", vence)
    assert len(antes) == 1
    assert np.isnan(antes.iloc[0].caida)
    assert antes.iloc[0].logistica == despues.iloc[0].logistica
    assert despues.iloc[0].caida == caida
    assert despues.iloc[1].aprendidos == 1
    assert despues.iloc[1].historica == (caida + 1) / 11


def test_combinacion_aprende_solo_de_resultados_observados():
    from probable.riesgo_corto import REFERENCIAS, Aprendiz

    m = Aprendiz(0.01)
    p = m.estimar(0.02)
    assert p["combinada"] == pytest.approx(np.mean([p[k] for k in REFERENCIAS]))
    assert m.estimar(0.02) == p
    m.aprender(0.02, -0.02, p)
    pesos = np.exp([-((p[k] - 1) ** 2) for k in REFERENCIAS])
    nuevo = m.estimar(0.02)
    assert nuevo["combinada"] == pytest.approx(
        np.average([nuevo[k] for k in REFERENCIAS], weights=pesos)
    )


def test_diario_pendiente_y_alertas():
    from herramientas.simular_alertas import simular

    d = pd.DataFrame(
        {
            "aprendidos": [59, 60, 61, 62, 63, 64],
            "combinada": [0.2, 0.1, 0.15, 0.09, 0.02, 0.5],
            "caida": [1, 1, 0, 1, 0, np.nan],
        }
    )
    diario, r = simular(d, "combinada")
    assert diario.decision.tolist() == [
        "esperar",
        "alertar",
        "alertar",
        "vigilar",
        "vigilar",
        "alertar",
    ]
    assert [r[k] for k in ("evaluadas", "alertas", "detectadas", "falsas", "omitidas")] == [
        4,
        2,
        1,
        1,
        1,
    ]
