import json
from datetime import date

import numpy as np
import pandas as pd

from herramientas import labfd1 as fd


def _ses(a="2016-01-04", z="2024-12-31"):
    return [d.date() for d in pd.bdate_range(a, z)]


def _precio(ses, semilla=0):
    return np.exp(np.cumsum(np.random.default_rng(semilla).normal(0, 0.01, len(ses))))


def test_fines_de_mes():
    ses = _ses("2023-01-30", "2023-03-31")
    assert [ses[i] for i in fd.fines_de_mes(ses)] == [date(2023, 1, 31), date(2023, 2, 28), date(2023, 3, 31)]


def test_ninguna_senal_mira_despues_de_entrar():
    ses = _ses()
    p, q = _precio(ses), _precio(ses, 1)
    generadores = [lambda a, b: fd.f1_divisas(ses, a), lambda a, b: fd.f4_efectivo(ses, a),
                   lambda a, b: fd.f5_paises(ses, a, b, "EFA")]
    for gen in generadores:
        ev = gen(p, q)[50]
        p2, q2 = p.copy(), q.copy()
        p2[ev["entra"] + 1:] *= np.linspace(1, 9, len(p2) - ev["entra"] - 1)
        q2[ev["entra"] + 1:] *= np.linspace(1, 0.1, len(q2) - ev["entra"] - 1)
        assert gen(p2, q2)[50] == ev


def test_efectivo_sigue_la_regla_de_liquidacion():
    ses = _ses()
    largo = {ev["fecha"]: ev["sale"] - ev["entra"] for ev in fd.f4_efectivo(ses, _precio(ses))}
    assert largo[date(2017, 8, 31)] == 4 and largo[date(2017, 9, 29)] == 3
    assert largo[date(2024, 4, 30)] == 3 and largo[date(2024, 5, 31)] == 2


def test_gas_omite_semanas_con_feriado():
    ses = _ses()
    dias = {ses[i] for i in fd.jueves_de_gas(ses)}
    assert date(2023, 11, 16) in dias
    assert not dias & {date(2023, 11, 23), date(2019, 7, 4), date(2024, 12, 26), date(2018, 12, 6)}


def test_dividendos_umbral_solo_con_el_pasado_y_un_costo_por_racha():
    ses = _ses("2020-01-01", "2022-12-30")
    pagos = pd.Series(1.0, index=ses) + np.random.default_rng(2).random(len(ses))
    alto = fd.dias_de_pago(ses, pagos)
    cambiado = pagos.copy()
    cambiado.iloc[500:] *= 50
    assert (fd.dias_de_pago(ses, cambiado)[:500] == alto[:500]).all()
    assert not alto[:252].any() and 0.1 < alto[260:].mean() < 0.3
    marca = np.array([False, True, True, False, True, False])
    evs = fd.f2_dividendos(ses[:6], marca)
    assert np.isclose(sum(e["costo"] for e in evs), 2 * fd.costo("SPY"))


def test_exceso_resta_la_tendencia():
    ses = _ses()
    r = np.full(len(ses), 0.001)
    ev = fd.medir(fd.f6_wasde(ses, [date(2017, 5, 10), date(2023, 5, 12)]), r, ses)
    assert np.allclose(ev.x, -fd.COSTO_ANCHO) and np.allclose(ev.neto, 0.001 - fd.COSTO_ANCHO)


def test_juicio_detecta_senal_grande_y_exige_datos():
    ses = _ses()
    r = np.random.default_rng(3).normal(0, 0.005, len(ses))
    evs = fd.f3_gas(ses)
    for e in evs:
        r[e["sale"]] -= 0.01
    ev = fd.medir(evs, r, ses)
    res, pasa = fd.juzgar({"buena": (ev, True), "sin datos": (ev, False)})
    assert pasa == {"buena": True, "sin datos": False}
    assert "faltan datos" in fd.informe(res, pasa, ["n"])


def test_pagos_pesan_por_rendimiento_y_capital():
    crudas = pd.DataFrame({"timestamp": pd.to_datetime(["2020-01-02 05:00Z", "2020-01-03 05:00Z"]),
                           "symbol": "KO", "close": [50.0, 80.0]})
    div = pd.DataFrame({"symbol": ["KO"], "ex_date": [date(2020, 1, 3)], "payable_date": [date(2020, 2, 3)], "rate": [0.5]})
    assert np.isclose(fd.pagos_en_dinero(div, crudas)[date(2020, 2, 3)], 0.01 * fd.CAPITAL["KO"])


def test_fechas_wasde_completas():
    f = [date.fromisoformat(d) for d in json.loads(fd.WASDE.read_text(encoding="utf-8"))["fechas"]]
    assert len(f) == 107 and f == sorted(set(f)) and all(d.weekday() < 5 and d < fd.SELLO for d in f)


def test_varias_sesiones_se_componen_por_pata():
    ses = _ses()
    r = np.zeros((len(ses), 2))
    r[101], r[102] = [0.10, 0], [-1 / 11, 0]  # sube 10 % y vuelve al mismo precio
    ev = [fd.evento(ses, 100, 102, 1, 0.0, 0.0)]
    assert np.isclose(fd.medir(ev, r, ses).neto[0], 0)
    assert np.isclose(fd.medir(ev, r[:, 1], ses, r[:, 0]).neto[0], 0)


def test_precio_faltante_en_eventos_quita_la_cobertura():
    ses = _ses()
    r = np.random.default_rng(4).normal(0, 0.01, len(ses))
    evs = fd.f3_gas(ses)
    assert fd.cobertura_eventos(fd.medir(evs, r, ses))
    for e in [e for e in evs if e["fecha"].year == 2023][:20]:
        r[e["sale"]] = np.nan  # menos del 1 % de las sesiones, más del 10 % de los eventos del juicio
    ev = fd.medir(evs, r, ses)
    assert np.isfinite(r).mean() > 0.99 and not fd.cobertura_eventos(ev)
    assert fd.juzgar({"gas": (ev, False)})[0]["gas"]["juicio"]["n"] == len(fd.bloque(ev, fd.JUICIO)) - 20
