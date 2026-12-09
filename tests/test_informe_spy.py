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
    rango_spy.guardar([("pronostico", p), ("resultado", q)], ruta, True)
    monkeypatch.setattr(informe_agente, "DIARIO", ruta)
    monkeypatch.setattr(informe_agente, "SALIDA", tmp_path / "informe.md")
    monkeypatch.setattr(
        informe_agente.decisor, "DECISIONES", tmp_path / "decisiones.jsonl"
    )
    monkeypatch.setattr(informe_agente.pronostico_diario, "leer_diario", list)
    texto = informe_agente.main()
    assert "reducir" in texto and "-30.00 pb" in texto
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
        lambda nombre: SimpleNamespace(main=modulo("decidir")),
    )
    monkeypatch.setattr(rutina.panel, "generar", lambda registro: "panel")
    monkeypatch.setattr(rutina.panel, "SALIDA", tmp_path / "panel.html")
    monkeypatch.setattr(rutina, "FALLOS", tmp_path / "fallos.log")

    def entrada(*args):
        pasos.append("observar")
        raise FileNotFoundError("barras de prueba")

    monkeypatch.setattr(rango_spy, "actualizar", entrada)
    fallos = rutina.ejecutar(tom=True, barras_spy=tmp_path / "no_existe.parquet")
    assert len(fallos) == 2
    assert (
        pasos.index("observar")
        < pasos.index("decidir")
        < pasos.index("cuenta_simulada")
        < pasos.index("informe_agente")
    )
    assert (tmp_path / "panel.html").exists()
