"""La parte nocturna de la memoria larga: aguanta que las fuentes fallen y reta lo que confirma."""

from dataclasses import asdict

from herramientas import experimentador as he
from probable import experimentador as ex

E = ex.Espec("empleo", "DIA", 0, 1, "vs_TLT", "tend_arriba")
FILA = {"id": E.id, "espec": asdict(E), "descripcion": E.describir(), "diseno": {"p": 0.001},
        "verificacion": {"p": 0.03, "media_pb": 20.0, "n": 30, "prueba": 1}, "veredicto": "prometedora"}


def _estado():
    return {"larga": {"pruebas": 0, "rechazos": [], "ideas": {}}}


def test_si_la_fuente_falla_la_idea_queda_pendiente(tmp_path, capsys):
    def caida(_):
        raise OSError("sin red")
    est = _estado()
    assert he.juzgar_largo([FILA], est, None, tmp_path, 1, caida) == []
    assert est["larga"]["ideas"] == {} and "se reintenta" in capsys.readouterr().out


def test_no_baja_nada_si_no_hay_ideas_nuevas(tmp_path):
    def no_llamar(_):
        raise AssertionError("no debía bajar datos")
    est = _estado()
    assert he.ml.pendientes([FILA])
    est["larga"]["ideas"][E.id] = {"veredicto": "se cae"}
    assert he.juzgar_largo([FILA], est, None, tmp_path, 1, no_llamar) == []


def test_reta_solo_lo_confirmado(monkeypatch):
    vistos = []

    def atacar(s, viejo, real):
        vistos.append(s.id)
        return {"nombre": s.nombre, "resistencia": 2, "ataques": {k: {"aguanta": False} for k in he.rt.ATAQUES}}
    monkeypatch.setattr(he.rt, "atacar", atacar)
    ideas = {E.id: {"veredicto": "confirmada"}, "X-otra": {"veredicto": "se cae"}}
    he.retar([FILA, {**FILA, "id": "X-otra"}], ideas, [E.id, "X-otra"], None, None)
    assert len(vistos) == 1 and ideas[E.id]["resistencia"] == 2 and "resistencia" not in ideas["X-otra"]
