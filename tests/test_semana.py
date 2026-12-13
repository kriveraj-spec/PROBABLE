from datetime import UTC, datetime

from herramientas import paper_intradia as pi
from probable import semana

SES = ["2026-12-09", "2026-12-10", "2026-12-11", "2026-12-14", "2026-12-15", "2026-12-16"]


def _p(fecha, dentro, entrar=False, r=0.001, h=None):
    p = {"fecha": fecha, "entrar": entrar, "costo": 0.0002, "resultado": {"dentro": dentro, "r": r}}
    return {**p, "h": h} if h else p


def test_semana_completa():
    latidos = {"2026-12-14": ["09:35"] * 13 + [f"{h}:05" for h in range(10, 16)], "2026-12-15": ["10:05"]}
    d2 = [_p("2026-12-15", True)] * 45 + [_p("2026-12-15", False, r=-0.01)] * 5 + [_p("2026-12-08", False)]
    libros = {"agente": {"historia": [["2026-12-11", 100], ["2026-12-16", 101]]},
              "aleatorio": {"historia": [["2026-12-11", 100], ["2026-12-16", 99]]}}
    liga = {"moneda": {"apuestas": 10, "acierto_%": 50.0, "sobre_deriva_pb": -1.0, "candidato": False}}
    t = semana.redactar(datetime(2026, 12, 16, 22, tzinfo=UTC), SES, latidos, 13, [], pi.tardia, d2,
                        [_p("2026-12-15", False, h=1)], libros, liga)
    assert "2026-12-14: 7/13" in t and "2026-12-15: 1/13" in t and "2026-12-11" not in t.split("## 2")[0].split("## 1")[1]
    assert "Sesiones con el despertador fallando: 3" in t  # 14: 7 distintas, 15: 1, 16: 0
    assert "A 2 horas: 90 % en 50 (cumple" in t and "A 1 día: 0 % en 1 (muestra chica" in t
    assert "ESPERAR: 50 casos" in t and "moneda: 10 apuestas" in t
    assert "El agente superó al azar" in t and "+2.00 pp" in t


def test_semana_vacia():
    t = semana.redactar(datetime(2026, 12, 13, tzinfo=UTC), SES[:3], {}, 13, [], pi.tardia, [], [], {}, {})
    assert "Aún no hay registro" in t and "Sin apuestas" in t


def test_libros_sin_cambio_quedan_en_su_lugar():
    """Un libro en +0,00 % va entre los positivos y los negativos, no al final (0 no es «sin dato»)."""
    libros = {"gana": {"historia": [["2026-12-08", 100], ["2026-12-11", 101]]},
              "quieto": {"historia": [["2026-12-08", 100], ["2026-12-11", 100]]},
              "pierde": {"historia": [["2026-12-08", 100], ["2026-12-11", 98]]}}
    t = semana.redactar(datetime(2026, 12, 13, tzinfo=UTC), SES[:3], {}, 13, [], pi.tardia, [], [], libros, {})
    assert t.index("gana") < t.index("quieto") < t.index("pierde")
