import sqlite3

import numpy as np
import pandas as pd
import pytest

from herramientas.rango_spy import guardar, reproducir


def barras():
    idx = pd.date_range("2020-01-02", "2020-01-17", freq="15min", tz="America/New_York")
    a = pd.Series(100 + np.sin(np.arange(len(idx)) * 0.6), index=idx)
    return pd.DataFrame({"open": a + 0.02, "close": a})


def test_ventana_sin_futuro_y_costes(tmp_path):
    b = barras()
    corte = pd.Timestamp("2020-01-16 10:45", tz="America/New_York")
    db = tmp_path / "d.sqlite"
    a = list(reproducir(b, corte))
    assert a[-1][0] == "pronostico" and a[-1][1]["n"] >= 20
    guardar(a, db)
    despues = list(reproducir(b, corte + pd.Timedelta(hours=1)))
    assert despues[: len(a)] == a
    res = despues[len(a)][1]
    assert res["reducir"] == pytest.approx((res["mantener"] + res["salir"]) / 2)
    precio = a[-1][1]["precio"]
    esperado = b.at[corte, "open"] * 0.9995 / precio - 1 - (1 + res["retorno"]) * 0.0005
    assert res["salir"] == pytest.approx(esperado)
    guardar(despues, db)
    guardar(despues, db)
    with sqlite3.connect(db) as c:
        assert c.execute("SELECT count(*) FROM diario").fetchone()[0] == len(despues)
    a[-1][1]["precio"] += 1
    with pytest.raises(ValueError):
        guardar(a, db)


def test_observacion_rechaza_avisos_retroactivos(tmp_path):
    db = tmp_path / "d.sqlite"
    guardar(
        reproducir(barras(), pd.Timestamp("2020-01-16 16:00", tz="America/New_York")),
        db,
        True,
    )
    with sqlite3.connect(db) as c:
        assert c.execute("SELECT count(*) FROM diario").fetchone()[0] == 0


def test_control_de_igual_frecuencia():
    from itertools import permutations

    from herramientas.rango_spy import comparar_decisiones

    d = pd.DataFrame(
        {
            "accion": ["mantener", "salir", "mantener"],
            "mantener": [-0.01, 0.01, 0.03],
            "reducir": [-0.006, 0.004, 0.014],
            "salir": [-0.002, -0.002, -0.002],
            "elegida": [-0.01, -0.002, 0.03],
        }
    )
    tabla, delta = comparar_decisiones(d)
    alternativas = [
        np.mean([d.loc[i, a] for i, a in enumerate(p)]) for p in permutations(d.accion)
    ]
    assert delta == pytest.approx((d.elegida.mean() - np.mean(alternativas)) * 10000)
    assert tabla.loc["reducir", "horas"] == 0
    assert pd.isna(tabla.loc["reducir", "delta_vs_mantener_pb"])


def test_contexto_usa_solo_sesiones_previas_y_velas_cerradas():
    b = barras()
    t = pd.Timestamp("2020-01-16 10:45", tz="America/New_York")
    obs = [
        p
        for tipo, p in reproducir(b, t)
        if tipo == "pronostico" and p["contexto"]["hora_ny"] == "10:45"
    ]
    c = obs[-1]["contexto"]
    assert obs[4]["contexto"]["volatilidad_relativa"] is None
    assert c["volatilidad_relativa"] == pytest.approx(
        c["volatilidad_estimada_hora"]
        / np.median(
            [p["contexto"]["volatilidad_estimada_hora"] for p in obs[:-1][-20:]]
        )
    )
    assert c["retorno_ultima_hora"] == pytest.approx(
        b.at[t - pd.Timedelta(minutes=15), "close"]
        / b.at[t - pd.Timedelta(minutes=75), "close"]
        - 1
    )
    b.loc[t:, "close"] *= 1.25
    assert list(reproducir(b, t))[-1][1] == obs[-1]


def test_estres_mismas_ventanas_y_costos():
    from herramientas.estres_spy import escenarios

    b = barras()
    d = escenarios(b, pd.Timestamp("2020-01-16 16:00", tz="America/New_York"))
    assert d.groupby("desde").size().eq(6).all()
    assert d.groupby("desde").accion.nunique().eq(1).all()
    costos = d.pivot(
        index=["desde", "demora_min", "accion"],
        columns="coste_pb_lado",
        values="delta_pb",
    )
    assert (costos[10] <= costos[5]).all()
    assert (costos[10] < costos[5]).any()


def test_tendencia_no_multiplica_las_horas_ni_cuenta_empates_como_aciertos():
    from herramientas.estres_spy import tendencia

    d = pd.DataFrame(
        {
            "desde": [1, 1, 2, 3, 4],
            "retorno_previo": [1, 1, -1, 0, 1],
            "retorno_real": [1, 1, -1, 1, 0],
        }
    )
    assert tendencia(d) == {
        "horas": 3,
        "sin_senal": 1,
        "cierres_planos": 1,
        "aciertos_continuacion": 2,
        "aciertos_siempre_sube": 1,
    }


@pytest.mark.parametrize(
    ("fecha", "cierre_ny"), [("2020-11-27", "13:00"), ("2020-03-09", "16:00")]
)
def test_calendario_horario_respeta_cierre_reducido_y_cambio_de_hora(fecha, cierre_ny):
    desde = pd.Timestamp(fecha + " 09:30", tz="America/New_York")
    limite = pd.Timestamp(fecha + " " + cierre_ny, tz="America/New_York")
    t = pd.date_range(desde, periods=30, freq="15min").tz_convert("UTC")
    precios = 100 + np.sin(np.arange(len(t)))
    b = pd.DataFrame({"open": precios, "close": precios}, index=t)
    ventanas = [
        p
        for tipo, p in reproducir(b, desde + pd.Timedelta(hours=8))
        if tipo == "pronostico"
    ]
    assert len(ventanas) == (2 if cierre_ny == "13:00" else 5)
    assert pd.Timestamp(ventanas[0]["desde"]) == desde + pd.Timedelta(minutes=75)
    assert all(pd.Timestamp(p["hasta"]) <= limite for p in ventanas)


def test_apertura_cierre_arrastra_solo_el_ultimo_cierre_real():
    from herramientas.estres_spy import apertura_y_cierre

    corte = pd.Timestamp("2020-01-08 16:00", tz="America/New_York")
    t = pd.to_datetime(
        [
            "2020-01-03 15:45",
            "2020-01-06 09:45",
            "2020-01-06 15:15",
            "2020-01-06 15:45",
            "2020-01-08 09:45",
            "2020-01-08 15:15",
            "2020-01-08 15:45",
        ]
    ).tz_localize("America/New_York")
    b = pd.DataFrame({"close": [100, 102, 98, 99, 101, 100, 101]}, index=t)
    d = apertura_y_cierre(b, corte)
    assert len(d) == 1
    assert d.iloc[0].retorno_previo == pytest.approx(0.02)
    assert d.iloc[0].retorno_real == pytest.approx(99 / 98 - 1)


def test_cola_compara_a_igual_reduccion_media():
    from herramientas.estres_spy import riesgo_y_costo

    muestra = pd.DataFrame(
        {
            "demora_min": [15, 15, 0],
            "coste_pb_lado": [5, 5, 5],
            "accion": ["salir", "mantener", "salir"],
            "retorno_real": [-0.01, 0.01, -0.2],
            "delta_pb": [80, 0, 900],
            "delta_salida_pb": [80, -120, 900],
        }
    )
    tabla = riesgo_y_costo(muestra)
    assert tabla.loc["regla", "media_peor_5pct_pb"] == -20
    assert tabla.loc["reduccion_constante", "media_peor_5pct_pb"] == -60
    assert tabla.loc["mantener", "media_pb"] == 0
