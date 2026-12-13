# Integrado como laboratorio (13-dic-2026): no se trajeron los enganches del PR #72 a `informe_agente` y `rutina`
# (cambiarían el vivo), así que sus dos pruebas de esa conexión quedaron fuera junto con el enganche.
import pandas as pd

from herramientas import rango_spy


def test_limites_temporales_y_barra_faltante(tmp_path, monkeypatch):
    import json
    import sqlite3

    inicio = pd.Timestamp("2027-01-05 15:45Z")
    ahora = inicio

    class Reloj:
        @staticmethod
        def now(zona):
            return ahora.to_pydatetime()

    monkeypatch.setattr(rango_spy, "datetime", Reloj)
    p = {
        "desde": inicio.isoformat(),
        "hasta": (inicio + 4 * rango_spy.PASO).isoformat(),
        "precio": 100.0,
        "accion": "esperar",
    }
    db = tmp_path / "observacion.db"
    b = pd.DataFrame(
        {"open": [100] * 4, "close": [100, 102, 103, 105]},
        index=pd.date_range(inicio, periods=4, freq="15min"),
    )
    for offset in (-1, 61):
        ahora = inicio + pd.Timedelta(seconds=offset)
        rango_spy.guardar([("pronostico", p)], db, True)
    with sqlite3.connect(db) as con:
        assert not con.execute("SELECT * FROM diario").fetchall()
    ahora = inicio + pd.Timedelta(seconds=60)
    rango_spy.guardar([("pronostico", p)], db, True, barras=b, corte=ahora)
    ahora = inicio + pd.Timedelta(hours=1)
    rango_spy.guardar([], db, True, barras=b.drop(b.index[2]), corte=ahora)
    with sqlite3.connect(db) as con:
        assert con.execute("SELECT count(*) FROM diario").fetchone()[0] == 1
    rango_spy.guardar([], db, True, barras=b, corte=ahora)
    b.iloc[-1, 1] = 150
    rango_spy.guardar([], db, True, barras=b, corte=ahora)
    with sqlite3.connect(db) as con:
        rows = con.execute("SELECT datos FROM diario WHERE tipo='resultado'").fetchall()
    assert len(rows) == 1 and round(json.loads(rows[0][0])["retorno"], 6) == 0.05
