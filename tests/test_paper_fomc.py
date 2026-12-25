from datetime import date, datetime

import pytest
from alpaca_falso import AlpacaFalso

from herramientas import paper_fomc as pf

NY = pf.NY
SES = [date(2027, 1, d) for d in (11, 12, 13, 14, 15, 19, 20, 21, 22, 25, 26, 27, 28)]


def Falso(posiciones=None, **k):  # compra a 100 y vende a 101: gana 1 %
    return AlpacaFalso(posiciones, {s: {"buy": 100.0, "sell": 101.0} for s in pf.SIMBOLOS}, **k)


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


def test_un_rechazo_no_corta_la_cesta_se_reintenta_y_no_duplica():
    planes, precios = pf.plan([date(2027, 1, 27)], SES), dict.fromkeys(pf.SIMBOLOS, 500.0)
    cli, original = Falso(), AlpacaFalso.submit_order
    cli.submit_order = lambda r: (_ for _ in ()).throw(RuntimeError("wash trade")) if r.symbol == "QQQ" else original(cli, r)
    hecho = pf.paso(cli, datetime(2027, 1, 26, 14, 5, tzinfo=NY), True, planes, precios)
    assert any("rechazada QQQ" in h for h in hecho) and pf.abiertas() == {"SPY": 3.0, "IWM": 3.0, "DIA": 3.0}
    assert pf.completas(pf.leer()) == []  # con tres de cuatro índices no mide lo que probó LAB-44
    del cli.submit_order
    pf.paso(cli, datetime(2027, 1, 26, 14, 35, tzinfo=NY), True, planes, precios)
    assert cli.pos == dict.fromkeys(pf.SIMBOLOS, 3.0) and len(pf.completas(pf.leer())) == 4


def test_cesta_incompleta_se_vende_pero_no_cuenta():
    planes, precios = pf.plan([date(2027, 1, 27)], SES), dict.fromkeys(pf.SIMBOLOS, 500.0)
    cli, original = Falso(), AlpacaFalso.submit_order
    cli.submit_order = lambda r: (_ for _ in ()).throw(RuntimeError("no")) if r.symbol == "QQQ" else original(cli, r)
    pf.paso(cli, datetime(2027, 1, 26, 14, 5, tzinfo=NY), True, planes, precios)
    pf.paso(cli, datetime(2027, 1, 27, 13, 35, tzinfo=NY), True, planes, precios)
    assert pf.abiertas() == {} and not any(cli.pos.values()) and "Aún sin operaciones" in pf.informe(pf.leer())


def test_compra_con_otro_libro_en_corto_cruza_cero_en_dos_ordenes():
    planes, precios = pf.plan([date(2027, 1, 27)], SES), dict.fromkeys(pf.SIMBOLOS, 500.0)
    cli = Falso({"SPY": -2.0})  # el corto de SPY del rebalanceo sigue abierto en la misma cuenta
    pf.paso(cli, datetime(2027, 1, 26, 14, 5, tzinfo=NY), True, planes, precios)
    assert cli.pos["SPY"] == 1.0 and pf.abiertas()["SPY"] == 3.0
    pf.paso(cli, datetime(2027, 1, 27, 13, 35, tzinfo=NY), True, planes, precios)
    assert cli.pos["SPY"] == -2.0 and pf.abiertas() == {}


def test_la_orden_aceptada_queda_guardada_aunque_la_corrida_muera():
    planes, precios = pf.plan([date(2027, 1, 27)], SES), dict.fromkeys(pf.SIMBOLOS, 500.0)
    cli, original, n = Falso(), AlpacaFalso.submit_order, []

    def cae(r):
        n.append(r)
        if len(n) == 3:
            raise KeyboardInterrupt  # la máquina de la nube se apaga a mitad de la cesta
        return original(cli, r)

    cli.submit_order = cae
    with pytest.raises(KeyboardInterrupt):
        pf.paso(cli, datetime(2027, 1, 26, 14, 5, tzinfo=NY), True, planes, precios)
    assert sum(bool(o.get("entrada_id")) for o in pf.leer()) == 2
    del cli.submit_order
    pf.paso(cli, datetime(2027, 1, 26, 14, 35, tzinfo=NY), True, planes, precios)
    assert cli.pos["SPY"] == 3.0 and cli.pos["QQQ"] == 3.0  # no compró dos veces
