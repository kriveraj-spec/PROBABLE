"""LAB-WF2: los plazos largos solo viven dentro del laboratorio."""

from herramientas import labwf1, labwf2
from probable import experimentador as ex


def test_corre_con_plazos_largos_y_deja_todo_como_estaba():
    antes = ex.DIAS, labwf1.elegida, labwf1.p_meses.__defaults__
    with labwf2.plazos_largos():
        r = labwf1.estudio(labwf2.mundo_al_azar(1, "2010-01-04"), 300, tuple(range(2016, 2025)))
        assert ex.DIAS == (20, 40, 60)
    assert (ex.DIAS, labwf1.elegida, labwf1.p_meses.__defaults__) == antes
    assert not r["pasa"] and r["ideas"] > 250
