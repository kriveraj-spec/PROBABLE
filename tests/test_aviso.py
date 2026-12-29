"""El aviso «este sí» (investigacion/AVISO_ESTE_SI.md): solo sale si cumple todo, y con un día o más de anticipación."""

import copy
from datetime import datetime

import pytest

from probable import aviso as av
from probable import consejo as co

BUENA = {"id": "x", "nombre": "señal de prueba", "papel": "direccion", "lab": "LAB-X", "paso": True, "grupo": "x", "dudas": [],
         "evidencia": {"media_pb": 60, "error_pb": 6, "n": 120}, "aviso": {"aciertos": 84, "n": 120, "peor_pb": 400},
         "regla": {"evento": "fomc", "entra": -1, "sale": 0, "patas": {"SPY": 1}}}
VOZ = {"pieza": "x", "clave": "x@2027-01-27", "entrada": "2027-01-26", "salida": "2027-01-27", "hora_entra": "14:00", "hora_sale": "13:45"}
VIVO = [{"tipo": "calificada", "pieza": "x", "neto_pb": v} for v in [80, 60, -30, 70, 50] * 4]


def salen(p=BUENA, vivo=VIVO, ahora=datetime(2027, 1, 25, 9, tzinfo=co.NY), ya=()):
    return av.avisos([p], co.pesos([p], vivo), vivo, [VOZ], ahora, set(ya))


def test_avisa_si_cumple_todo_y_dice_lo_necesario():
    [a] = salen()
    f = av.frase(a)
    assert a["acierto"] == round(100 / 140, 3) and a["gana_pb"] == pytest.approx(46 - 14)
    assert all(x in f for x in ("SPY", "2027-01-26", "2027-01-27", "71 %", "140 veces", "US$0.32", "US$4.00", "No es seguro"))


def test_no_repite_ni_avisa_tarde():
    assert not salen(ya=["x@2027-01-27"])
    assert not salen(ahora=datetime(2027, 1, 25, 14, 1, tzinfo=co.NY))


@pytest.mark.parametrize("ruta, valor", [
    (("paso",), False), (("dudas",), ["algo"]), (("evidencia", "error_pb"), 40), (("evidencia", "n"), 10), (("evidencia", "media_pb"), 13),
    (("aviso", "aciertos"), 60), (("aviso", "peor_pb"), 1500), (("aviso",), None), (("regla", "patas"), {"SPY": 1, "TLT": -1}),
    (("regla", "patas"), {c: 0.2 for c in "ABCDE"}), (("regla", "sentido"), "contra_mes")])
def test_una_sola_falta_lo_calla(ruta, valor):
    p = copy.deepcopy(BUENA)
    d = p
    for k in ruta[:-1]:
        d = d[k]
    d[ruta[-1]] = valor
    assert not salen(p)


def test_exige_haber_aguantado_en_vivo():
    assert not salen(vivo=VIVO[:19])
    assert not salen(vivo=[{**r, "neto_pb": -r["neto_pb"]} for r in VIVO])
    assert not salen(vivo=[{**r, "neto_pb": v} for r, v in zip(VIVO, [300, -260] * 10, strict=True)])


def test_el_peor_caso_incluye_lo_vivido():
    largo = VIVO * 50
    assert salen(vivo=[*largo, {**VIVO[0], "neto_pb": -700}])[0]["peor_pb"] == 700
    assert not salen(vivo=[*largo, {**VIVO[0], "neto_pb": -2000}])


def test_hoy_ninguna_pieza_real_cumple():
    piezas = co.leer_piezas()
    w = co.pesos(piezas, [])
    assert all(av.faltas(p, w[p["id"]], None) for p in piezas)
    assert "Hoy, ninguna" in av.informe(piezas, w, [], [])


def test_el_reloj_corre_antes_de_abrir_y_no_repite():
    guion = (co.RAIZ / ".github/workflows/experimentador.yml").read_text(encoding="utf-8")
    assert guion.count("- cron:") == 1 and '- cron: "3,33 5-13 * * *"' in guion
    assert '"$EVENTO" = "workflow_dispatch"' in guion and 'os.environ["EVENTO"] != "schedule"' in guion
