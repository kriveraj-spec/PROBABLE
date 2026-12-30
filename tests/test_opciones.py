"""LAB-CR2: en cada revisión se escoge la mejor opción, y sin diferencia clara se sigue con el plan."""

from datetime import timedelta
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from herramientas import labcr1
from herramientas import labcr2 as lab
from probable import mercados as mk
from probable import opciones as op


def _v(pb, t=5.0, n=500):
    return {"pb": pb, "t": t, "n": n}


def test_sin_casos_sigue_con_el_plan():
    assert op.escoger({}, "corta", 3) == ("dejar", {})


def test_escoge_la_que_mas_dejo():
    assert op.escoger({"corta": {"3": {"sacar": _v(5), "correr": _v(9)}}}, "corta", 3)[0] == "correr"


@pytest.mark.parametrize("v", [_v(9, t=2.9), _v(9, n=99), _v(-4)])
def test_una_diferencia_dudosa_no_cambia_el_plan(v):
    assert op.escoger({"corta": {"3": {"sacar": v}}}, "corta", 3)[0] == "dejar"


def test_cada_situacion_tiene_su_numero():
    a = [op.celda(x, f, t) for x in (-1, -0.1, 0.1, 0.5, 0.9, 1.2) for f in (0, 2, 3, 4, 6) for t in (0.1, 0.5, 0.9)]
    assert sorted(int(x) for x in a) == list(range(op.CELDAS))


@pytest.mark.parametrize("que", ["cuidar", "correr"])
def test_el_freno_nunca_se_aleja(que):
    assert op.cambiar(que, 100.0, 0.02, 104.0, 99.9)[1] == 99.9
    assert 95.0 < op.cambiar(que, 100.0, 0.02, 104.0, 95.0)[1] < 100.0


def test_dejar_correr_aleja_el_objetivo():
    assert op.cambiar("correr", 105.0, 0.02, 104.0, 95.0)[0] > 105.0


def test_la_razon_se_dice_con_sus_casos():
    assert "1.500 operaciones" in op.porque("sacar", _v(6, n=1500))


def _camino(c, spy=None):
    """Una operación de juguete que entra en la vela 0 a 100."""
    c = np.array(c, float)
    ej = np.append(c[1:], np.nan)
    d = {"c": c, "ej": ej, "S": np.zeros((len(c), 6), bool), "rota": {"x": np.zeros(len(c), bool)}, "spy": np.full(len(c), 1.0) if spy is None else np.array(spy, float)}
    return SimpleNamespace(simbolo="A", plazo="corta", lectura="x", t0=0, precio=100.0, normal=0.02), d


def test_sacarla_antes_vale_lo_que_se_deja_de_perder_y_lo_que_hizo_spy():
    _, d = _camino([100, 100, 98, 95, 95], spy=[1, 1, 1.01, 1.01, 1.01])
    assert lab.vale(d, 0, 2) == pytest.approx(np.log(100 / 95) + np.log(1.01))


def test_escoger_sacar_sale_en_esa_vela():
    o, d = _camino([100, 99.5] + [99.5] * 40)
    o.t1 = 20
    c = int(lab.camino(o, d, d["S"])[0])
    assert lab.manejar(o, d, d["S"], {"corta": {str(c): {"sacar": _v(9)}}}) == (1, ["sacar"])


def test_sin_tabla_sale_donde_dice_el_plan():
    o, d = _camino([100, 99.5] + [99.5] * 40)
    o.t1 = 20
    assert lab.manejar(o, d, d["S"], {}) == (20, [])


def test_correr_puede_seguir_despues_del_objetivo():
    obj, _ = mk.niveles(100.0, 0.02)
    o, d = _camino([100, obj + 0.1, obj + 0.2] + [obj + 0.2] * 40)
    o.t1 = 1
    c = int(lab.camino(o, d, d["S"])[0])
    assert lab.manejar(o, d, d["S"], {"corta": {str(c): {"correr": _v(9)}}})[0] > 1


def test_el_freno_no_se_discute():
    _, fre = mk.niveles(100.0, 0.02)
    o, d = _camino([100, fre - 0.1] + [fre] * 40)
    o.t1 = 1
    c = int(lab.camino(o, d, d["S"])[0])
    assert lab.manejar(o, d, d["S"], {"corta": {str(c): {"correr": _v(9), "cuidar": _v(9)}}}) == (1, [])


def _mundo(semilla, memoria):
    rng = np.random.default_rng(semilla)
    dias = pd.bdate_range("2018-01-02", "2024-12-31", tz="America/New_York")
    t = (dias.repeat(13) + pd.to_timedelta(np.tile(570 + 30 * np.arange(13), len(dias)), "min")).tz_convert("UTC")
    vs = {}
    for s in ("SPY", "QQQ", "IWM"):
        r = pd.Series(rng.normal(0, 0.004, len(t))).ewm(alpha=1 - memoria, adjust=False).mean().to_numpy() if memoria else rng.normal(0, 0.004, len(t))
        c = 100 * np.exp(np.cumsum(r))
        vs[s] = pd.DataFrame({"timestamp": t, "open": c, "high": c * 1.001, "low": c * 0.999, "close": c, "volume": rng.random(len(t))})
    ops, datos = labcr1.preparar(vs, dict.fromkeys(vs, "EE. UU."), {})
    lab.con_spy(datos, vs)
    return lab.estudio(ops, datos)


def test_con_precios_al_azar_no_pasa_y_casi_no_se_aparta_del_plan():
    r = _mundo(3, 0.0)
    assert not r["pasa"] and len(r["situaciones"]) <= 8


def test_con_precios_que_siguen_su_rumbo_aprende_a_escoger():
    r = _mundo(4, 0.6)
    assert r["contra_plan"] > 0 and r["situaciones"] and "LAB-CR2" in lab.informe(r)


# ---------------------------------------------------------------- en vivo, en la cuenta simulada
def _abierta(**k):
    return {"id": "a", "simbolo": "SPY", "lectura": "tendencia", "plazo": "corta", "precio": 100.0, "objetivo": 104.0, "freno": 98.0, "vence": 26,
            "maneja": "opciones", "cerrada": None} | k


def _tabla_para(o, precio, velas, fuerza, que):
    return {o["plazo"]: {str(op.situacion(o, precio, velas, fuerza)): {que: _v(8)}}}


def test_sacar_devuelve_el_motivo_con_su_evidencia():
    o = _abierta()
    m = op.decidir(o, 100.5, 5, False, 3, _tabla_para(o, 100.5, 5, 3, "sacar"), 600.0, "h1")
    assert "8 pb" in m and o["opciones"][-1]["que"] == "sacar"


def test_si_la_venta_no_se_lleno_lo_vuelve_a_pedir():
    o = _abierta()
    m = op.decidir(o, 100.5, 5, False, 3, _tabla_para(o, 100.5, 5, 3, "sacar"), 600.0, "h1")
    assert op.decidir(o, 100.5, 6, False, 3, {}, 600.0, "h2") == m


def test_a_ciegas_solo_vale_el_plan():
    o = _abierta()
    t = _tabla_para(o, 100.5, 5, 3, "sacar")
    assert op.decidir(o, 100.5, 5, False, None, t, 600.0, "h1") is None
    assert op.decidir(o, 97.0, 5, False, None, t, 600.0, "h1") == "tocó su freno"


def test_correr_pasa_de_largo_el_objetivo_y_anota_que_hizo_el_plan():
    o = _abierta()
    assert op.decidir(o, 104.1, 5, False, 6, _tabla_para(o, 104.1, 5, 6, "correr"), 600.0, "h1") is None
    assert o["objetivo"] > 104.1 and o["freno"] > 98 and o["segun_plan"] == {"precio": 104.1, "hora": "h1", "motivo": "llegó a su objetivo", "spy": 600.0}


def test_el_plan_se_sigue_anotando_despues_de_sacarla():
    o = _abierta(cerrada="h1", plan={"objetivo": 104.0, "freno": 98.0})
    op.segun_plan(o, 101.0, 6, False, 601.0, "h2")
    assert "segun_plan" not in o
    op.segun_plan(o, 97.5, 7, False, 602.0, "h3")
    assert o["segun_plan"]["motivo"] == "tocó su freno"


def test_el_marcador_descuenta_lo_que_hizo_spy():
    o = _abierta(cerrada="h1", precio_salida=100.7, precio_vela=101.0, spy_sale=600.0, usd_entrada=10, segun_plan={"precio": 98.0, "hora": "h3", "motivo": "x", "spy": 606.0})
    m = op.marcador([o, _abierta()])
    assert m["casos"] == 1 and m["contra_plan"] == pytest.approx(1e4 * (np.log(101 / 98) + np.log(606 / 600)), abs=0.1)


def test_si_no_se_aparto_del_plan_la_diferencia_es_cero():
    o = _abierta()
    assert op.decidir(o, 97.0, 5, False, 3, {}, 600.0, "h1") == "tocó su freno"
    assert op.marcador([o | {"cerrada": "h1", "precio_salida": 96.8}])["contra_plan"] == 0


def test_cuenta_en_simple_lo_que_decidio():
    o = _abierta(cerrada="h1", precio_salida=100.7, precio_vela=101.0, spy_sale=600.0, segun_plan={"precio": 98.0, "hora": "h3", "motivo": "x", "spy": 606.0})
    assert "siempre seguí el plan" in " ".join(op.contar([_abierta()]))
    assert "Todavía" in " ".join(op.contar([_abierta()])) and "1 operación" in " ".join(op.contar([o]))
    assert op.contar([]) == []


def test_un_tercio_de_las_nuevas_de_bolsa_y_ninguna_coin():
    ids = [f"{i:010x}" for i in range(3000)]
    assert 900 < sum(op.le_toca(i, "SPY", "tendencia") for i in ids) < 1100
    assert not any(op.le_toca(i, "BTC/USD", "tendencia") or op.le_toca(i, "SPY", "moneda") for i in ids)


def test_mientras_la_venta_espera_se_sigue_anotando_el_plan():
    o = _abierta()
    op.decidir(o, 100.5, 5, False, 3, _tabla_para(o, 100.5, 5, 3, "sacar"), 600.0, "h1")
    op.decidir(o, 97.0, 6, False, 3, {}, 600.0, "h2")
    assert o["segun_plan"]["hora"] == "h2" and o["precio_vela"] == 100.5


@pytest.mark.parametrize(("velas", "rota"), [(26, False), (5, True)])
def test_correr_no_pasa_por_encima_del_plazo_ni_del_grafico(velas, rota):
    o = _abierta()
    assert op.decidir(o, 104.1, velas, rota, 6, _tabla_para(o, 104.1, velas, 6, "correr"), 600.0, "h1") == "llegó a su objetivo"


def test_en_el_estudio_correr_tampoco_pasa_por_encima_del_grafico():
    obj, _ = mk.niveles(100.0, 0.02)
    o, d = _camino([100, obj + 0.1, obj + 0.2] + [obj + 0.2] * 40)
    d["rota"]["x"][1], o.t1 = True, 1
    c = int(lab.camino(o, d, d["S"])[0])
    assert lab.manejar(o, d, d["S"], {"corta": {str(c): {"correr": _v(9)}}}) == (1, [])


def test_lo_que_se_aprende_no_usa_precios_del_examen():
    _, d = _camino([100.0] * 60)
    d["dia"] = np.array([lab.EXAMEN - timedelta(days=40 - i) for i in range(60)])
    ops = pd.DataFrame([{"simbolo": "A", "plazo": "corta", "t0": t, "t1": t + 2} for t in (5, 12, 13, 20)])
    assert lab.antes_del_examen(ops, {("A", "corta"): d}).tolist() == [True, True, False, False]
