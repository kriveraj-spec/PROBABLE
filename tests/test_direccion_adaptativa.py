import json

import numpy as np
import pandas as pd
import pytest

from herramientas.direccion_adaptativa import consultar, control, entrenar, simular
from probable.direccion_adaptativa import RASGOS, Memoria, contextos


@pytest.fixture(scope="module")
def barras():
    t = pd.date_range("2020-09-01", "2020-12-03", freq="15min", tz="UTC")
    precio = 100 + np.sin(np.arange(len(t)) / 5)
    return pd.DataFrame(
        {
            "symbol": "SPY",
            "timestamp": t,
            "open": precio,
            "high": precio + 1,
            "low": precio - 1,
            "close": precio + 0.1,
            "volume": 200,
        }
    )


def test_futuro_oculto_y_sesion_corta(barras):
    x = contextos(barras)
    hora = x.index[-4]
    ahora = contextos(barras[barras.timestamp < hora])
    pd.testing.assert_series_equal(x.loc[hora], ahora.loc[hora])
    assert len(x.loc["2020-11-27"]) == 3
    assert (x.salida < x.cierre_sesion).all()
    with pytest.raises(ValueError, match="incompleta"):
        contextos(barras.loc[barras.timestamp != hora - pd.Timedelta("1h")])


def test_aprende_al_cierre_y_rechaza_duplicados(barras):
    x = contextos(barras)
    dia = x.loc["2020-11-27"]
    m = Memoria("SPY")
    real = pd.Series(0.01, index=dia.index)
    cierre = dia.cierre_sesion.iloc[0]
    with pytest.raises(ValueError, match="abierta"):
        m.cerrar(dia, real, cierre - pd.Timedelta("1min"))
    assert m.sesiones == 0
    p = m.cerrar(dia, real, cierre)
    assert p.bruto_estimado.eq(0).all()
    guardado = m.estado()
    with pytest.raises(ValueError, match="posterior"):
        m.cerrar(dia, real, cierre)
    assert m.estado() == guardado
    restaurada = Memoria.restaurar(json.loads(json.dumps(guardado, allow_nan=False)))
    siguiente = x.loc["2020-11-30"]
    pd.testing.assert_frame_equal(
        m.pronosticar(siguiente), restaurada.pronosticar(siguiente)
    )


def test_consulta_bloquea_memoria_vieja_y_aplica_factor_por_lado(barras):
    m = Memoria("SPY", sesiones=100, ultima="2020-11-27T18:00:00+00:00")
    m.cruzado[RASGOS.index("constante")] = -40
    m.producto[0] = 1
    hora = pd.Timestamp("2020-11-30T15:05:00Z")
    assert consultar(m.estado(), barras, hora)["motivo"] == "correccion_por_errores"
    m.producto[1] = 1
    p = consultar(m.estado(), barras, hora)
    assert p["accion"] == "corto_simulado"
    assert p == consultar(m.estado(), barras.loc[barras.timestamp < hora], hora)
    assert (
        consultar(m.estado(), barras, hora, p["salida"])["motivo"] == "posicion_abierta"
    )
    assert (
        consultar(m.estado(), barras, hora + pd.Timedelta("1D"))["motivo"]
        == "memoria_desfasada"
    )


def test_sin_solapamiento_y_permutacion_conserva_el_plan():
    t = pd.date_range("2019-04-01T14:00Z", periods=11, freq="15min")
    d = pd.DataFrame(
        {
            "salida": t + pd.Timedelta("135min"),
            "estimado": 0.01,
            "minuto": np.arange(len(t)),
            "cierre_sesion": t[-1].ceil("D"),
            "largo": 0.01,
            "corto": -0.012,
        },
        index=t,
    )
    _, d["lado"] = simular(d, "estimado")
    assert np.flatnonzero(d.lado).tolist() == [0, 9]
    assert np.allclose(control(d, "lado", 50), 200)


def test_reanudar_con_memoria_guardada_reproduce_el_mismo_diario(barras):
    total, final = entrenar(barras)
    primeras, estado = entrenar(
        barras.loc[barras.timestamp < pd.Timestamp("2020-11-01", tz="UTC")]
    )
    restantes, reanudado = entrenar(barras, json.loads(json.dumps(estado)))
    pd.testing.assert_frame_equal(pd.concat([primeras, restantes]), total)
    assert final == reanudado
    with pytest.raises(ValueError, match="Sin contextos"):
        entrenar(barras, final)
