"""Lectura por plazos con precios inventados: solo velas cerradas y una sola voz en la decisión."""

import json
from datetime import UTC, datetime

import numpy as np
import pandas as pd

from herramientas import lectura as hl
from probable import lectura as le
from probable import mente, trader

NY = "America/New_York"


def _barras(paso=0.002, n=1000, fin="2027-01-06"):
    f = pd.bdate_range(end=fin, periods=n)
    c = 100 * np.exp(np.arange(n) * paso)
    d = pd.DataFrame({"fecha": f.date, "open": c, "high": c * 1.01, "low": c * 0.99, "close": c, "volume": 1.0})
    t = [x.tz_localize(NY) + pd.Timedelta(minutes=570 + 5 * k) for x in f[-30:] for k in range(78)]
    x = 100 * np.exp(np.arange(len(t)) * paso / 78)
    return d, pd.DataFrame({"timestamp": t, "open": x, "high": x * 1.001, "low": x * 0.999, "close": x})


def test_lee_los_cuatro_plazos_y_lo_cuenta():
    for paso, lado in ((0.002, 1), (-0.002, -1)):
        x = le.leer(*_barras(paso)[:1], pd.Timestamp("2027-01-07", tz=NY), _barras(paso)[1])
        assert le.lados(x) == dict.fromkeys(le.PLAZOS, lado) and x["fecha"] == "2027-01-06"
        assert "la semana y el mes van para el mismo lado" in le.frases(x)[0]


def test_no_usa_lo_que_no_ha_cerrado():
    d, v = _barras()
    t = pd.Timestamp("2027-01-06 12:00", tz=NY)
    antes = le.leer(d, t, v)
    d.loc[d.index[-1], ["high", "low", "close"]] = [900, 1, 1]
    v.loc[v.timestamp >= t, "close"] = 1.0
    assert le.leer(d, t, v) == antes and antes["fecha"] == "2027-01-05"


def test_macd_dice_que_la_caida_pierde_fuerza():
    d, _ = _barras(-0.004, 300)
    d.loc[d.index[-6:], "close"] = d.close.iloc[-7] * np.array([1, 1.005, 1.01, 1.015, 1.02, 1.025])
    f = " ".join(le.frases(le.leer(d, pd.Timestamp("2027-01-07", tz=NY))))
    assert "creciendo aunque su línea sigue bajo cero: la caída pierde fuerza" in f


def test_anota_y_cuenta_en_la_decision(tmp_path, monkeypatch):
    monkeypatch.setattr(hl, "SALIDA", tmp_path / "salidas" / "lectura.json")
    monkeypatch.setattr(hl, "PLANES", tmp_path / "salidas" / "planes.jsonl")
    d, v = _barras(-0.002)
    ahora = datetime(2027, 1, 7, 19, 0, tzinfo=UTC)
    hl.anotar(ahora, lambda _: ({"SPY": d}, {"SPY": v}))
    s = mente.Saber(lectura=json.loads(hl.SALIDA.read_text(encoding="utf-8"))["activos"])
    (solo,) = trader.voces(s, "SPY", ahora)  # sin ojos: orienta, y no sirve como vela al día para entrar
    assert solo.familia == "gráfico al cierre" and solo.lado == -1
    s.ojos = {"cierre_vela": "2027-01-07T18:45:00+00:00", "miradas": {"SPY": {
        "precio": 1.0, "tendencia": {"hoy": "sube", "semana": "sube", "mes": "sube"}}}}
    (una,) = trader.voces(s, "SPY", ahora)
    assert una.familia == "gráfico" and una.lado == -1 and "4 h baja" in una.texto and una.texto.count("semana") == 1
    assert "En el gráfico diario (cierre del 2027-01-06)" in " ".join(trader.contar(s, "SPY", ahora))
    s.lectura["SPY"]["fecha"] = "2027-01-04"  # vieja: no cuenta
    assert trader.voces(s, "SPY", ahora)[0].lado == 1


def _planes(tmp_path, monkeypatch, d, ahora):
    monkeypatch.setattr(hl, "SALIDA", tmp_path / "salidas" / "lectura.json")
    monkeypatch.setattr(hl, "PLANES", tmp_path / "salidas" / "planes.jsonl")
    hl.anotar(ahora, lambda _: ({"SPY": d}, {}))
    return mente._leer_jsonl(hl.PLANES)


def test_el_plan_se_anota_una_vez_y_se_califica_diez_sesiones_despues(tmp_path, monkeypatch):
    d, _ = _barras(0.002, 1011, "2027-01-20")
    antes = d.iloc[:-10]
    ahora = datetime(2027, 1, 7, 9, 0, tzinfo=UTC)
    (f,) = _planes(tmp_path, monkeypatch, antes, ahora)
    assert f["fecha"] == "2027-01-06" and f["lado"] == 1 and "fin" not in f
    assert len(_planes(tmp_path, monkeypatch, antes, ahora)) == 1
    d[["open", "high", "low", "close"]] /= 2  # división de acciones: no es una caída
    filas = _planes(tmp_path, monkeypatch, d, datetime(2027, 1, 21, 9, 0, tzinfo=UTC))
    assert len(filas) == 2 and filas[0]["fin"] in ("objetivo", "tiempo") and filas[0]["pct"] > 0
    assert "En vivo terminaron 1" in (m := trader.marcador_planes(filas)) and "En promedio, +" in m


def test_la_decision_cuenta_el_plan_con_lo_que_hace_falta_acertar(tmp_path, monkeypatch):
    ahora = datetime(2027, 1, 7, 19, 0, tzinfo=UTC)
    _planes(tmp_path, monkeypatch, _barras()[0], ahora)
    s = mente.Saber(lectura=json.loads(hl.SALIDA.read_text(encoding="utf-8"))["activos"])
    s.rangos = {"SPY": {1: {"fecha": "2027-01-06", "cierre": 700.0, "p05": -0.9, "p95": 0.9, "h": 1}}}
    x = " ".join(trader.contar(s, "SPY", ahora))
    assert "si comprara, entrada" in x and "entero en el objetivo 1" in x and "para empatar" in x and "un solo día malo" in x and "SPY: ESPERAR" in x
    s.lectura["SPY"]["plan"] = {"fecha": "2027-01-06", "lado": 0, "sin_plan": "no hay un lado claro"}
    assert "Sin plan de gráfico: no hay un lado claro." in trader.contar(s, "SPY", ahora)
    assert trader.intencion("¿qué plan tienes para SPY?", ["SPY"]) == "activo"
