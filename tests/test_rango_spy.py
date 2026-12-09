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
    guardar(reproducir(barras(), pd.Timestamp("2020-01-16 16:00", tz="America/New_York")), db, True)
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
    alternativas = [np.mean([d.loc[i, a] for i, a in enumerate(p)]) for p in permutations(d.accion)]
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
        / np.median([p["contexto"]["volatilidad_estimada_hora"] for p in obs[:-1][-20:]])
    )
    assert c["retorno_ultima_hora"] == pytest.approx(
        b.at[t - pd.Timedelta(minutes=15), "close"] / b.at[t - pd.Timedelta(minutes=75), "close"]
        - 1
    )
    b.loc[t:, "close"] *= 1.25
    assert list(reproducir(b, t))[-1][1] == obs[-1]
