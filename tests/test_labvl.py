"""LAB-VL1 y LAB-VL2: comparan tramos sin dejar cambiado el laboratorio que reutilizan."""

import json

from herramientas import labpo1, labvl1, labvl2
from herramientas.labwf2 import mundo_al_azar


def test_no_deja_cambiado_labpo1_y_mide_los_dos_tramos():
    antes = labpo1.TRAMO, labpo1.SEMILLA
    r = labvl2.estudio(mundo_al_azar(2), 8, 1)
    assert (labpo1.TRAMO, labpo1.SEMILLA) == antes
    assert r["adopta"] == all(x["ahora"]["honrada"] and x["razon"] <= labvl1.MENOS_RUIDO for x in r["tramos"].values())
    assert all(x["ahora"]["casos_canasta"] > 2 * x["antes"]["casos_canasta"] for x in r["tramos"].values())


def test_lo_guardado_dice_que_no_se_adopta():
    for x in (labvl1, labvl2):
        r = json.loads(x.SALIDA.read_text(encoding="utf-8"))
        assert not r["adopta"] and x.INFORME.read_text(encoding="utf-8") == x.texto(r)
