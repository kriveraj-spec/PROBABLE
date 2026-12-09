import pandas as pd

from herramientas import informe_agente, rango_spy
from herramientas.informe_spy import seccion_spy


def test_observacion_a_informe_y_cierre(tmp_path, monkeypatch):
    ruta = tmp_path / "horas.sqlite"
    ahora = pd.Timestamp("2027-01-05 10:45:10", tz="America/New_York")

    class Reloj:
        @staticmethod
        def now(zona):
            return ahora.tz_convert(zona).to_pydatetime()

    monkeypatch.setattr(rango_spy, "datetime", Reloj)
    p = {
        "desde": ahora.floor("min").isoformat(),
        "hasta": (ahora.floor("min") + pd.Timedelta(hours=1)).isoformat(),
        "contexto": {"volatilidad_relativa": 1.7},
        "accion": "reducir",
        "precio": 100.0,
        "bajo": -0.03,
        "alto": 0.03,
        "base_bajo": -0.04,
        "base_alto": 0.04,
        "precio_bajo": 97,
        "precio_alto": 103,
    }
    q = {
        "desde": p["desde"],
        "retorno": 0.004,
        "modelo_cubre": 1,
        "modelo_score": 0.06,
        "elegida": 0.001,
        "mantener": 0.004,
    }
    rango_spy.guardar([("pronostico", p), ("resultado", q)], ruta)
    assert "primera observación" in seccion_spy(ruta, ahora)
    rango_spy.guardar([("pronostico", p)], ruta, True)
    assert "Vigente" in seccion_spy(ruta, ahora)
    ahora += pd.Timedelta(hours=1)
    b = pd.DataFrame(
        {"open": [110, 100, 102, 103], "close": [100, 100, 100, 100.4]},
        index=pd.date_range(p["desde"], periods=4, freq="15min"),
    )
    rango_spy.guardar(
        [("pronostico", dict(p, accion="salir"))], ruta, True, barras=b, corte=ahora
    )
    monkeypatch.setattr(informe_agente, "DIARIO", ruta)
    monkeypatch.setattr(informe_agente, "SALIDA", tmp_path / "informe.md")
    monkeypatch.setattr(
        informe_agente.decisor, "DECISIONES", tmp_path / "decisiones.jsonl"
    )
    monkeypatch.setattr(informe_agente.pronostico_diario, "leer_diario", list)
    texto = informe_agente.main()
    assert "reducir" in texto and "-25.01 pb" in texto
    assert "Vencida" in seccion_spy(ruta, ahora)
    assert informe_agente.SALIDA.read_text(encoding="utf-8") == texto


def test_rutina_continua_si_falla_la_entrada_horaria_y_la_cuenta(tmp_path, monkeypatch):
    from types import SimpleNamespace

    from herramientas import rutina

    pasos = []

    def modulo(nombre):
        def llamar():
            pasos.append(nombre)
            if nombre == "cuenta_simulada":
                raise ValueError("cuenta de prueba")

        return llamar

    monkeypatch.setattr(rutina, "auditar", lambda base: {})
    monkeypatch.setattr(rutina, "_modulo", modulo)
    monkeypatch.setattr(
        rutina.importlib,
        "import_module",
        lambda nombre: SimpleNamespace(main=modulo("decidir"), todas=modulo("fichas")),
    )
    monkeypatch.setattr(rutina.panel, "generar", lambda registro: "panel")
    monkeypatch.setattr(rutina.panel, "SALIDA", tmp_path / "panel.html")
    monkeypatch.setattr(rutina, "FALLOS", tmp_path / "fallos.log")

    def entrada(*args):
        pasos.append("observar")
        raise FileNotFoundError("barras de prueba")

    monkeypatch.setattr(rango_spy, "actualizar", entrada)
    fallos = rutina.ejecutar(tom=True, barras_spy=tmp_path / "no_existe.parquet")
    assert pasos.index("intradia_vivo") < pasos.index("fichas")
    assert len(fallos) == 2
    assert (
        pasos.index("observar")
        < pasos.index("decidir")
        < pasos.index("cuenta_simulada")
        < pasos.index("informe_agente")
    )
    assert (tmp_path / "panel.html").exists()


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
