from datetime import date

import numpy as np
import pandas as pd
import pytest

from herramientas import labgb1
from probable import gimnasio as gm
from probable import practica_ciega as pc


def barras(activos=("SPY", "TLT", "AAPL", "GLD"), ini="2016-01-04", fin="2022-12-30", semilla=0):
    f = pd.bdate_range(ini, fin)
    rng = np.random.default_rng(semilla)
    out = []
    for a in activos:
        c = 100 * np.cumprod(1 + rng.normal(0, 0.01, len(f)))
        o = c * (1 + rng.normal(0, 0.003, len(f)))
        out.append(pd.DataFrame({"symbol": a, "timestamp": f.tz_localize("America/New_York").tz_convert("UTC"), "open": o,
                                 "high": np.maximum(o, c) * (1 + abs(rng.normal(0, 0.004, len(f)))),
                                 "low": np.minimum(o, c) * (1 - abs(rng.normal(0, 0.004, len(f)))),
                                 "close": c, "volume": rng.integers(1e6, 2e6, len(f)).astype(float)}))
    return pd.concat(out, ignore_index=True)


@pytest.fixture(scope="module")
def datos():
    return pc.preparar(barras())


def op(velas, lado, plan, atr=1.0, costo=0.0):
    o, h, lo, c = (np.array(x, float) for x in zip((100, 100, 100, 100), *velas, *[(100, 100, 100, 100)] * 25, strict=True))
    r, dura, _ = pc.operar(o, h, lo, c, np.full(len(o), atr), lado, plan, costo)
    return round(float(r[0]), 6), int(dura[0])


def test_operar_a_mano():
    corto = pc.PLANES[1]  # stop 1, objetivo 1,5
    assert op([(100, 101.6, 99.5, 101)], 1, corto) == (1.5, 1)
    assert op([(100, 101.6, 98.9, 101)], 1, corto) == (-1.0, 1)  # caben los dos: cuenta el stop
    assert op([(100, 100.5, 99.5, 100), (97, 98, 96, 97)], 1, corto) == (-3.0, 2)  # abre más allá del stop
    assert op([(100, 100.5, 98.4, 99)], -1, corto) == (1.5, 1)
    assert op([(100, 100.5, 99.5, 100.2), (100, 100.5, 99.5, 100.4)], 1, pc.PLANES[0]) == (0.2, 2)  # vence a las 2 sesiones
    assert op([(100, 101.6, 99.5, 101)], 1, corto, costo=0.001) == (1.4, 1)
    sube = [(100, 104, 99.9, 104), (104, 108, 104, 108), (108, 108, 105, 106)]
    assert op(sube, 1, pc.PLANES[3]) == (2.2, 3)  # con el cierre en 108 el stop subió a 105,5


def test_cambiar_el_futuro_no_cambia_lo_que_lee_ni_lo_que_decide():
    b = barras(fin="2019-12-31")
    corte = pd.Timestamp("2019-03-01", tz="America/New_York")
    otro = b.copy()
    despues = otro.timestamp > corte
    otro.loc[despues, ["open", "high", "low", "close"]] *= np.linspace(1.1, 3, despues.sum())[:, None]
    otro.loc[despues, "volume"] *= 5
    p, q = pc.preparar(b), pc.preparar(otro)
    antes = p.d.fechas[p.d.sesion] <= np.datetime64("2019-03-01")
    assert np.allclose(p.d.F[antes], q.d.F[antes])
    todo = np.arange(len(p.d.fechas))
    x, y = (gm.vivir(z.d, todo, gm.columnas(z.d, "todo"), 0.9999, 200.0) for z in (p, q))
    assert np.allclose(x[1][antes[x[0]]], y[1][antes[y[0]]])


def test_fechas_en_su_sesion():
    ses = pd.bdate_range("2024-01-01", "2024-06-28")
    c = pd.DataFrame({"SPY": np.linspace(100, 130, len(ses)), "TLT": np.linspace(100, 90, len(ses))}, index=ses)
    cal = {"empleo": [date(2024, 5, 3)], "fomc": [date(2024, 5, 1)], "subasta_larga": [date(2024, 5, 9)], "fin_mes": [date(2024, 5, 31)]}
    f = pc.fechas(c, cal)
    assert f.index[f.empleo_acc > 0].tolist() == [pd.Timestamp("2024-05-01")] and (f.empleo_bono == -f.empleo_acc).all()
    assert f.index[f.fed_acc > 0].tolist() == [pd.Timestamp("2024-04-29")]
    assert f.index[f.subasta_bono < 0].tolist() == [pd.Timestamp("2024-05-02")]
    assert f.fin_mes_acc["2024-05-24"] == -1 and f.fin_mes_bono["2024-05-24"] == 1  # las acciones iban ganando


def test_una_operacion_por_activo_y_sin_puntos_por_azar(datos):
    filas = np.arange(len(datos.d.F))
    ops = pc.seguir(datos, filas, datos.d.sesion, np.zeros(len(filas), int), np.zeros(len(filas)))
    for _, x in ops.groupby("activo"):
        assert (x.paso.to_numpy()[1:] >= (x.paso + x.dura).to_numpy()[:-1]).all()
    todas = pd.DataFrame({"activo": datos.d.activo, "col": 0, "R": datos.d.R[:, 0]}).dropna()
    assert abs((todas.R - pc.comparar(datos, todas, filas)).mean()) < 1e-9  # entrar siempre no suma sobre un día cualquiera


def test_la_vida_no_toca_2022(datos):
    c = pc.DEFECTO
    r = pc.vida(datos, c, np.random.default_rng(1))
    x = pc.Datos(datos.d, datos.dura, datos.riesgo)
    x.d = gm.Datos(**{**datos.d.__dict__, "R": np.where((datos.d.fechas[datos.d.sesion] >= np.datetime64("2022-01-01"))[:, None], 99.0, datos.d.R)})
    assert pc.vida(x, c, np.random.default_rng(1)) == r and r["ops"] > 0


def test_aprende_si_hay_algo_que_aprender(datos):
    """Con una lectura que sí anticipa el resultado, el que aprende gana y el veredicto lo ve."""
    k = datos.d.nombres.index("tv_supertrend")
    lado = np.array([s for s, _ in pc.COLUMNAS])
    R = datos.d.R + 0.4 * datos.d.F[:, [k]] * lado
    d = gm.Datos(**{**datos.d.__dict__, "R": R, "Y": np.clip(R, -5, 5)})
    p = pc.Datos(d, datos.dura, datos.riesgo)
    assert labgb1.veredicto(labgb1.medir(pc.examen(p, ("TradingView", 0.99995, 200.0, 0.0))))["pasa"]


def test_estudio_corto_de_punta_a_punta(datos, monkeypatch):
    spy = pd.Series(np.linspace(100, 110, len(datos.d.fechas)), index=pd.DatetimeIndex(datos.d.fechas))
    r = labgb1.estudio(datos, spy, vidas=16, repaso=4, minutos=2)
    assert r["vidas"] == 16 and r["ops"] > 0
    assert ("examen" in r) == ("## Cortes del examen" in labgb1.informe(r))
    r["repaso"]["elegida"] |= {"nota": 1.0, "error": 0.1}
    monkeypatch.setattr(labgb1, "repasar", lambda *a: r["repaso"]["elegida"])
    assert "Cortes del examen" in labgb1.informe(labgb1.estudio(datos, spy, vidas=8, repaso=4, minutos=2))


def test_cuenta():
    ops = pd.DataFrame({"sesion": [1, 1, 3], "dura": [2, 1, 1], "R": [1.0, -1.0, 2.0], "espera": [2.0, 1.0, 1.0], "riesgo": [0.01, 0.5, 0.05]})
    r = pc.cuenta(ops, 5, puestos=1)
    # la segunda no cabe; la primera cierra en 3 y deja sitio a la tercera
    assert r["tomadas"] == 2 and np.isclose(r["final"], 10000 * (1 + 0.10 * 0.01) * (1 + 0.005 * 2))


def test_ninguna_vida_repite_dias_ni_junta_tramos_vecinos():
    for n in (1500, 700, 30):
        ini = np.sort(gm.tramos(n, np.random.default_rng(n)))
        assert (np.diff(ini) >= 2 * gm.BLOQUE).all() and ini[-1] + gm.BLOQUE <= n
    assert len(gm.tramos(1300, np.random.default_rng(0))) == gm.BLOQUES
