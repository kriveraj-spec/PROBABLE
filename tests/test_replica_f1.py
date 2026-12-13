"""Pruebas de reproducción, integridad de evidencia y consulta histórica de solo lectura."""

import json
import sqlite3
from contextlib import closing

import numpy as np
import pandas as pd
import pytest

from herramientas import replica_f1 as replica
from herramientas.auditar_lab1 import RAIZ, guardar
from herramientas.consultar_f1 import consultar
from probable.diario_experimentos import huella
from probable.memoria_f1 import calendario, memoria


def muestra():
    dias = list(calendario())[:45]
    return pd.DataFrame({"fallos": [4, 2, 2, 9, 0] * 9, "ventanas": 18}, index=pd.to_datetime(dias))


def test_autocritica_sin_informacion_posterior_y_reinicio(tmp_path):
    d = muestra()
    sesion = d.index[30].date().isoformat()
    ruta = tmp_path / "diario.sqlite"
    with memoria(ruta, "DIA", "modelo") as m:
        with pytest.raises(ValueError, match="registrado"):
            m.explicar(sesion)
        replica.reproducir(d.iloc[:30], m)
        m.abrir(sesion)
        previa = m.explicar(sesion)
        assert previa["sesiones_revisadas"] == 20 and previa["direccion"] == "sin señal"
        assert not m.explicar("2018-01-02")["delta_brier_previo"]
        panel = replica.fiabilidad.retrospectiva(d.fallos / d.ventanas).iloc[10:30]
        for modelo, delta in previa["delta_brier_previo"].items():
            assert delta == pytest.approx((panel.brier_reciente - panel["brier_" + modelo]).mean())
    with memoria(ruta, "DIA", "modelo") as m:
        d.iloc[30:, 0] = 18
        completo = replica.reproducir(d, m)
        assert m.explicar(sesion) == previa
        pd.testing.assert_frame_equal(completo, replica.reproducir(d, m))
        assert m.db.execute("SELECT count(*) FROM cierres").fetchone() == (45,)
        for invalido in (d.iloc[::-1], pd.concat([d, d.iloc[-1:]])):
            with pytest.raises(ValueError, match="orden"):
                replica.reproducir(invalido, m)
        with pytest.raises(ValueError, match="Calendario"):
            replica.evaluar(d, m)


def test_consulta_elige_version_y_no_crea_diario(tmp_path):
    ruta, informe = tmp_path / "con espacio.sqlite", tmp_path / "informe.json"
    resultado = {"activos": {"DIA": {"version": "modelo"}}}
    dia = "2018-01-03"
    with memoria(tmp_path / "origen.sqlite", "DIA", "modelo") as m:
        replica.reproducir(muestra().iloc[:2], m)
        resultado["activos"]["DIA"]["sha_diario"] = m.huella_diario()
    guardar(informe, {"sha_resultado": huella(resultado), "resultado": resultado})
    with pytest.raises(sqlite3.OperationalError):
        consultar(ruta, informe, "DIA", dia)
    assert not ruta.exists()
    with memoria(ruta, "DIA", "modelo") as m:
        replica.reproducir(muestra().iloc[:2], m)
    texto = consultar(ruta, informe, "DIA", dia)
    assert "09:30 Lima" in texto and "calentamiento" in texto and "Sin señal" in texto
    with pytest.raises(ValueError, match="registrado"):
        consultar(ruta, informe, "DIA", "2018-01-04")
    with pytest.raises(ValueError, match="íntegra"):
        consultar(ruta, informe, "CPER", dia)
    otro = tmp_path / "otro.sqlite"
    with memoria(otro, "DIA", "modelo") as m:
        replica.reproducir(muestra().iloc[:2].assign(fallos=0), m)
    with pytest.raises(ValueError, match="no corresponde"):
        consultar(otro, informe, "DIA", dia)
    informe.write_text(
        informe.read_text(encoding="utf-8").replace("modelo", "otro"), encoding="utf-8"
    )
    with pytest.raises(ValueError, match="huella"):
        consultar(ruta, informe, "DIA", dia)
    with closing(sqlite3.connect(ruta)) as db:
        assert db.execute("SELECT count(*) FROM aperturas").fetchone() == (2,)


def test_carpeta_vacia_deja_fallo_y_no_inventa_resultados(tmp_path):
    with pytest.raises(ValueError, match="íntegra"):
        replica.ejecutar(tmp_path, tmp_path)
    with closing(sqlite3.connect(tmp_path / "auditoria.sqlite")) as db:
        fases = db.execute("SELECT fase FROM eventos ORDER BY n").fetchall()
        assert fases == [("inicio",), ("protocolo",), ("fallo",)]


def test_evidencia_publicada_conserva_denominador_y_negativos():
    def leer(nombre):
        return json.loads((RAIZ / "coordinacion" / nombre).read_text(encoding="utf-8"))

    original, nueva = leer("F2_16.json"), leer("F1_16.json")
    controles = nueva["protocolo"]["control"]
    assert controles == original["protocolo"]["control"]
    assert sorted(controles) == sorted(replica.sip.UNIVERSO) and len(controles) == 16
    r = nueva["resultado"]
    assert nueva["sha_resultado"] == huella(r)
    assert len(r["activos"]) == 8
    assert set(r["activos"]) == {a for a, c in controles.items() if c["estado"] == "íntegro"}
    assert original["resultado"]["escenarios"] == leer("F2.json")["resultado"]["escenarios"]
    assert r["sensibilidad"]["F2"]["conclusion"] == "descartar F2"
    assert r["sensibilidad"]["F3"]["conclusion"] == "descartar F3"
    for activo, datos in r["activos"].items():
        assert datos["ventanas"] == 18036 and datos["total"]["sesiones"] == 1008
        assert datos["contrastes_f1"] == original["resultado"]["activos"][activo]["contrastes_f1"]
        for v in datos["contrastes_f1"].values():
            assert v["ajuste_universo"] == min(1, v["holm"] * 16)
        assert datos["total"]["empates_recuperados"] == int(activo == "XLF")
        assert ("requiere" in datos["dictamen"]) == (activo == "GLD")
        for modelo, brier in datos["total"]["brier"].items():
            grupos = datos["anios"].values()
            promedio = np.average(
                [g["brier"][modelo] for g in grupos], weights=[g["sesiones"] for g in grupos]
            )
            assert promedio == pytest.approx(brier)
