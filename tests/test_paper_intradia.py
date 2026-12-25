from datetime import datetime
from types import SimpleNamespace

import pandas as pd
import pytest

from herramientas import paper_intradia as pi


@pytest.fixture(autouse=True)
def con_cls(request, monkeypatch):
    """Las pruebas de la red al cierre (CLS) siguen valiendo si un día se reactiva; las de sin CLS lo apagan."""
    if "sin_cls" not in request.node.name:
        monkeypatch.setattr(pi, "USAR_CLS", True)


class Falso:
    """Corredor falso con estado: las órdenes DAY se llenan al instante (la primera a 700, luego a 707); las
    órdenes al cierre (CLS) quedan pendientes hasta que se cancelan o se llama a `subasta()`."""

    def __init__(self, cancelable=True):
        self.ordenes, self.estado, self.cancelable = [], {}, cancelable

    def submit_order(self, req):
        self.ordenes.append((req.symbol, str(req.side), req.qty, str(req.time_in_force)))
        i = f"id{len(self.ordenes)}"
        cls = "CLS" in str(req.time_in_force)
        self.estado[i] = ("new", None) if cls else ("filled", "700.0" if i == "id1" else "707.0")
        return SimpleNamespace(id=i)

    def get_order_by_id(self, i):
        st, px = self.estado.get(i, ("filled", "707.0"))
        return SimpleNamespace(filled_avg_price=px, status=f"OrderStatus.{st.upper()}")

    def cancel_order_by_id(self, i):
        if not self.cancelable or self.estado[i][0] != "new":
            raise RuntimeError("no se puede cancelar")
        self.estado[i] = ("canceled", None)

    def subasta(self, px="707.0"):
        for i, (st, _) in self.estado.items():
            if st == "new":
                self.estado[i] = ("filled", px)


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
    cli.subasta()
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
    hechos = pi.paso(cli, datetime(2026, 12, 10, 14, 10, tzinfo=pi.NY), True,
                     barras={"SPY": barras([700.0, 696.0])}, prev={"SPY": 699.0})
    assert any("abre rebote_15m" in h for h in hechos)
    assert not any("cierra al cierre rebote_15m" in h for h in hechos)  # vence 15:10: lo cierra la corrida siguiente
    assert "red al cierre rebote_15m SPY" in hechos and "CLS" in cli.ordenes[-1][3]  # red de seguridad
    n = len(cli.ordenes)
    hechos = pi.paso(cli, datetime(2026, 12, 10, 15, 2, tzinfo=pi.NY), True, barras={}, prev={})
    assert "cierra al cierre rebote_15m SPY" in hechos  # aún no vence, pero ya son las 15:00: no arriesga la noche
    assert len(cli.ordenes) == n  # la red ya era una orden al cierre: no se manda otra


def test_vencida_sale_con_orden_normal(tmp_path, monkeypatch):
    monkeypatch.setattr(pi, "DIARIO", tmp_path / "d.jsonl")
    monkeypatch.setattr(pi, "RESUMEN", tmp_path / "r.md")
    cli = Falso()
    pi.paso(cli, datetime(2026, 12, 10, 12, 5, tzinfo=pi.NY), True, barras={"SPY": barras([700.0, 696.0])}, prev={"SPY": 699.0})
    assert "CLS" in cli.ordenes[1][3]  # red al cierre apenas se llena la compra
    hechos = pi.paso(cli, datetime(2026, 12, 10, 13, 6, tzinfo=pi.NY), True, barras={}, prev={})
    assert "cierra rebote_15m SPY" in hechos and "DAY" in cli.ordenes[-1][3]
    assert cli.estado["id2"][0] == "canceled"  # primero se quitó la red
    op = next(o for o in pi.leer() if o["estrategia"] == "rebote_15m")
    assert op["red_cancelada"] == "id2" and not pi.tardia(op)


def test_al_cierre():
    nueve = datetime(2026, 12, 10, 9, 0, tzinfo=pi.NY)
    assert pi._al_cierre(nueve.replace(hour=15, minute=45), nueve.replace(hour=10, minute=5))
    assert not pi._al_cierre(nueve.replace(hour=11, minute=5), nueve.replace(hour=10, minute=5))
    assert pi._al_cierre(nueve.replace(hour=15, minute=30), nueve.replace(hour=15, minute=5))
    assert not pi._al_cierre(nueve.replace(hour=15, minute=55), nueve.replace(hour=15, minute=51))  # Alpaca ya no acepta


def test_sin_corrida_sale_con_la_red_y_no_se_cuenta(tmp_path, monkeypatch):
    """El caso del 11-dic: nadie despierta la nube hasta después del cierre."""
    monkeypatch.setattr(pi, "DIARIO", tmp_path / "d.jsonl")
    monkeypatch.setattr(pi, "RESUMEN", tmp_path / "r.md")
    monkeypatch.setattr(pi, "LATIDOS", tmp_path / "l.json")
    cli = Falso()
    pi.paso(cli, datetime(2026, 12, 10, 12, 5, tzinfo=pi.NY), True, barras={"SPY": barras([700.0, 696.0])}, prev={"SPY": 699.0})
    cli.subasta()  # la red se llena en la subasta de cierre
    n = len(cli.ordenes)
    hechos = pi.paso(cli, datetime(2026, 12, 10, 16, 51, tzinfo=pi.NY), True, barras={}, prev={})
    assert "sale con la red al cierre rebote_15m SPY" in hechos
    assert len(cli.ordenes) == n  # ninguna venta fuera de horario que quede para el lunes
    pi.paso(cli, datetime(2026, 12, 10, 16, 52, tzinfo=pi.NY), True, barras={}, prev={})
    op = next(o for o in pi.leer() if o["estrategia"] == "rebote_15m")
    assert op["salida_tipo"] == "red" and op["precio_salida"] == 707.0 and pi.tardia(op)
    assert pi.abiertas() == {}
    texto = (tmp_path / "r.md").read_text(encoding="utf-8")
    assert "| rebote_15m | 0 |" in texto and "salida tardía" in texto  # no contamina la estadística


def test_red_que_no_se_deja_cancelar_es_la_salida(tmp_path, monkeypatch):
    monkeypatch.setattr(pi, "DIARIO", tmp_path / "d.jsonl")
    monkeypatch.setattr(pi, "RESUMEN", tmp_path / "r.md")
    monkeypatch.setattr(pi.time, "sleep", lambda s: None)
    cli = Falso(cancelable=False)
    pi.paso(cli, datetime(2026, 12, 10, 12, 5, tzinfo=pi.NY), True, barras={"SPY": barras([700.0, 696.0])}, prev={"SPY": 699.0})
    n = len(cli.ordenes)
    hechos = pi.paso(cli, datetime(2026, 12, 10, 13, 6, tzinfo=pi.NY), True, barras={}, prev={})
    assert "sale con la red al cierre rebote_15m SPY" in hechos and len(cli.ordenes) == n  # nunca vende dos veces


def test_salida_tardia_historica():
    o = {"vence": "2026-12-11T14:26:31-05:00", "salida_hora": "2026-12-11T16:51:47-05:00"}
    assert pi.tardia(o)
    assert not pi.tardia({**o, "salida_hora": "2026-12-11T14:36:00-05:00"})
    assert not pi.tardia({**o, "salida_tipo": "al_cierre"})


def test_latidos(tmp_path, monkeypatch):
    monkeypatch.setattr(pi, "LATIDOS", tmp_path / "l.json")
    assert pi.aviso_latidos("2026-12-14") is None
    pi.latido(datetime(2026, 12, 11, 13, 26, tzinfo=pi.NY))
    aviso = pi.aviso_latidos("2026-12-14")
    assert "2026-12-11" in aviso and "1 de 13" in aviso
    assert pi.aviso_latidos("2026-12-11") is None  # solo mira sesiones anteriores
    for h in range(13):
        pi.latido(datetime(2026, 12, 14, 9, 35, tzinfo=pi.NY) + pi.timedelta(minutes=30 * h))
    assert pi.aviso_latidos("2026-12-15") is None


class Lavado(Falso):
    """Como Alpaca el 14-dic: rechaza una compra de mercado si ya hay una venta al cierre del mismo símbolo."""

    def submit_order(self, req):
        from alpaca.common.exceptions import APIError
        if "buy" in str(req.side).lower() and any(o[0] == req.symbol and "sell" in o[1].lower() and "CLS" in o[3]
                                                  for o in self.ordenes):
            raise APIError('{"code":40310000,"message":"potential wash trade detected. use complex orders"}')
        return super().submit_order(req)


def test_orden_rechazada_no_tumba_la_corrida(tmp_path, monkeypatch):
    monkeypatch.setattr(pi, "DIARIO", tmp_path / "d.jsonl")
    monkeypatch.setattr(pi, "RESUMEN", tmp_path / "r.md")
    cli = Lavado()
    pi.paso(cli, datetime(2026, 12, 10, 10, 5, tzinfo=pi.NY), True, barras={"SPY": barras([700.0, 700.5])}, prev={"SPY": 699.0})
    n = len(cli.ordenes)
    hechos = pi.paso(cli, datetime(2026, 12, 10, 14, 5, tzinfo=pi.NY), True,
                     barras={"SPY": barras([700.0, 696.0])}, prev={"SPY": 699.0})
    assert any(h.startswith("rechazada buy rebote_15m SPY") for h in hechos)
    assert len(cli.ordenes) == n
    assert all(o["estrategia"] != "rebote_15m" for o in pi.leer())  # sin operación fantasma
    assert (tmp_path / "d.jsonl").exists()  # la corrida guardó su estado


def test_sin_cls_cierra_con_orden_normal_a_las_1535(tmp_path, monkeypatch):
    """Lo que pasó del 14 al 18-dic: la orden al cierre caducaba y la posición quedaba de noche."""
    monkeypatch.setattr(pi, "DIARIO", tmp_path / "d.jsonl")
    monkeypatch.setattr(pi, "RESUMEN", tmp_path / "r.md")
    cli = Falso()
    pi.paso(cli, datetime(2026, 12, 10, 10, 5, tzinfo=pi.NY), True, barras={"SPY": barras([700.0, 700.5])}, prev={"SPY": 699.0})
    assert len(cli.ordenes) == 1 and "DAY" in cli.ordenes[0][3]  # solo la compra: ninguna CLS
    assert not pi.paso(cli, datetime(2026, 12, 10, 15, 5, tzinfo=pi.NY), True, barras={}, prev={})
    hechos = pi.paso(cli, datetime(2026, 12, 10, 15, 35, tzinfo=pi.NY), True,
                     barras={"SPY": barras([700.0, 696.0])}, prev={"SPY": 699.0})
    assert hechos == ["cierra dia_completo SPY"] and "DAY" in cli.ordenes[-1][3]  # y no abre nada nuevo
    op = pi.leer()[0]
    assert not pi.tardia(op) and pi.abiertas() == {}
    assert not any("CLS" in o[3] for o in cli.ordenes)


def test_sin_cls_cierre_anticipado(tmp_path, monkeypatch):
    """24-dic cierra a las 13:00: la salida tiene que ir en la corrida de las 12:35, no a las 15:35."""
    monkeypatch.setattr(pi, "DIARIO", tmp_path / "d.jsonl")
    monkeypatch.setattr(pi, "RESUMEN", tmp_path / "r.md")
    assert pi._limite(datetime(2026, 12, 24, 10, 0, tzinfo=pi.NY)) == pi.hora(12, 30)
    assert pi._limite(datetime(2026, 12, 23, 10, 0, tzinfo=pi.NY)) == pi.hora(15, 30)
    cli = Falso()
    pi.paso(cli, datetime(2026, 12, 24, 10, 5, tzinfo=pi.NY), True, barras={"SPY": barras([700.0, 700.5])}, prev={"SPY": 699.0})
    hechos = pi.paso(cli, datetime(2026, 12, 24, 12, 5, tzinfo=pi.NY), True, barras={}, prev={})
    assert not any("dia_completo" in h for h in hechos)
    hechos = pi.paso(cli, datetime(2026, 12, 24, 12, 35, tzinfo=pi.NY), True, barras={}, prev={})
    assert "cierra dia_completo SPY" in hechos and not any("CLS" in o[3] for o in cli.ordenes)
    assert pi.abiertas() == {}


def test_sin_cls_sale_en_su_corrida_aunque_llegue_unos_segundos_antes(tmp_path, monkeypatch):
    """18 al 24-dic: la corrida llegaba segundos antes del vencimiento, no vendía, y salía 30 min tarde fuera de la tabla."""
    monkeypatch.setattr(pi, "DIARIO", tmp_path / "d.jsonl")
    monkeypatch.setattr(pi, "RESUMEN", tmp_path / "r.md")
    cli = Falso()
    pi.paso(cli, datetime(2026, 12, 10, 14, 5, 40, tzinfo=pi.NY), True, barras={"SPY": barras([700.0, 696.0])}, prev={"SPY": 699.0})
    hechos = pi.paso(cli, datetime(2026, 12, 10, 15, 5, 20, tzinfo=pi.NY), True, barras={}, prev={})
    assert "cierra rebote_15m SPY" in hechos and not any(pi.tardia(o) for o in pi.leer())


def test_un_dia_de_cierre_anticipado_espera_siete_revisiones(tmp_path, monkeypatch):
    monkeypatch.setattr(pi, "LATIDOS", tmp_path / "l.json")
    assert pi.esperadas("2026-12-23") == 13 and pi.esperadas("2026-12-24") == 7
    for h in range(7):
        pi.latido(datetime(2026, 12, 24, 9, 35, tzinfo=pi.NY) + pi.timedelta(minutes=30 * h))
    assert pi.aviso_latidos("2026-12-28") is None
