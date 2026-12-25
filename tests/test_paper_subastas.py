from datetime import date, datetime

import pandas as pd
import pytest
from alpaca_falso import AlpacaFalso

from herramientas import paper_subastas as ps

NY = ps.NY
SES = [d.date() for d in pd.bdate_range("2027-01-04", "2027-03-31")]


def Falso(posiciones=None):  # vende en corto a 100 y recompra a 99: gana 1 %
    return AlpacaFalso(posiciones, {"TLT": {"sell": 100.0, "buy": 99.0}})


@pytest.fixture(autouse=True)
def diario(tmp_path, monkeypatch):
    monkeypatch.setattr(ps, "DIARIO", tmp_path / "s.jsonl")


def test_plan_solo_subastas_ya_anunciadas_y_placebo_sin_solaparse():
    prox = [{"fecha": "2027-02-10", "visto_en": "2027-01-28T12:00:00+00:00"},
            {"fecha": "2027-03-10", "visto_en": "2027-03-01T12:00:00+00:00"}]
    p = ps.plan(prox, SES, datetime(2027, 2, 1, 12, tzinfo=NY))
    assert [x["estrategia"] for x in p] == ["subastas_previa", "subastas_placebo"]  # la de marzo aún no se conocía
    i = SES.index(date(2027, 2, 10))
    assert p[0]["entrada"] == SES[i - 5] and p[0]["salida"] == date(2027, 2, 10)
    assert p[1]["salida"] == SES[i - 10]


def test_placebo_que_toca_otra_subasta_no_se_hace():
    prox = [{"fecha": "2027-02-10", "visto_en": "2027-01-01T00:00:00+00:00"},
            {"fecha": "2027-02-24", "visto_en": "2027-01-01T00:00:00+00:00"}]
    p = ps.plan(prox, SES, datetime(2027, 2, 1, 12, tzinfo=NY))
    # El placebo de la del 24 cae sobre la ventana de la del 10: se omite.
    assert ("subastas_placebo", date(2027, 2, 24)) not in {(x["estrategia"], x["subasta"]) for x in p}


def test_corto_y_recompra_cerca_del_cierre_y_abiertas_en_negativo():
    planes = [{"estrategia": "subastas_previa", "entrada": date(2027, 2, 3), "salida": date(2027, 2, 10),
               "subasta": date(2027, 2, 10)}]
    cli = Falso()
    assert ps.paso(cli, datetime(2027, 2, 3, 14, 0, tzinfo=NY), True, planes, 95.0) == []  # antes de las 15:30
    h = ps.paso(cli, datetime(2027, 2, 3, 15, 35, tzinfo=NY), True, planes, 95.0)
    assert h == ["vende en corto 15 TLT (subastas_previa)"]
    assert ps.abiertas() == {"TLT": -15}
    ps.paso(cli, datetime(2027, 2, 10, 15, 35, tzinfo=NY), True, planes, 95.0)
    assert ps.abiertas() == {}
    assert "+100.0 pb" in ps.informe(ps.leer())


def test_nada_antes_del_inicio_del_libro():
    prox = [{"fecha": "2026-12-24", "visto_en": "2026-12-01T00:00:00+00:00"},
            {"fecha": "2027-01-12", "visto_en": "2026-12-20T00:00:00+00:00"}]
    p = ps.plan(prox, [d.date() for d in pd.bdate_range("2026-12-01", "2027-01-31")], datetime(2027, 1, 2, tzinfo=NY))
    assert all(x["entrada"] >= ps.ACTIVO_DESDE for x in p)  # la del 24-dic entraría el 17-dic, antes del inicio
    assert {x["subasta"] for x in p if x["estrategia"] == "subastas_previa"} == {date(2027, 1, 12)}


class FallaPrecio(AlpacaFalso):
    def get_order_by_id(self, i):
        raise RuntimeError("red caída")


def test_orden_aceptada_se_guarda_aunque_falle_la_consulta_de_precio():
    planes = [{"estrategia": "subastas_previa", "entrada": date(2027, 2, 3), "salida": date(2027, 2, 10),
               "subasta": date(2027, 2, 10)}]
    cli = FallaPrecio()
    ps.paso(cli, datetime(2027, 2, 3, 15, 35, tzinfo=NY), True, planes, 95.0)
    ops = ps.leer()
    assert ops and ops[0]["entrada_id"] == "o0" and ps.sin_precio(ops[0])
    # La corrida siguiente no vuelve a vender: ya hay una operación de esa estrategia hoy.
    ps.paso(cli, datetime(2027, 2, 3, 15, 50, tzinfo=NY), True, planes, 95.0)
    assert len(cli.ordenes) == 1


def test_corto_con_tlt_en_largo_de_otro_libro():
    planes = [{"estrategia": "subastas_previa", "entrada": date(2027, 2, 3), "salida": date(2027, 2, 10),
               "subasta": date(2027, 2, 10)}]
    cli = Falso({"TLT": 6.626})
    ps.paso(cli, datetime(2027, 2, 3, 15, 35, tzinfo=NY), True, planes, 95.0)
    assert ps.abiertas()["TLT"] == pytest.approx(-14.626) and cli.pos["TLT"] == -8
    ps.paso(cli, datetime(2027, 2, 10, 15, 35, tzinfo=NY), True, planes, 95.0)
    assert ps.abiertas() == {} and cli.pos["TLT"] == pytest.approx(6.626)


def test_rechazos_no_cortan_la_corrida_ni_dejan_posicion_fantasma():
    planes = [{"estrategia": "subastas_previa", "entrada": date(2027, 2, 3), "salida": date(2027, 2, 10),
               "subasta": date(2027, 2, 10)}]
    cli = AlpacaFalso(sin_corto={"TLT"})
    h = ps.paso(cli, datetime(2027, 2, 3, 15, 35, tzinfo=NY), True, planes, 95.0)
    assert "rechazada" in h[0] and ps.abiertas() == {} and ps.leer()[0]["error"]
    ps.DIARIO.unlink()
    cli = Falso()
    ps.paso(cli, datetime(2027, 2, 3, 15, 35, tzinfo=NY), True, planes, 95.0)
    original = cli.submit_order
    cli.submit_order = lambda r: (_ for _ in ()).throw(RuntimeError("wash trade"))
    assert "recompra rechazada" in ps.paso(cli, datetime(2027, 2, 10, 15, 35, tzinfo=NY), True, planes, 95.0)[0]
    assert ps.abiertas() == {"TLT": -15}
    cli.submit_order = original
    ps.paso(cli, datetime(2027, 2, 10, 15, 50, tzinfo=NY), True, planes, 95.0)
    assert ps.abiertas() == {} and not ps.leer()[0]["tardia"]
