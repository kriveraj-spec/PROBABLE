"""Manejar con criterio: el freno nunca se aleja, cada cambio dice su porqué y con precios al azar no aparece una ventaja."""

import numpy as np
import pandas as pd

from herramientas import labcr1 as lab
from probable import criterio as cr

SI, NO = np.ones(6, bool), np.zeros(6, bool)


def _op():
    return cr.nueva(100.0, 103.0, 98.0, 26, 0.02)


def _s(n):
    return np.arange(6) < n


def test_cada_situacion_tiene_su_respuesta():
    op = _op()
    assert cr.revisar(op, 101.0, 3, SI, 1e-4)[0] == "mantener"
    que, por = cr.revisar(op, 103.5, 5, SI, 1e-4)  # llegó con fuerza: lo deja correr
    assert que == "subir objetivo" and op["objetivo"] > 103.5 and 98 < op["freno"] < 103.5 and "fuerza" in por
    assert cr.revisar(_op(), 103.5, 5, _s(3), 1e-4)[0] == "salir"
    op = _op()
    cr.revisar(op, 102.5, 4, SI, 1e-4)  # estuvo cerca
    que, por = cr.revisar(dict(op), 101.8, 6, _s(2), 1e-4)
    assert que == "salir" and "dando la vuelta" in por
    assert cr.revisar(op, 101.8, 6, _s(3), 1e-4)[0] == "asegurar" and op["freno"] > 100
    assert cr.revisar(op, 101.8, 7, _s(3), 1e-4)[0] == "mantener"  # vende la mitad una sola vez
    assert "hoy no entraría" in cr.revisar(_op(), 99.0, 3, NO, 1e-4)[1]
    assert "tiempo" in cr.revisar(_op(), 100.2, 13, _s(2), 1e-4)[1]
    op = _op()
    assert cr.revisar(op, 101.0, 26, SI, 1e-4)[0] == "dar tiempo" and op["vence"] == 39
    assert cr.revisar(op, 101.0, 39, SI, 1e-4) == ("salir", "se le acabó el plazo")


def test_el_freno_solo_se_acerca():
    rng = np.random.default_rng(0)
    for _ in range(300):
        op, p = _op(), 100.0
        for v in range(1, 60):
            p, antes = p * np.exp(rng.normal(0, 0.006)), op["freno"]
            que, por = cr.revisar(op, p, v, rng.random(6) < 0.6, 1e-3)
            assert op["freno"] >= antes and por
            if que == "salir":
                break
            assert op["freno"] < p
        else:
            raise AssertionError("ninguna operación puede quedarse para siempre")


def test_las_senales_no_miran_adelante():
    rng = np.random.default_rng(1)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, 400)))
    v = rng.random(400)
    a = cr.senales(c * 1.01, c * 0.99, c, v, 13)
    d = c.copy()
    d[300:] *= 3
    assert (a[:300] == cr.senales(d * 1.01, d * 0.99, d, v, 13)[:300]).all()


def _mundo(semilla: int, memoria: float) -> dict:
    rng = np.random.default_rng(semilla)
    dias = pd.bdate_range("2017-01-02", "2021-12-31", tz="America/New_York")
    t = (dias.repeat(13) + pd.to_timedelta(np.tile(570 + 30 * np.arange(13), len(dias)), "min")).tz_convert("UTC")
    vs, uni = {}, {}
    for s in ("SPY", "QQQ", "IWM"):
        e, r = rng.normal(0, 0.004, len(t)), np.zeros(len(t))
        for i in range(1, len(t)):
            r[i] = memoria * r[i - 1] + e[i]
        c = 100 * np.exp(np.cumsum(r))
        vs[s], uni[s] = pd.DataFrame({"timestamp": t, "open": c, "high": c * 1.001, "low": c * 0.999, "close": c, "volume": rng.random(len(t))}), "EE. UU."
    return lab.estudio(*lab.preparar(vs, uni, {}))


def test_con_precios_al_azar_no_inventa_y_con_memoria_aprende():
    r = _mundo(3, 0.0)
    assert not any(r["pasa"].values()) and abs(r["escrito"]["contra_ciego"]) < 15
    assert _mundo(4, 0.35)["aprendido"]["contra_ciego"] > 0
