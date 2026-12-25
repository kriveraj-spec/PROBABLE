"""La escuela: PROBABLE conoce todo lo que el proyecto probó y escribió, y aprende sola lo que se suma."""

import json
from datetime import UTC, date, datetime
from pathlib import Path

import pytest

from probable import escuela, mente

AHORA = datetime(2026, 12, 25, 15, 0, tzinfo=UTC)


@pytest.fixture(scope="module")
def s():
    return mente.conocer()


@pytest.fixture(scope="module")
def temas(s):
    return escuela.estudiar(s)


def test_ninguna_prueba_ni_leccion_queda_fuera(s, temas):
    vistas = {p["id"] for t in temas.values() for p in t.pruebas}
    assert {h["id"] for h in s.registro} | {e["id"] for e in s.errores["errores"]} <= vistas
    reglas = {i for t in temas.values() for i, _ in t.lecciones}
    filas = [x.split("|")[1].strip() for x in Path("coordinacion/contexto/lecciones.md").read_text(encoding="utf-8").splitlines()
             if x.startswith("| L") and "|" in x[2:]]
    faltan = {i for i in filas if i[1:].isdigit() or i.startswith("L-")} - reglas
    assert not faltan and "L-TV1" in reglas  # las de nombre con guion eran invisibles hasta el 25-dic


def test_todo_documento_se_lee_salvo_los_que_se_generan():
    leidos = {p.doc for p in escuela.leer()[0]}
    todos = {p.relative_to(escuela.RAIZ).as_posix() for p in escuela.documentos()}
    assert len(todos) > 250 and len(todos - leidos) < 0.03 * len(todos)
    assert not any(Path(d).name in escuela.SE_GENERAN for d in leidos)
    assert escuela.REDES in leidos


def test_cada_conclusion_sale_de_contar(temas):
    for t in temas.values():
        n = sum(len(t.con(r)) for r in ("pasa", "mixto", "parcial", "falla", "no_pasa", "pendiente", "sin resultado escrito"))
        assert n == len(t.pruebas)
        assert str(len(t.pruebas)) in escuela.conclusion(t)
    assert not temas["subastas"].con("pasa")  # LAB-SUB1 la tumbó: no puede seguir contándola como buena
    assert "LAB-E1" in {p["id"] for p in temas["empleo"].con("pasa")}  # solo la guarda el consejo


@pytest.mark.parametrize(("pregunta", "dice"), [
    ("¿qué sabes de la Fed?", "LAB-44"), ("enséñame de fibonacci", "LAB-73"), ("¿qué aprendiste del footprint?", "L-FP1"),
    ("¿qué sabes sobre los traders?", "Regla que me quedó"), ("cuéntame de las subastas", "LAB-SUB1"),
    ("¿qué has aprendido?", "18 temas"), ("todo lo que sabes", "Lo que hoy me sirve")])
def test_da_la_clase(s, pregunta, dice):
    r = mente.responder(s, pregunta, AHORA)
    assert dice in r["respuesta"] and r["evidencia"]


def test_lo_escrito_se_contesta_y_lo_que_no_esta_no_se_inventa(s):
    r = mente.responder(s, "¿por qué se descartó Debian?", AHORA)
    assert "lo leí" in r["respuesta"] and "coordinacion/Diagnostico_Entorno.md" in r["evidencia"]
    assert mente.responder(s, "¿cuál es la receta del ceviche?", AHORA)["confianza"] == "ninguna"
    solo = mente.responder(s, "¿qué dice L-TV1?", AHORA)
    assert "TradingView" in solo["respuesta"] and "Ya probé algo parecido" not in solo["respuesta"]


def test_usa_su_historia_al_objetar(s):
    r = mente.responder(s, "propongo usar el footprint en acciones", AHORA)
    assert "No estoy de acuerdo" in r["respuesta"] and "LAB-FP1" in r["evidencia"] and "L-FP1" in r["evidencia"]
    assert "Mi historia con «Footprint" in r["respuesta"]


def test_aprende_sola_lo_nuevo(tmp_path, s):
    d = tmp_path / "investigacion"
    d.mkdir()
    (d / "LAB1.md").write_text("# Velas\n\nEl martillo no anticipa nada en las sesiones siguientes de prueba.\n", encoding="utf-8")
    est: dict = {}
    assert "todo lo que hay escrito" in escuela.noche(est, s, date(2027, 1, 1), tmp_path)
    assert "nuevo" not in escuela.noche(est, s, date(2027, 1, 2), tmp_path)
    assert escuela.consultar("murciélagos y lechuzas", tmp_path) == []
    (d / "LAB2.md").write_text("# Murciélagos\n\nLos murciélagos y las lechuzas vuelan de noche y no mueven ningún precio.\n",
                               encoding="utf-8")
    assert "Estudié lo nuevo: LAB2." in escuela.noche(est, s, date(2027, 1, 3), tmp_path)
    assert escuela.consultar("murciélagos y lechuzas", tmp_path)[0][1].doc == "investigacion/LAB2.md"
    json.dumps(est)


def test_el_cuaderno_tiene_todos_los_temas(s, temas):
    c = escuela.cuaderno(s)
    assert all(f"## {t.nombre}" in c for t in temas.values()) and "L-RT1" in c


def test_leer_no_da_votos(s):
    """Saber de algo no lo vuelve señal: la escuela no toca pesos ni piezas."""
    from probable import consejo
    antes = consejo.pesos(s.piezas, s.consejo)
    escuela.noche({}, s, date(2027, 1, 1))
    assert consejo.pesos(s.piezas, s.consejo) == antes
