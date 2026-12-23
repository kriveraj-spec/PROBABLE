from datetime import date, datetime
from types import SimpleNamespace

import pytest

from herramientas import paper_rebalanceo as pr

NY = pr.NY


class Falso:
    def __init__(self, fallar=()):
        self.ordenes, self.fallar = {}, set(fallar)

    def submit_order(self, req):
        if req.symbol in self.fallar:
            raise RuntimeError("rechazada")
        i = f"o{len(self.ordenes)}"
        self.ordenes[i] = req
        return SimpleNamespace(id=i)

    def get_order_by_id(self, i):  # TLT: compra 100, vende 102; SPY: vende 500, recompra 495
        r = self.ordenes[i]
        precios = {("TLT", "buy"): 100.0, ("TLT", "sell"): 102.0, ("SPY", "sell"): 500.0, ("SPY", "buy"): 495.0}
        return SimpleNamespace(filled_avg_price=precios[(r.symbol, r.side.value)])


@pytest.fixture(autouse=True)
def diario(tmp_path, monkeypatch):
    monkeypatch.setattr(pr, "DIARIO", tmp_path / "r.jsonl")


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
    assert pr.abiertas() == {"TLT": 30}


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
