import pytest

from herramientas import labex1 as ex
from herramientas import labex4 as e4
from tests.test_labex1 import h  # noqa: F401  (precios inventados)


def test_por_uno_es_el_cerebro_y_crecer_agranda_lo_que_pasa(h):  # noqa: F811
    x = h[0]
    r = ex.correr(x, ex.Escenario(), "al revés", 200, 5, multiplos=(1, 4))[36]
    assert r["×1"] == r["cerebro"] and r["×1 sin defensa"] == r["sin defensa"]
    nada = r[e4.NADA]["media_us"]
    assert r["×4"]["media_us"] < r["×1"]["media_us"] < nada
    s = e4.estudio(x, 40)
    t = e4.informe(s)
    assert "nan" not in t and "Propuesta" in t and s["exposicion_%"][1] == pytest.approx(158.5, abs=1)  # 100 + 22,5 pares + 23,5 Fed + 12,5 empleo


def test_elige_solo_si_cumple_las_tres():
    def fila(med, caida):
        return {"mediana_us": med, "caida_p95_%": caida}
    r = {"general": {v: {e4.NADA: fila(100, 30), e4.SPY: fila(110, 40), "×1": fila(99, 31), "×2": fila(96, 31),
                         "×3": fila(100, 41)} for v in e4.VENTAJAS}}
    assert all(e4.reglas(r, 1).values())
    assert e4.reglas(r, 2) == {"si la ventaja es cero": False, "si va al revés": True, "no cae más que SPY": True}
    assert not e4.reglas(r, 3)["no cae más que SPY"]
