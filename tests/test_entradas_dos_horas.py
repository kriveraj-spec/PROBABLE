import numpy as np
import pandas as pd
import pytest

from herramientas.entrenar_entradas import evaluar
from probable.entradas_dos_horas import RASGOS, muestras, seleccionar


@pytest.fixture
def barras():
    fechas = pd.bdate_range("2020-10-01", "2020-11-30")
    indice = pd.DatetimeIndex(
        [
            t
            for d in fechas
            for t in pd.date_range(
                d.strftime("%Y-%m-%d") + " 09:30",
                periods=26,
                freq="15min",
                tz="America/New_York",
            )
        ]
    ).tz_convert("UTC")
    return pd.DataFrame(
        {
            "timestamp": indice,
            "open": 100.0,
            "high": 102.0,
            "low": 99.0,
            "close": 101.0,
            "volume": 500.0,
        }
    )


def test_decision_es_igual_con_el_futuro_oculto(barras):
    todo = muestras(barras)
    hora = todo.index[-1]
    truncado = muestras(barras[barras.timestamp < hora])
    pd.testing.assert_series_equal(todo.loc[hora, RASGOS], truncado.loc[hora, RASGOS])
    assert pd.isna(truncado.at[hora, "neto"])
    assert np.isclose(todo.at[hora, "neto"], 0.9995 / 1.0005 - 1)


def test_hueco_no_cambia_la_hora_y_media_sesion(barras):
    señales = muestras(barras)
    h = señales.index[-1]
    sin_entrada = muestras(barras[barras.timestamp != señales.at[h, "entrada"]])
    assert h in sin_entrada.index and pd.isna(sin_entrada.at[h, "neto"])
    assert h not in muestras(barras[barras.timestamp != h - pd.Timedelta("30min")]).index
    viernes = señales[señales.index.strftime("%Y-%m-%d") == "2020-11-27"]
    assert list(viernes.index.hour) == [15]  # 10:00 NY, sesión corta


def test_ranking_con_espera_y_empates():
    d = pd.DataFrame(
        {
            "decision": [1, 1, 2, 2, 3, 3],
            "activo": ["B", "A"] * 3,
            "estimado": [0.01, 0.02, -0.02, 0, 0.01, 0.01],
        }
    ).set_index("decision")
    s = seleccionar(d)
    assert s.activo.tolist() == ["A", "A", "A"]
    assert s.accion.tolist() == ["abrir_simulado", "esperar", "abrir_simulado"]


def test_futuro_no_altera_decision_del_mismo_anio():
    t = pd.bdate_range("2016-01-01", "2021-12-31", tz="UTC")
    p = pd.DataFrame(0.0, index=t.rename("decision"), columns=RASGOS)
    p = p.assign(activo="SPY", salida=t + pd.Timedelta("2h15min"), neto=0.01)
    original = evaluar(p)
    p.loc["2020", "neto"] = -0.02
    cambio = evaluar(p)
    pd.testing.assert_series_equal(original.loc["2020", "estimado"], cambio.loc["2020", "estimado"])
    p.loc["2020-01-03", "neto"] = np.nan
    with pytest.raises(ValueError, match="precio exacto"):
        evaluar(p)
