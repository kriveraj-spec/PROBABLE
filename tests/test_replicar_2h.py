import json
import subprocess

import numpy as np
import pandas as pd
import pytest

from herramientas.compartir_replica import _enviar, compartir
from herramientas.replicar_2h import evaluar, guardar, revisar_esperas
from probable.selector_cartera_2h import aplicar, seleccionar


def test_es_una_decision_previa_y_puede_volver_al_efectivo():
    t = pd.date_range("2018-01-01", periods=300, freq="B", tz="UTC")
    diario = pd.DataFrame({"a": 0.001, "b": -0.001}, index=t)
    diario.loc[t[126] :, "a"] = -0.01
    d = seleccionar(diario, diario.ne(0))
    assert d.elegida.iloc[:126].eq("efectivo").all()
    assert d.elegida.iloc[126] == "a"
    assert aplicar(d, diario).iloc[126] == -0.01
    assert d.elegida.iloc[-1] == "efectivo"
    alterado = diario.copy()
    alterado.loc[t[126] :] = 1.0
    pd.testing.assert_frame_equal(
        d.iloc[:127], seleccionar(alterado, alterado.ne(0)).iloc[:127]
    )


def test_un_dia_excepcional_y_pocas_entradas_no_bastan():
    t = pd.date_range("2018-01-01", periods=130, freq="B", tz="UTC")
    d = pd.DataFrame({"aislado": 0.0, "escaso": 0.0}, index=t)
    d.iloc[30, 0] = 0.5
    d.iloc[20:31, 1] = 0.01
    activas = d.ne(0)
    activas["aislado"] = True
    assert seleccionar(d, activas).elegida.eq("efectivo").all()
    with pytest.raises(ValueError):
        seleccionar(d, activas.iloc[:-1])


def test_carteras_en_16_activos_no_multiplican_capital_y_relevo_es_idempotente(
    tmp_path,
):
    t = pd.date_range(
        "2018-01-02 15:00", periods=140, freq="B", tz="UTC", name="decision"
    )
    calendario = t + pd.Timedelta("6h")
    planes = []
    for i in range(16):
        planes.append(
            pd.DataFrame(
                {
                    "activo": f"ACTIVO{i}",
                    "cierre_sesion": calendario,
                    "lado_final": 1,
                    "margen": 0.001 + i / 10000,
                    "salida": t + pd.Timedelta("135min"),
                    "neto": 0.001,
                    "doble": 0.0001,
                },
                index=t,
            )
        )
    resultados, efecto, diario = evaluar(
        {"individual": planes, "compartida": planes[::-1]}, calendario
    )
    assert efecto["delta_pb"] == 0
    assert np.isclose(resultados[0]["neto_pb"], 10.0)
    assert resultados[0]["operaciones"] == 140
    assert diario.operaciones_selector.sum() == 14
    informe = {
        "carteras": resultados,
        "transferencia": efecto,
        "faltan": [],
        "sesiones": 140,
        "barras": {"A": "abc"},
        "motivos_selector": {},
        "esperas": revisar_esperas(diario),
    }
    args = (informe, diario, tmp_path / "local", tmp_path / "relevo")
    destino = guardar(*args)
    assert guardar(*args) == destino
    assert sorted(p.name for p in destino.iterdir()) == [
        "resultados.json",
        "resumen.md",
    ]
    assert json.loads((destino / "resultados.json").read_text())["sesiones"] == 140
    diario.iloc[0, 0] = "otra"
    with pytest.raises(ValueError, match="difiere"):
        guardar(*args)


def test_publicacion_solo_agregados_sin_tocar_indice_y_reintento(tmp_path):
    origen = tmp_path / "simulado.git"
    local = tmp_path / "local"

    def git(*args):
        return subprocess.check_output(
            ["git", "-C", str(local), *args], text=True
        ).strip()

    subprocess.run(["git", "init", "--bare", "-q", str(origen)], check=True)
    subprocess.run(["git", "init", "-q", str(local)], check=True)
    git("config", "user.email", "test@example.invalid")
    git("config", "user.name", "Test")
    git("remote", "add", "origin", str(origen))
    (local / "diario.csv").write_text("privado")
    git("add", "diario.csv")
    with pytest.raises(ValueError, match="origen"):
        compartir(local, "prueba", "resumen", "{}")
    for _ in range(2):
        rama = _enviar(local, str(origen), "prueba", "resumen", "{}")
    assert git("status", "--porcelain") == "A  diario.csv"
    assert git(
        "--git-dir", str(origen), "ls-tree", "--name-only", rama
    ).splitlines() == ["resultados.json", "resumen.md"]
    with pytest.raises(ValueError, match="diferente"):
        _enviar(local, str(origen), "prueba", "distinto", "{}")


def test_esperas_sin_doble_conteo_ni_calentamiento():
    d = pd.DataFrame(
        {
            "elegida": ["efectivo"] * 5 + ["a"],
            "motivo": ["calentamiento"]
            + ["pocas_sesiones_activas"] * 4
            + ["puntuacion_positiva"],
            "neto_selector": 0,
            "neto_efectivo": 0,
            "neto_a": [0, -1, 1, -1, 0, 1],
            "neto_b": [1, 0, 0, 1, 0, 1],
        }
    )
    assert revisar_esperas(d) == {
        "total": 4,
        "solo_perdidas": 1,
        "solo_ganancias": 1,
        "mixtas": 1,
        "sin_cambio": 1,
    }


def test_cobertura_cuenta_fechas_sin_inventar_velas():
    from herramientas.replicar_2h import revisar_cobertura

    horas = pd.date_range("2020-11-27 14:30", periods=14, freq="15min", tz="UTC")
    barras = pd.DataFrame({"timestamp": horas})
    assert revisar_cobertura(barras, horas) is None
    assert revisar_cobertura(barras.drop(index=[2, 8]), horas) == {
        "velas_ausentes": 2,
        "sesiones_afectadas": 1,
    }


def test_reintentar_sin_identidad_ni_diario(tmp_path, monkeypatch):
    import hashlib
    import os

    from herramientas import compartir_replica as envio
    from herramientas.informe_replica import serializar, texto

    for persona in ("AUTHOR", "COMMITTER"):
        for campo in ("NAME", "EMAIL"):
            monkeypatch.delenv(f"GIT_{persona}_{campo}", raising=False)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    origen = tmp_path / "destino.git"
    local = tmp_path / "local"
    subprocess.run(["git", "init", "--bare", "-q", str(origen)], check=True)
    subprocess.run(["git", "init", "-q", str(local)], check=True)
    envio._git(local, "config", "user.useConfigOnly", "true")
    arbol = envio._git(local, "mktree", contenido="")
    with pytest.raises(RuntimeError, match="commit-tree.*128"):
        envio._git(local, "commit-tree", arbol, "-m", "prueba")

    informe = {
        "protocolo": 1,
        "carteras": [],
        "transferencia": None,
        "faltan": [],
        "sesiones": 1008,
        "barras": {"SPY": "abc"},
        "motivos_selector": {},
        "esperas": dict.fromkeys(
            ["total", "solo_perdidas", "solo_ganancias", "mixtas", "sin_cambio"], 0
        ),
    }
    contenido = serializar(informe)
    identificador = hashlib.sha256(contenido.encode()).hexdigest()[:16]
    carpeta = local / "coordinacion" / "replicas_2h" / identificador
    carpeta.mkdir(parents=True)
    archivo = carpeta / "resultados.json"
    archivo.write_text(contenido, encoding="utf-8")
    (carpeta / "resumen.md").write_text("texto ajeno")
    monkeypatch.setattr(
        envio,
        "compartir",
        lambda raiz, clave, md, datos: envio._enviar(
            raiz, str(origen), clave, md, datos
        ),
    )
    envio.publicar_guardado(local, carpeta)
    envio.publicar_guardado(local, carpeta)
    ref = f"replicas-2h/{identificador}"
    assert envio._git(origen, "show", f"{ref}:resumen.md") == texto(informe).strip()
    assert (
        envio._git(origen, "log", "-1", "--format=%ae", ref)
        == "replicas@probable.invalid"
    )
    assert envio._identidad(local)
    archivo.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="no coincide"):
        envio.publicar_guardado(local, carpeta)
