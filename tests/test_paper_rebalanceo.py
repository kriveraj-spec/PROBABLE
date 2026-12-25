from datetime import date, datetime

import pandas as pd
import pytest
from alpaca_falso import AlpacaFalso

from herramientas import paper_rebalanceo as pr

NY = pr.NY
MAL_ENTRADOS = pr.MAL_ENTRADOS


def Falso(fallar=()):
    return AlpacaFalso({}, {"TLT": {"buy": 100.0, "sell": 102.0}, "SPY": {"sell": 500.0, "buy": 495.0}}, sin_corto=fallar)


@pytest.fixture(autouse=True)
def diario(tmp_path, monkeypatch):
    monkeypatch.setattr(pr, "DIARIO", tmp_path / "r.jsonl")
    monkeypatch.setattr(pr, "MAL_ENTRADOS", set())  # las pruebas usan el 23-dic como fecha cualquiera


def _solo(planes, estrategia="rebalanceo_fin_mes"):
    return [p for p in planes if p["estrategia"] == estrategia]


def test_plan_diciembre_2026_entra_23_y_sale_31_sin_placebo_previo():
    p = pr.plan(date(2026, 12, 20))
    assert [x["estrategia"] for x in p] == ["rebalanceo_fin_mes", "rebalanceo_pares"]
    assert all(x["entrada"] == date(2026, 12, 23) and x["salida"] == date(2026, 12, 31) for x in p)


def test_plan_enero_2027_con_placebo_diez_sesiones_antes():
    p = {x["estrategia"]: x for x in pr.plan(date(2027, 1, 5))}
    assert p["rebalanceo_fin_mes"]["entrada"] == date(2027, 1, 22)
    assert p["rebalanceo_fin_mes"]["salida"] == date(2027, 1, 29)
    assert p["rebalanceo_placebo"]["salida"] < p["rebalanceo_fin_mes"]["entrada"]


def test_direccion_contra_el_ganador_del_mes():
    assert pr.direccion(0.02) == {"TLT": 1, "SPY": -1}
    assert pr.direccion(-0.02) == {"TLT": -1, "SPY": 1}


def test_entra_cierra_y_cuenta_dolares():
    planes = _solo(pr.plan(date(2026, 12, 20)))
    cli = Falso()
    precios, base = {"SPY": 500.0, "TLT": 100.0}, {"SPY": 480.0, "TLT": 101.0}  # SPY ganó el mes
    assert pr.paso(cli, datetime(2026, 12, 23, 14, 0, tzinfo=NY), True, planes, precios, base) == []
    h = pr.paso(cli, datetime(2026, 12, 23, 15, 35, tzinfo=NY), True, planes, precios, base)
    assert h[0].startswith("compra 30 TLT") and h[1].startswith("vende en corto 6 SPY")
    assert pr.abiertas() == {"TLT": 30, "SPY": -6}
    pr.paso(cli, datetime(2026, 12, 28, 15, 35, tzinfo=NY), True, planes, precios, base)
    assert pr.abiertas() == {"TLT": 30, "SPY": -6}  # sigue abierta
    pr.paso(cli, datetime(2026, 12, 31, 15, 35, tzinfo=NY), True, planes, precios, base)
    assert pr.abiertas() == {}
    r = pr.resultados(pr.leer())
    assert r.usd.iloc[0] == pytest.approx(30 * 2 + 6 * 5)


def test_orden_rechazada_no_rompe_ni_queda_abierta():
    planes = _solo(pr.plan(date(2026, 12, 20)))
    h = pr.paso(Falso(fallar={"SPY"}), datetime(2026, 12, 23, 15, 35, tzinfo=NY), True, planes,
                {"SPY": 500.0, "TLT": 100.0}, {"SPY": 480.0, "TLT": 101.0})
    assert any("rechazada" in x for x in h)
    assert pr.abiertas() == {}  # el corto de SPY va antes: sin él, no se compra TLT suelto


def test_pares_entra_en_los_cuatro_contra_el_ganador_de_cada_uno():
    planes = _solo(pr.plan(date(2026, 12, 20)), "rebalanceo_pares")
    precios = {"SPY": 600.0, "QQQ": 500.0, "IWM": 200.0, "EFA": 80.0, "TLT": 90.0, "IEF": 95.0}
    base = {"SPY": 590.0, "QQQ": 520.0, "IWM": 190.0, "EFA": 80.0, "TLT": 90.0, "IEF": 95.0}
    pr.paso(Falso(), datetime(2026, 12, 23, 15, 35, tzinfo=NY), True, planes, precios, base)
    ops = pr.leer()
    lados = {(o["par"], o["simbolo"]): o["lado"] for o in ops}
    assert lados[("QQQ−TLT", "QQQ")] == 1 and lados[("QQQ−TLT", "TLT")] == -1  # QQQ perdió: largo QQQ
    assert lados[("IWM−TLT", "IWM")] == -1 and lados[("SPY−IEF", "IEF")] == 1
    assert {o["cantidad"] for o in ops if o["simbolo"] == "EFA"} == {18}
    assert pr.libro("rebalanceo_pares_placebo") == "rebalanceo_pares"


def test_tope_de_tlt_desde_enero():
    from datetime import date

    from herramientas import paper_rebalanceo as pr
    assert pr.escala(date(2026, 12, 23)) == 1.0  # la entrada de diciembre no cambia
    f = pr.escala(date(2027, 1, 26))
    tlt = sum(cap for v in pr.PARES.values() for _, b, cap in v if b == "TLT")
    assert f < 1 and abs(tlt * f - pr.TOPE_TLT) < 1e-9


# 23-dic-2026: la situación real de la cuenta (TLT y QQQ en largo de otros libros) y de los precios.
PRECIOS = {"SPY": 733.19, "TLT": 79.835, "QQQ": 675.9, "IWM": 266.56, "EFA": 99.695, "IEF": 90.71}
MTD = {"SPY": -0.00815, "QQQ": 0.0071, "IWM": -0.03206, "EFA": -0.01028, "TLT": 0.0, "IEF": 0.00231}
BASE = {s: PRECIOS[s] / (1 + MTD[s]) for s in PRECIOS}
ENTRA = datetime(2026, 12, 23, 15, 35, tzinfo=NY)


def _reales():
    return [p for p in pr.plan(date(2026, 12, 20)) if not p["estrategia"].endswith("placebo")]


def test_el_23_dic_entran_los_cinco_pares_con_una_orden_neta_por_simbolo():
    otros = {"TLT": 61.626, "QQQ": 1.837}
    cli = AlpacaFalso(otros, PRECIOS)
    pr.paso(cli, ENTRA, True, _reales(), PRECIOS, BASE)
    ops = pr.leer()
    assert len(ops) == 10 and not pr.incompletos(ops)
    assert [o.symbol for o in cli.ordenes].count("TLT") == 1 and cli.pos["TLT"] == pytest.approx(61.626 - 55)
    ab = pr.abiertas()
    assert ab["QQQ"] == pytest.approx(-1.837)  # quería 2: el corto no admite la fracción que falta
    for s in PRECIOS:  # la cuenta es la suma de los libros
        assert cli.pos[s] == pytest.approx(otros.get(s, 0) + ab[s])
    pr.paso(cli, datetime(2026, 12, 31, 15, 35, tzinfo=NY), True, _reales(), PRECIOS, BASE)
    assert pr.abiertas() == {} and {s: q for s, q in cli.pos.items() if abs(q) > 1e-6} == pytest.approx(otros)
    assert pr.resultados(pr.leer()).usd.abs().max() < 1e-6  # mismos precios: ni gana ni pierde


def test_par_que_quedo_cojo_se_cierra_en_la_corrida_siguiente_y_no_cuenta():
    sana = {"fecha": "2026-12-23", "estrategia": "rebalanceo_pares", "salida_prevista": "2026-12-31", "precio_entrada": 100.0}
    pr.guardar([{**sana, "par": "EFA−TLT", "simbolo": "TLT", "lado": -1, "cantidad": 18, "error": "insufficient qty",
                 "precio_entrada": None},
                {**sana, "par": "EFA−TLT", "simbolo": "EFA", "lado": 1, "cantidad": 15, "entrada_id": "x"},
                {**sana, "par": "IWM−TLT", "simbolo": "TLT", "lado": -1, "cantidad": 18, "entrada_id": "y"},
                {**sana, "par": "IWM−TLT", "simbolo": "IWM", "lado": 1, "cantidad": 5, "entrada_id": "z"}])
    cli = AlpacaFalso({"EFA": 15, "IWM": 5, "TLT": 43.6}, {"EFA": 101.0})
    pr.paso(cli, datetime(2026, 12, 24, 9, 35, tzinfo=NY), True, [], PRECIOS, BASE)
    assert [(o.symbol, o.side.value, o.qty) for o in cli.ordenes] == [("EFA", "sell", 15)]
    assert pr.abiertas() == {"TLT": -18, "IWM": 5}
    assert pr.resultados(pr.leer()).empty
    assert "Par incompleto, fuera del marcador: EFA−TLT" in pr.informe(pr.leer()) and "+15.00" in pr.informe(pr.leer())


def test_si_falla_tlt_las_patas_de_acciones_quedan_para_cerrarse():
    cli = AlpacaFalso({}, PRECIOS, sin_corto={"TLT"})
    pr.paso(cli, ENTRA, True, _reales(), PRECIOS, BASE)
    pr.paso(cli, datetime(2026, 12, 24, 9, 35, tzinfo=NY), True, _reales(), PRECIOS, BASE)
    assert {s: q for s, q in cli.pos.items() if q} == {"SPY": 2, "IEF": -16}  # solo sobrevive SPY−IEF
    assert pr.abiertas() == {"SPY": 2, "IEF": -16}


def test_patas_opuestas_que_se_anulan_no_mandan_orden(monkeypatch):
    monkeypatch.setattr(pr, "PARES", {"rebalanceo_fin_mes": [("SPY", "TLT", 1_500.0)], "rebalanceo_pares": [("QQQ", "TLT", 1_500.0)]})
    cli = AlpacaFalso({"QQQ": 5.0}, PRECIOS)
    pr.paso(cli, ENTRA, True, _reales(), PRECIOS, BASE)
    assert "TLT" not in {o.symbol for o in cli.ordenes} and not pr.incompletos(pr.leer())
    assert all(o["precio_entrada"] == PRECIOS["TLT"] for o in pr.leer() if o["simbolo"] == "TLT")


def test_cierre_rechazado_sigue_abierto_y_se_reintenta():
    pr.guardar([{"fecha": "2026-12-23", "estrategia": "rebalanceo_fin_mes", "par": "SPY−TLT", "simbolo": s, "lado": lado,
                 "cantidad": 3, "salida_prevista": "2026-12-31", "entrada_id": s, "precio_entrada": 100.0}
                for s, lado in (("SPY", 1), ("TLT", -1))])
    cli = AlpacaFalso({"SPY": 0, "TLT": -3}, PRECIOS, sin_corto={"SPY"})
    h = pr.paso(cli, datetime(2026, 12, 31, 15, 35, tzinfo=NY), True, [], PRECIOS, BASE)
    assert any("cierre rechazado SPY" in x for x in h) and pr.abiertas() == {"SPY": 3}
    cli.pos["SPY"] = 3
    pr.paso(cli, datetime(2026, 12, 31, 15, 50, tzinfo=NY), True, [], PRECIOS, BASE)
    assert pr.abiertas() == {}


def test_cierre_que_cruza_a_corto_deja_abierta_la_fraccion():
    pr.guardar([{"fecha": "2026-12-23", "estrategia": "rebalanceo_fin_mes", "par": "SPY−TLT", "simbolo": s, "lado": lado,
                 "cantidad": 18, "salida_prevista": "2026-12-31", "entrada_id": s, "precio_entrada": 70.0}
                for s, lado in (("TLT", 1), ("SPY", -1))])
    cli = AlpacaFalso({"TLT": 6.5, "SPY": -18}, PRECIOS)
    pr.paso(cli, datetime(2026, 12, 31, 15, 35, tzinfo=NY), True, [], PRECIOS, BASE)
    assert pr.abiertas() == {"TLT": 0.5} and cli.pos["TLT"] == -11
    cli.pos["TLT"] = 3.0  # otro libro compró: ya se puede vender la fracción
    pr.paso(cli, datetime(2027, 1, 4, 9, 35, tzinfo=NY), True, [], PRECIOS, BASE)
    assert pr.abiertas() == {} and cli.pos["TLT"] == 2.5
    assert not pr.resultados(pr.leer()).tardia.any()


def test_la_base_es_el_cierre_del_mes_anterior_aunque_alpaca_devuelva_el_dia_1():
    dias = pd.to_datetime(["2026-11-27 05:00", "2026-11-30 05:00", "2026-12-01 05:00"], utc=True)  # 00:00 NY
    b = pd.concat([pd.DataFrame({"symbol": s, "timestamp": dias, "close": c})
                   for s, c in (("SPY", [1.0, 2.0, 3.0]), ("TLT", [4.0, 5.0, 6.0]))])
    assert pr.base_mes(b, date(2026, 12, 1)) == {"SPY": 2.0, "TLT": 5.0}


def test_pares_que_entraron_al_reves_se_cierran_y_no_cuentan(monkeypatch):
    monkeypatch.setattr(pr, "MAL_ENTRADOS", MAL_ENTRADOS)
    comun = {"fecha": "2026-12-23", "salida_prevista": "2026-12-31", "precio_entrada": 100.0, "entrada_id": "x"}
    pr.guardar([{**comun, "estrategia": e, "par": par, "simbolo": s, "lado": lado, "cantidad": q} for e, par, s, lado, q in (
        ("rebalanceo_fin_mes", "SPY−TLT", "TLT", -1, 37), ("rebalanceo_fin_mes", "SPY−TLT", "SPY", 1, 4),
        ("rebalanceo_pares", "IWM−TLT", "TLT", -1, 18), ("rebalanceo_pares", "IWM−TLT", "IWM", 1, 5),
        ("rebalanceo_pares", "SPY−IEF", "IEF", -1, 16), ("rebalanceo_pares", "SPY−IEF", "SPY", 1, 2))])
    cli = AlpacaFalso({"SPY": 22.416, "TLT": 6.6, "IEF": -16, "IWM": 5}, PRECIOS)
    pr.paso(cli, datetime(2026, 12, 28, 9, 35, tzinfo=NY), True, [], PRECIOS, BASE)
    assert pr.abiertas() == {"TLT": -18, "IWM": 5}
    assert pr.resultados(pr.leer()).empty and pr.informe(pr.leer()).count("Entró al revés") == 2
