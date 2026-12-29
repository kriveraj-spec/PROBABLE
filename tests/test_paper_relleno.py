from datetime import datetime
from types import SimpleNamespace as N

import pytest

from herramientas import paper_relleno as pr

ONCE = datetime(2026, 12, 30, 11, 5, tzinfo=pr.NY)


class Cuenta:
    def __init__(self, otros, patrimonio=80_000.0):
        self.otros, self.patrimonio, self.voo, self.ordenes, self.vivas = otros, patrimonio, 0.0, {}, []

    def get_account(self):
        return N(equity=str(self.patrimonio))

    def get_all_positions(self):
        return [N(symbol=s, qty="1", market_value=str(v)) for s, v in self.otros.items()] + (
            [N(symbol="VOO", qty=str(self.voo), market_value=str(self.voo * 500))] if self.voo else [])

    def get_orders(self):
        return self.vivas

    def submit_order(self, r):
        self.voo += float(r.qty) * (1 if r.side.value == "buy" else -1)
        i = f"o{len(self.ordenes)}"
        self.ordenes[i] = N(id=i, filled_avg_price="500", filled_qty=str(r.qty))
        return self.ordenes[i]

    def get_order_by_id(self, i):
        return self.ordenes[i]


@pytest.fixture(autouse=True)
def diario(tmp_path, monkeypatch):
    monkeypatch.setattr(pr, "DIARIO", tmp_path / "r.jsonl")


def test_llena_hasta_el_tope_y_devuelve_lo_que_otro_libro_pide():
    c = Cuenta({"SPY": 30_000.0, "TLT": -6_000.0})  # un corto también ocupa dinero
    pr.paso(c, ONCE, True, 500.0)
    assert c.voo * 500 == pytest.approx(0.95 * 80_000 - 36_000)
    pr.paso(c, ONCE, True, 500.0)
    assert len(c.ordenes) == 1  # ya está en su meta
    c.otros["QQQ"] = 10_000.0
    pr.paso(c, ONCE, True, 500.0)
    assert c.voo * 500 == pytest.approx(30_000)
    c.otros["QQQ"] = 90_000.0  # nunca vende más de lo que tiene
    pr.paso(c, ONCE, True, 500.0)
    assert c.voo == pytest.approx(0)
    pr.paso(c, ONCE, True, 500.0)
    assert pr.resultado(pr.leer(), 510.0) == pytest.approx(0)


def test_espera_si_hay_orden_viva_y_no_compra_al_final_del_dia():
    c = Cuenta({})
    c.vivas = [N(symbol="VOO")]
    assert "espero" in pr.paso(c, ONCE, True, 500.0)[0] and not c.ordenes
    c.vivas = []
    pr.paso(c, ONCE.replace(hour=15, minute=55), True, 500.0)
    assert not c.ordenes
    pr.paso(c, ONCE, False, 500.0)
    assert not c.ordenes and not pr.leer()  # sin --enviar no manda ni anota
