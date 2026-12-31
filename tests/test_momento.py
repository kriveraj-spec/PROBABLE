"""PROBABLE junta el tiempo con el criterio: en qué momento está cada operación abierta y por qué se queda o se retira."""

import json
from datetime import timedelta

import numpy as np
import pandas as pd
import pytest

from herramientas import casos
from herramientas import criterio_vivo as cv
from probable import momento as mo


@pytest.mark.parametrize(("camino", "fuerza", "gastado", "caso"), [
    (0.7, 3, 0.2, "llegando"), (0.7, 3, 0.8, "llegando justo"), (-0.6, 5, 0.1, "por retirarse"), (0.3, 5, 0.7, "sin tiempo"),
    (-0.2, 1, 0.2, "fallando"), (-0.2, 4, 0.2, "en contra pero viva"), (0.2, 5, 0.5, "demorada pero sana"), (0.2, 2, 0.5, "estancada"),
    (0.2, 3, 0.1, "en camino")])
def test_distingue_los_momentos(camino, fuerza, gastado, caso):
    assert mo.momento(camino, fuerza, gastado) == caso


def _tabla(caso="estancada", **k):
    x = {"n": 1500, "p": {"objetivo": 0.04, "freno": 0.16, "plazo": 0.2, "grafico": 0.6}, "quedan": 8, "pb": 3.0, "t": 0.9, "confirma": True}
    return {f"{caso}|corta": x | k}


def test_dice_que_suele_pasar_y_por_que_se_queda():
    t = mo.explicar("estancada", "corta", _tabla(), cripto=False)
    assert "4 llegaron" in t and "4 horas" in t and "me quedo" in t


def test_si_lo_aprendido_no_se_repitio_despues_no_da_cifras():
    t = mo.explicar("estancada", "corta", _tabla(confirma=False), cripto=False)
    assert "de cada 100" not in t


def test_en_coins_no_usa_lo_medido_en_bolsa():
    t = mo.explicar("estancada", "corta", _tabla(), cripto=True)
    assert "de cada 100" not in t and "coins" in t


def test_el_tiempo_se_dice_en_horas_o_dias_de_mercado():
    assert mo.tiempo(3, False) == "1 hora y media de mercado"
    assert mo.tiempo(1, False) == "media hora de mercado"
    assert mo.tiempo(39, False) == "3 días de mercado"
    assert mo.tiempo(96, True) == "2 días"


def _datos(c, rota=()):
    c = np.array(c, float)
    r = np.zeros(len(c), bool)
    r[list(rota)] = True
    return {"c": c, "ej": np.append(c[1:], np.nan), "S": np.zeros((len(c), 6), bool), "rota": {"x": r}, "spy": np.ones(len(c))}


def test_al_aprender_cada_operacion_cuenta_una_vez_por_momento_y_dice_como_acabo():
    d = _datos([100, 99.8, 99.8, 99.8, 99.0, 99.0, 99.0], rota=(4,))
    ops = pd.DataFrame([{"simbolo": "A", "plazo": "corta", "lectura": "x", "t0": 0, "t1": 4, "precio": 100.0, "normal": 0.02, "fecha": pd.Timestamp("2020-01-02").date()}])
    f = casos.filas(ops, {("A", "corta"): d})
    assert f.caso.tolist() == ["fallando"] and f.final.tolist() == ["grafico"] and f.quedan.tolist() == [3]


def test_confirma_solo_si_se_repite_despues():
    def f(p, n=600):
        fin = np.where(np.arange(n) < p * n, "objetivo", "grafico")
        return pd.DataFrame({"plazo": "corta", "caso": "estancada", "final": fin, "quedan": 5, "mas": 0.0, "fecha": pd.bdate_range("2018-01-01", periods=n).date})
    assert casos.resumir(f(0.10), f(0.12))["estancada|corta"]["confirma"]
    assert not casos.resumir(f(0.10), f(0.30))["estancada|corta"]["confirma"]
    assert not casos.resumir(f(0.10), f(0.10, 50))["estancada|corta"]["confirma"]


def test_en_vivo_mira_tambien_las_que_maneja_probable_y_se_puede_guardar():
    base = 100 * np.exp(np.cumsum(np.random.default_rng(2).normal(0, 0.002, 900)))
    t = pd.date_range("2026-12-01", periods=900, freq="30min", tz="UTC")
    v = pd.DataFrame({"timestamp": t, "open": base, "high": base * 1.001, "low": base * 0.999, "close": base, "volume": 1.0})
    p = base[-6]
    o = {"id": "a", "simbolo": "SPY", "grupo": "EE. UU.", "lectura": "tendencia", "plazo": "corta", "abierta": t[-6].isoformat(), "vela": t[-6].isoformat(),
         "precio": p, "objetivo": p * 1.05, "freno": p * 0.97, "vence": 26, "tarda": 9, "cerrada": None, "maneja": "opciones"}
    otras = [o | {"id": "b", "control": True}, o | {"id": "c", "cerrada": "x"}]
    m = cv.momentos([o, *otras], {"SPY": v}, t[-1].to_pydatetime() + timedelta(minutes=30))
    assert [x["id"] for x in m] == ["a"] and m[0]["momento"] in mo.MOMENTOS and m[0]["velas"] == 5 and m[0]["paso"] is None
    assert json.loads(json.dumps(m)) == m


def test_cuenta_los_momentos_en_simple():
    ops = [{"simbolo": "AMD", "lectura": "tendencia", "plazo": "corta", "momento": "por retirarse", "velas": 5, "vence": 26, "camino": -0.7, "al_freno_pct": -0.4, "al_objetivo_pct": 3.0},
           {"simbolo": "SPY", "lectura": "tendencia", "plazo": "corta", "momento": "en camino", "velas": 2, "vence": 26, "camino": 0.1, "al_freno_pct": -2.0, "al_objetivo_pct": 2.0}]
    x = " ".join(mo.contar(ops, _tabla("por retirarse")))
    assert "AMD" in x and "por retirarse 1" in x and "en camino 1" in x and "freno" in x
    assert mo.contar([], {}) == []


def test_la_que_ya_paso_su_freno_se_dice_que_sale_en_la_proxima_revision():
    o = {"simbolo": "HYG", "lectura": "rebote", "plazo": "corta", "momento": "por retirarse", "velas": 5, "vence": 26, "camino": -1.1, "al_freno_pct": 0.1, "al_objetivo_pct": 0.5, "paso": "su freno"}
    x = " ".join(mo.contar([o], _tabla("por retirarse")))
    assert "HYG ya pasó su freno" in x and "próxima revisión" in x and "me quedo" not in x


def test_casi_tocar_el_freno_no_es_pasarlo():
    o = {"objetivo": 110.0, "freno": 99.999, "vence": 26}
    assert mo.paso(o, 100.0, 5) is None and mo.paso(o, 99.999, 5) == "su freno" and mo.paso(o, 110.0, 5) == "su objetivo" and mo.paso(o, 100.0, 26) == "su plazo"


def test_con_los_momentos_el_criterio_en_sombra_se_resume_en_una_linea():
    from probable import criterio as cr
    f = {"simbolo": "BAT/USD", "lectura": "tendencia", "plazo": "larga", "sigue_abierta": True, "avance": -0.5, "pasos": [{"que": "salir", "por": "hoy no entraría aquí"}]}
    assert "BAT/USD" in " ".join(cr.contar({"ops": [f]})) and "BAT/USD" not in " ".join(cr.contar({"ops": [f], "momentos": ["x"]}))


def test_la_pregunta_de_rivera_se_entiende():
    from probable import mente
    for q in ("conoces el factor tiempo?", "cuando retirarte respecto a las perdidas", "cuando te retiras de una operacion", "cuanto tiempo le das a cada operacion"):
        assert mente.intencion(q) == "criterio", q
