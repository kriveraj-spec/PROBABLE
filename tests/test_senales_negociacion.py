import numpy as np
import pandas as pd
import pytest

from herramientas.senales_negociacion import (
    VARIANTES,
    cambios,
    con_memoria,
    nuevas_senales,
)
from probable.g01 import DURACION


def test_vwap_y_conteo_previos_sin_vela_abierta():
    t = pd.bdate_range("2018-01-01", periods=22, tz="UTC").rename("decision")
    p = pd.DataFrame({"tarde": 0, "riesgo": 0.01, "impulso": 1.0}, index=t)
    b = pd.DataFrame(
        {
            "timestamp": (t - 2 * DURACION).append(t - DURACION),
            "vwap": 100.0,
            "volume": 1.0,
            "trade_count": 10.0,
            "close": 102.0,
        }
    )
    b.loc[b.timestamp == t[-1] - DURACION, ["vwap", "volume", "trade_count"]] = [102, 3, 30]
    q = nuevas_senales(p, b)
    assert q.intensidad.iloc[-1] == pytest.approx(np.log(2))
    assert q.distancia_vwap.iloc[-1] == pytest.approx((102 / 101.5 - 1) / 0.01)
    assert q.intensidad.iloc[:20].isna().all()
    abierto = b.iloc[-1:].assign(timestamp=t[-1], close=9999.0, trade_count=10000.0)
    pd.testing.assert_frame_equal(q, nuevas_senales(p, pd.concat([b, abierto])))
    hueco = b[b.timestamp != t[-1] - 2 * DURACION]
    assert pd.isna(nuevas_senales(p, hueco).distancia_vwap.iloc[-1])


def test_cambio_de_activo_y_abstencion():
    t = pd.date_range("2020-01-02", periods=2, tz="UTC", name="decision")
    a = pd.DataFrame(
        {"activo": "SPY", "lado": ["esperar", "corto"], "neto_ejecutado": [0.0, -0.01]}, index=t
    )
    b = a.assign(activo="QQQ", neto_ejecutado=[0.0, 0.02])
    d = cambios(pd.concat([a.assign(variante="base"), b.assign(variante="vwap")]))
    v = d.loc[d.variante == "vwap"]
    assert v.cambio.tolist() == [False, True]
    assert v.delta.tolist() == pytest.approx([0.0, 0.03])


def test_memoria_usa_solo_cambios_previos_vencidos():
    t = pd.bdate_range("2018-12-03", periods=24, tz="UTC", name="decision")
    a = pd.DataFrame(
        {
            "activo": "SPY",
            "lado": "esperar",
            "neto_ejecutado": 0.0,
            "salida": t + pd.Timedelta("2h15min"),
        },
        index=t,
    )
    datos = []
    for nombre in VARIANTES:
        v = a.assign(variante=nombre)
        if nombre == "vwap":
            v["lado"] = "corto"
            v["neto_ejecutado"] = np.where(t.year == 2018, 0.01, -0.08)
        datos.append(v)
    d = cambios(pd.concat(datos))
    m = con_memoria(d)
    assert m.loc["2018", "modelo_elegido"].eq("base").all()
    assert m.loc["2019", "modelo_elegido"].eq("vwap").all()
    d.loc[(d.index.year == 2018) & (d.variante == "vwap"), "salida"] = t[-1] + pd.Timedelta("1h")
    assert con_memoria(d).modelo_elegido.eq("base").all()


def test_control_reasigna_ordenes_con_universo_compatible():
    from herramientas.direccion_dos_horas import flujos
    from herramientas.senales_negociacion import control_frecuencia

    t = pd.date_range("2020-05-04", periods=3, tz="UTC", name="decision")
    mercado = pd.DataFrame(
        {
            "activo": ["A", "B", "A", "B", "A"],
            "bruto": [0.01, 0.10, 0.02, -0.06, 0.20],
            "tarde": 0.0,
        },
        index=t.take([0, 0, 1, 1, 2]),
    )
    d = pd.DataFrame(
        {
            "activo": ["B", "A", "A"],
            "lado": ["corto", "largo", "largo"],
            "neto_ejecutado": [flujos(0.10)[1], flujos(0.02)[0], flujos(0.20)[0]],
        },
        index=t,
    )
    a = control_frecuencia(d, mercado, replicas=10000)
    otro = flujos(0.01)[0] + flujos(-0.06)[1] + flujos(0.20)[0]
    esperada = (d.neto_ejecutado.sum() + otro) / 2 * 10000 / 3
    assert a["azar_pb_turno"] == pytest.approx(esperada, abs=8.0)
    assert a["p_control"] == 1.0
    assert a == control_frecuencia(d, mercado, replicas=10000)


def test_zip_aplica_mismo_corte(tmp_path):
    from zipfile import ZipFile

    from herramientas.entrenar_entradas import leer_bloques

    f = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(["2021-01-04", "2022-01-03"], utc=True),
            "symbol": "QQQ",
            "open": 4.0,
            "close": 4.0,
            "low": 3.0,
            "high": 5.0,
            "volume": 1.0,
            "vwap": 4.0,
            "trade_count": 1,
        }
    )
    ruta = tmp_path / "qqq.parquet"
    f.to_parquet(ruta)
    paquete = tmp_path / "datos.zip"
    with ZipFile(paquete, "w") as z:
        z.write(ruta, "datos/qqq.parquet")
    (a,) = leer_bloques([paquete], ("vwap", "trade_count"))
    (b,) = leer_bloques([ruta], ("vwap", "trade_count"))
    assert a[0] == b[0] == "QQQ" and len(a[1]) == 1
    pd.testing.assert_frame_equal(a[1], b[1])
