from datetime import date, datetime
from types import SimpleNamespace

import pytest

from herramientas import paper_fomc as pf

NY = pf.NY
SES = [date(2027, 1, d) for d in (11, 12, 13, 14, 15, 19, 20, 21, 22, 25, 26, 27, 28)]


class Falso:
    def __init__(self):
        self.ordenes = {}

    def submit_order(self, req):
        i = f"o{len(self.ordenes)}"
        self.ordenes[i] = req
        return SimpleNamespace(id=i)

    def get_order_by_id(self, i):
        return SimpleNamespace(filled_avg_price=100.0 if self.ordenes[i].side.value == "buy" else 101.0)


@pytest.fixture(autouse=True)
def diario(tmp_path, monkeypatch):
    monkeypatch.setattr(pf, "DIARIO", tmp_path / "f.jsonl")


def test_plan_vispera_y_placebo_una_semana_antes():
    p = pf.plan([date(2027, 1, 27)], SES)
    assert {(x["estrategia"], x["entrada"], x["salida"]) for x in p} == {
        ("fomc_previa", date(2027, 1, 26), date(2027, 1, 27)),
        ("fomc_placebo", date(2027, 1, 19), date(2027, 1, 20))}


def test_no_opera_antes_de_terminar_la_congelacion():
    assert pf.plan([date(2026, 12, 9)], [date(2026, 12, d) for d in range(1, 12)]) == []


def test_entra_a_las_14_y_sale_antes_del_anuncio():
    cli, planes = Falso(), pf.plan([date(2027, 1, 27)], SES)
    precios = dict.fromkeys(pf.SIMBOLOS, 500.0)
    assert pf.paso(cli, datetime(2027, 1, 26, 13, 35, tzinfo=NY), True, planes, precios) == []
    hecho = pf.paso(cli, datetime(2027, 1, 26, 14, 5, tzinfo=NY), True, planes, precios)
    assert len(hecho) == 4 and pf.abiertas() == dict.fromkeys(pf.SIMBOLOS, 3.0)
    assert pf.paso(cli, datetime(2027, 1, 26, 14, 35, tzinfo=NY), True, planes, precios) == []  # no repite
    assert pf.paso(cli, datetime(2027, 1, 27, 13, 5, tzinfo=NY), True, planes, precios) == []
    assert len(pf.paso(cli, datetime(2027, 1, 27, 13, 35, tzinfo=NY), True, planes, precios)) == 4
    ops = pf.leer()
    assert pf.abiertas() == {} and not any(o["tardia"] for o in ops) and all(o["precio_salida"] == 101.0 for o in ops)
    assert "fomc_previa: 1 reuniones, media +100.0 pb" in pf.informe(ops)


def test_si_falta_la_corrida_sale_al_dia_siguiente_marcada_tardia():
    cli, planes = Falso(), pf.plan([date(2027, 1, 27)], SES)
    precios = dict.fromkeys(pf.SIMBOLOS, 500.0)
    pf.paso(cli, datetime(2027, 1, 26, 14, 5, tzinfo=NY), True, planes, precios)
    pf.paso(cli, datetime(2027, 1, 28, 9, 35, tzinfo=NY), True, planes, precios)
    assert all(o["tardia"] for o in pf.leer()) and "Aún sin operaciones cerradas" not in pf.informe(pf.leer())
