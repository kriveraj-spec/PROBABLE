from datetime import datetime
from types import SimpleNamespace

import pandas as pd

from herramientas import paper_intradia as pi


class Falso:
    def __init__(self):
        self.ordenes = []

    def submit_order(self, req):
        self.ordenes.append((req.symbol, str(req.side), req.qty))
        return SimpleNamespace(id=f"id{len(self.ordenes)}")

    def get_order_by_id(self, i):
        return SimpleNamespace(filled_avg_price="700.0" if i == "id1" else "707.0")


def barras(cierres, apertura=None):
    idx = pd.date_range("2026-12-10 14:30", periods=len(cierres), freq="15min", tz="UTC")
    return pd.DataFrame({"open": apertura or cierres[0], "close": cierres}, index=idx)


def test_abre_cierra_y_estima(tmp_path, monkeypatch):
    monkeypatch.setattr(pi, "DIARIO", tmp_path / "d.jsonl")
    monkeypatch.setattr(pi, "RESUMEN", tmp_path / "r.md")
    cli = Falso()
    diez = datetime(2026, 12, 10, 10, 5, tzinfo=pi.NY)
    hechos = pi.paso(cli, diez, True, barras={"SPY": barras([700.0, 700.5])}, prev={"SPY": 699.0})
    assert any("dia_completo" in h for h in hechos)
    assert not any("rebote_15m" in h for h in hechos)  # no hubo caída de 0,4 %
    assert pi.abiertas()["SPY"] > 0
    tarde = datetime(2026, 12, 10, 15, 51, tzinfo=pi.NY)
    pi.paso(cli, tarde, True, barras={}, prev={})
    assert pi.abiertas() == {}  # cierre forzado
    pi.paso(cli, tarde, True, barras={}, prev={})  # completa precios
    assert "+100.0" in (tmp_path / "r.md").read_text(encoding="utf-8")  # 700 → 707


def test_sin_enviar_no_guarda(tmp_path, monkeypatch):
    monkeypatch.setattr(pi, "DIARIO", tmp_path / "d.jsonl")
    pi.paso(Falso(), datetime(2026, 12, 10, 10, 5, tzinfo=pi.NY), False, barras={"SPY": barras([700.0])}, prev={})
    assert not (tmp_path / "d.jsonl").exists()


def test_condiciones():
    assert pi._salto_alto(barras([705.0], apertura=705.0), 700.0, None)
    assert not pi._salto_alto(barras([701.0], apertura=701.0), 700.0, None)
    assert pi._caida_15m(barras([700.0, 696.0]), None, None)
