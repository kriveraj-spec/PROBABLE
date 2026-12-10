from datetime import datetime
from types import SimpleNamespace

import pandas as pd

from herramientas import paper_intradia as pi


class Falso:
    def __init__(self):
        self.ordenes = []

    def submit_order(self, req):
        self.ordenes.append((req.symbol, str(req.side), req.qty, str(req.time_in_force)))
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
    # dia_completo vence a las 15:45, después de la última corrida fiable: sale ya con orden al cierre
    assert cli.ordenes[0][2] == 7 and "DAY" in cli.ordenes[0][3]  # acciones enteras (5.000 / 700)
    assert "sell" in cli.ordenes[1][1].lower() and "CLS" in cli.ordenes[1][3]
    assert pi.abiertas() == {}
    tarde = datetime(2026, 12, 10, 15, 51, tzinfo=pi.NY)
    pi.paso(cli, tarde, True, barras={}, prev={})
    assert len(cli.ordenes) == 2  # nada que cerrar dos veces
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


def test_corta_se_cierra_al_cierre_desde_las_15(tmp_path, monkeypatch):
    monkeypatch.setattr(pi, "DIARIO", tmp_path / "d.jsonl")
    monkeypatch.setattr(pi, "RESUMEN", tmp_path / "r.md")
    cli = Falso()
    hechos = pi.paso(cli, datetime(2026, 12, 10, 14, 5, tzinfo=pi.NY), True,
                     barras={"SPY": barras([700.0, 696.0])}, prev={"SPY": 699.0})
    assert any("abre rebote_15m" in h for h in hechos)
    assert not any("al cierre rebote_15m" in h for h in hechos)  # vence 15:05: lo cierra la corrida siguiente
    hechos = pi.paso(cli, datetime(2026, 12, 10, 15, 2, tzinfo=pi.NY), True, barras={}, prev={})
    assert "cierra al cierre rebote_15m SPY" in hechos  # aún no vence, pero ya son las 15:00: no arriesga la noche
    assert "CLS" in cli.ordenes[-1][3]


def test_vencida_sale_con_orden_normal(tmp_path, monkeypatch):
    monkeypatch.setattr(pi, "DIARIO", tmp_path / "d.jsonl")
    monkeypatch.setattr(pi, "RESUMEN", tmp_path / "r.md")
    cli = Falso()
    pi.paso(cli, datetime(2026, 12, 10, 12, 5, tzinfo=pi.NY), True, barras={"SPY": barras([700.0, 696.0])}, prev={"SPY": 699.0})
    hechos = pi.paso(cli, datetime(2026, 12, 10, 13, 6, tzinfo=pi.NY), True, barras={}, prev={})
    assert "cierra rebote_15m SPY" in hechos and "DAY" in cli.ordenes[-1][3]


def test_al_cierre():
    nueve = datetime(2026, 12, 10, 9, 0, tzinfo=pi.NY)
    assert pi._al_cierre(nueve.replace(hour=15, minute=45), nueve.replace(hour=10, minute=5))
    assert not pi._al_cierre(nueve.replace(hour=11, minute=5), nueve.replace(hour=10, minute=5))
    assert pi._al_cierre(nueve.replace(hour=15, minute=30), nueve.replace(hour=15, minute=5))
    assert not pi._al_cierre(nueve.replace(hour=15, minute=55), nueve.replace(hour=15, minute=51))  # Alpaca ya no acepta


class Cancela(Falso):
    def get_order_by_id(self, i):
        if i == "id1":
            return SimpleNamespace(filled_avg_price="700.0", status="filled")
        return SimpleNamespace(filled_avg_price=None, status="OrderStatus.CANCELED")


def test_salida_cancelada(tmp_path, monkeypatch):
    monkeypatch.setattr(pi, "DIARIO", tmp_path / "d.jsonl")
    monkeypatch.setattr(pi, "RESUMEN", tmp_path / "r.md")
    cli = Cancela()
    pi.paso(cli, datetime(2026, 12, 10, 12, 5, tzinfo=pi.NY), True, barras={"SPY": barras([700.0, 696.0])}, prev={"SPY": 699.0})
    pi.paso(cli, datetime(2026, 12, 10, 13, 6, tzinfo=pi.NY), True, barras={}, prev={})  # sale con id2
    hechos = pi.paso(cli, datetime(2026, 12, 10, 13, 36, tzinfo=pi.NY), True, barras={}, prev={})
    assert "cierra rebote_15m SPY" in hechos  # id2 se canceló el mismo día: se vuelve a mandar
    pi.paso(cli, datetime(2026, 12, 11, 8, 5, tzinfo=pi.NY), True, barras={}, prev={})
    op = next(o for o in pi.leer() if o["estrategia"] == "rebote_15m")
    assert op["salida_estado"] == "canceled" and op["precio_salida"] is None  # otro día: no se cuenta ni se repite
    n = len(cli.ordenes)
    pi.paso(cli, datetime(2026, 12, 11, 8, 35, tzinfo=pi.NY), True, barras={}, prev={})
    assert len(cli.ordenes) == n
