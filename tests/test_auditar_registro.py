import json
from dataclasses import asdict

import pytest

from herramientas.auditar_registro import base_git, comprobar_historial
from probable.cerebro import REGISTRO, Evidencia, Hipotesis, Registro


def registro():
    return Registro([Hipotesis(x, "prueba", "familia", "fuente", "día", x) for x in ("A", "B")])


def test_orden_final_distinto_del_registro(tmp_path):
    r = registro()
    for i in ("B", "A"):
        for fase in ("diseno", "validacion", "prueba_final"):
            r.registrar(i, fase, Evidencia(0.02, 0.1))
    p = tmp_path / "r.json"
    r.guardar(p)
    nuevo = Registro.cargar(p)
    assert nuevo.hipotesis["B"].estado == "validada"
    assert nuevo.hipotesis["A"].estado == "descartada_prueba_final"


def test_ampliar_y_bloquear_ediciones(tmp_path):
    r = registro()
    p = tmp_path / "r.json"
    r.registrar("A", "diseno", Evidencia(0.4, -0.1))
    r.guardar(p)
    antes = p.read_text()
    r.registrar("B", "diseno", Evidencia(0.01, 0.1))
    r.agregar(Hipotesis("C", "nueva", "f", "i", "d"))
    r.guardar(p)
    assert comprobar_historial(antes, p.read_text()).variantes_totales() == 2
    for operacion in ("borrar", "editar", "reordenar", "eliminar", "renombrar"):
        datos = json.loads(antes)
        if operacion == "borrar":
            datos[0]["fases"].clear()
        elif operacion == "editar":
            datos[0]["fases"]["diseno"]["p"] = 0.01
        elif operacion == "renombrar":
            datos[0]["etiqueta"] = "otra"
        elif operacion == "eliminar":
            datos.pop()
        else:
            datos.reverse()
        with pytest.raises(ValueError):
            comprobar_historial(antes, json.dumps(datos))


@pytest.mark.parametrize(
    "campo,valor",
    [
        ("p", -1),
        ("p", True),
        ("p", float("nan")),
        ("exceso", float("inf")),
        ("potencia", 1.5),
        ("variantes", 0),
        ("umbral", 0.4),
        ("t", [float("nan")]),
    ],
)
def test_evidencia_invalida(campo, valor, tmp_path):
    r = registro()
    r.registrar("A", "diseno", Evidencia(0.01, 0.1))
    p = tmp_path / "r.json"
    r.guardar(p)
    datos = json.loads(p.read_text())
    datos[0]["fases"]["diseno"][campo] = valor
    with pytest.raises(ValueError):
        Registro.desde_json(json.dumps(datos))


def test_claves_duplicadas_y_fases_desconocidas(tmp_path):
    with pytest.raises(ValueError, match="duplicada"):
        Registro.desde_json('[{"id":"X","id":"Y"}]')
    p = tmp_path / "r.json"
    registro().guardar(p)
    with pytest.raises(ValueError, match="desconocida"):
        Registro.desde_json(p.read_text().replace('"fases": {}', '"fases": {"validacoin": {}}'))
    with pytest.raises(ValueError):
        base_git("--help")


def test_rutina_por_defecto_sin_descargas(tmp_path, monkeypatch):
    from herramientas import decidir, informe_agente, revision_mensual, rutina, vigilar_tom
    from probable import panel

    def prohibida():
        pytest.fail("la rutina local no debe descargar datos")

    monkeypatch.setattr(vigilar_tom, "descargar", prohibida)
    # Ninguna prueba de la rutina debe sobrescribir el relevo ni el diario local.
    (tmp_path / "coordinacion").mkdir()
    monkeypatch.setattr(revision_mensual, "RAIZ", tmp_path)
    monkeypatch.setattr(informe_agente, "SALIDA", tmp_path / "informe.md")
    monkeypatch.setattr(decidir, "main", lambda: None)
    monkeypatch.setattr(rutina, "FALLOS", tmp_path / "fallos.log")
    monkeypatch.setattr(panel, "SALIDA", tmp_path / "panel.html")
    assert not rutina.ejecutar()
    assert (tmp_path / "coordinacion" / "Revision_mensual.md").is_file()
    assert "PROBABLE" in panel.SALIDA.read_text(encoding="utf-8")


def test_evidencia_acepta_numeros_de_numpy():
    import numpy as np

    e = Evidencia(np.float64(0.02), np.float32(0.5), variantes=np.int64(3), potencia=np.float64(0.4),
                  t=[np.float64(2.1)])
    assert type(e.p) is float and type(e.variantes) is int and type(e.t[0]) is float
    json.dumps(asdict(e))
    with pytest.raises(ValueError):
        Evidencia(np.float64("nan"), 0.1)
    with pytest.raises(ValueError):
        Evidencia("0.01", 0.1)


# Juzgadas sin una p de ganancia que se pueda anotar: su veredicto está en el archivo de resultados.
SIN_P_DE_GANANCIA = {"LAB-T8", "LAB-EX1", "LAB-CAL1", "LAB-VL1", "LAB-VL2"}


def test_una_prueba_que_no_paso_tiene_su_resultado_en_el_registro():
    # Sin fases el cerebro la muestra como «seguir investigando» aunque ya se haya descartado.
    errores = json.loads((REGISTRO.parent / "contexto" / "errores.json").read_text(encoding="utf-8"))
    no_pasaron = {e["id"] for e in errores["errores"] if e["resultado"] in ("falla", "no_pasa")}
    vacias = {h.id for h in Registro.cargar().hipotesis.values() if not h.fases}
    assert sorted((vacias & no_pasaron) - SIN_P_DE_GANANCIA) == []
