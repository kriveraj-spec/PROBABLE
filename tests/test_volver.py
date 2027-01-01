"""LAB-SV1: salirse cuando el gráfico se pone en contra y volver a entrar cuando vuelve a apoyar."""

from types import SimpleNamespace

import numpy as np
import pytest

from herramientas import labsv1 as lab
from probable import volver as vo

R = vo.Regla(sale=1, vuelve=4, perdiendo=True, siempre=False)


def _caso(c, rota=(), lado=0.0001):
    c = np.array(c + [c[-1]] * (40 - len(c)), float)
    z = [t in rota for t in range(len(c))]
    d = {"c": c, "ej": np.append(c[1:], np.nan), "spy": np.ones(len(c)), "lado": lado, "lrota": {"x": z}}
    d |= {"lc": c.tolist(), "lej": d["ej"].tolist()}
    return SimpleNamespace(simbolo="A", plazo="corta", lectura="x", t0=0, precio=100.0, normal=0.02), d


def test_sale_con_el_grafico_en_contra_y_vuelve_cuando_apoya():
    o, d = _caso([100, 100, 99, 98.5, 99, 101, 104])
    assert lab.tramos(o, d, [6, 6, 1, 1, 4, 6, 6] + [6] * 33, R) == [(0, 2), (4, 6)]


def test_sin_dudas_es_el_plan():
    o, d = _caso([100, 101, 102, 104])
    assert lab.tramos(o, d, [6] * 40, R) == [(0, 3)]


def test_ganando_no_se_sale_si_la_regla_pide_ir_perdiendo():
    o, d = _caso([100, 101, 101, 104])
    F = [6, 1, 1, 6] + [6] * 36
    assert lab.tramos(o, d, F, R) == [(0, 3)]
    assert lab.tramos(o, d, F, R._replace(perdiendo=False))[0] == (0, 1)


def test_despues_del_freno_solo_vuelve_la_regla_que_lo_permite():
    o, d = _caso([100, 97, 98, 99, 104])
    assert lab.tramos(o, d, [6] * 40, R) == [(0, 1)]
    assert lab.tramos(o, d, [6] * 40, R._replace(siempre=True)) == [(0, 1), (2, 4)]


def test_la_vuelta_estrena_freno():
    o, d = _caso([100, 99, 99, 97.5, 97.5, 104])  # 97,5 está bajo el freno viejo (98,02)
    x = lab.tramos(o, d, [6, 1, 0, 4, 6, 6] + [6] * 34, R)
    assert x == [(0, 1), (3, 5)]


def test_no_vuelve_con_el_grafico_roto_ni_si_lo_que_falta_no_paga():
    assert not vo.vuelve(R, 6, 100.0, 103.0, True, 0.0001)
    assert not vo.vuelve(R, 6, 100.0, 103.0, False, 0.01) and vo.vuelve(R, 4, 100.0, 103.0, False, 0.0001)


def test_hay_un_tope_de_vueltas_y_se_acaba_con_el_plazo():
    o, d = _caso([100] + [99, 99.5] * 20)
    x = lab.tramos(o, d, [6] + [1, 6] * 20, R._replace(perdiendo=False))
    assert len(x) == 1 + vo.VUELTAS and x[-1][1] <= 26


def test_cada_vuelta_paga_su_ida_y_vuelta_y_la_de_spy():
    _, d = _caso([100] * 10, lado=0.001)
    assert lab.deja(d, [(0, 2), (4, 6)], 0.0005) == pytest.approx(-2 * 0.0015)
    assert lab.deja(d, [(0, 2)], 0.0005) == 0


# ---------------------------------------------------------------- en vivo, en la cuenta simulada
L = 0.0001


def _idea(**k):
    return {"id": "a", "simbolo": "SPY", "grupo": "EE. UU.", "lectura": "tendencia", "plazo": "corta", "precio": 100.0, "objetivo": 103.0, "freno": 98.0,
            "vence": 26, "maneja": "volver", "cerrada": None, "usd_entrada": 500.0, "cantidad": 5.0, "entra_vela": 100.0, "spy_entra": 600.0} | k


def _salio(**k):
    o = _idea()
    assert vo.decidir(o, 99.0, 5, 5, False, 1, R, 600.0, "h1").startswith(vo.DUDA)
    return o | {"cerrada": "h1", "por_que_cerro": o["vender"]} | k


def test_en_vivo_sale_por_duda_y_sin_grafico_manda_el_plan():
    assert vo.decidir(_idea(), 99.0, 5, 5, False, None, R, 600.0, "h1") is None
    assert vo.decidir(_idea(), 97.0, 5, 5, False, None, R, 600.0, "h1") == "tocó su freno"
    assert vo.decidir(_idea(), 101.0, 5, 5, False, 1, R, 600.0, "h1") is None  # va ganando


def test_en_vivo_si_la_venta_no_se_lleno_la_vuelve_a_pedir():
    o = _idea()
    m = vo.decidir(o, 99.0, 5, 5, False, 1, R, 600.0, "h1")
    assert vo.decidir(o, 101.0, 6, 6, False, 6, R, 600.0, "h2") == m and o["precio_vela"] == 99.0


def test_en_vivo_vuelve_con_el_objetivo_y_el_plazo_que_quedan():
    o = _salio()
    x = vo.volver([o], o, 99.5, 8, False, 5, R, L)
    assert x["objetivo"] == 103.0 and x["vence"] == 18 and x["idea"] == "a" and x["vuelta"] == 1 and x["freno"] == pytest.approx(99.5 * np.exp(-np.log(1.03) / 1.5))


@pytest.mark.parametrize(("fuerza", "velas", "rota"), [(3, 8, False), (None, 8, False), (5, 26, False), (5, 8, True), (5, 5, False)])
def test_en_vivo_no_vuelve_sin_apoyo_sin_plazo_roto_o_en_la_misma_vela(fuerza, velas, rota):
    o = _salio()
    assert vo.volver([o], o, 99.5, velas, rota, fuerza, R, L) is None


def test_en_vivo_no_vuelve_si_ya_esta_dentro_ni_mas_de_tres_veces():
    o = _salio()
    v = _idea(id="b", idea="a", vuelta=1)
    assert vo.volver([o, v], o, 99.5, 8, False, 5, R, L) is None
    cerradas = [_salio(id=i, idea="a", vuelta=j + 1) for j, i in enumerate("bcd")]
    assert vo.volver([o, *cerradas], o, 99.5, 8, False, 5, R, L) is None


def test_en_vivo_tras_el_freno_solo_si_la_regla_lo_permite_y_tras_el_objetivo_nunca():
    o = _idea(cerrada="h1", por_que_cerro="tocó su freno", salio_en=5)
    assert vo.volver([o], o, 99.5, 8, False, 5, R, L) is None and vo.volver([o], o, 99.5, 8, False, 5, R._replace(siempre=True), L)
    assert vo.volver([o], o | {"por_que_cerro": "llegó a su objetivo"}, 99.5, 8, False, 5, R._replace(siempre=True), L) is None


def test_el_marcador_suma_los_tramos_y_cobra_la_vuelta():
    plan = {"precio": 103.0, "hora": "h9", "motivo": "x", "spy": 600.0}
    o = _salio(segun_plan=plan, costo_vuelta=0.0004)
    v = _idea(id="b", idea="a", vuelta=1, entra_vela=98.5, precio_vela=103.0, spy_sale=600.0, cerrada="h9", por_que_cerro="llegó a su objetivo")
    m = vo.marcador([o, v])
    assert m["casos"] == m["volvio"] == 1
    assert m["contra_plan"] == pytest.approx(1e4 * (np.log(99 / 100) + np.log(103 / 98.5) - np.log(1.03) - 0.0004), abs=0.1)
    assert vo.marcador([o, v | {"cerrada": None}])["casos"] == 0  # sigue dentro
    assert vo.marcador([_salio()])["casos"] == 0  # falta saber qué hizo el plan


def test_cuenta_en_simple_las_salidas_y_las_vueltas():
    o = _salio()
    x = " ".join(vo.contar([o, _idea(id="b", idea="a", vuelta=1, abierta="h2")]))
    assert "1 idea" in x and "me salí 1 vez" in x and "volví 1" in x and vo.contar([]) == []


def test_un_tercio_distinto_del_de_opciones_y_ninguna_coin():
    from probable import opciones as op
    ids = [f"{i:010x}" for i in range(3000)]
    mias = [i for i in ids if vo.le_toca(i, "SPY", "tendencia")]
    assert 900 < len(mias) < 1100 and not any(op.le_toca(i, "SPY", "tendencia") for i in mias)
    assert not any(vo.le_toca(i, "BTC/USD", "tendencia") or vo.le_toca(i, "SPY", "moneda") for i in ids)
