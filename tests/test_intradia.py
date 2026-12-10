import json

import numpy as np
import pandas as pd

from herramientas import intradia_vivo as iv
from probable import intradia


def _barras(dias=3, simbolo="SPY", seed=0):
    rng = np.random.default_rng(seed)
    filas = []
    for d in pd.bdate_range("2026-12-09", periods=dias):
        t0 = pd.Timestamp(d.date()).tz_localize("America/New_York") + pd.Timedelta(hours=9, minutes=30)
        precio = 100.0
        for k in range(26):
            precio *= 1 + rng.normal(0, 0.002)
            filas.append({"symbol": simbolo, "timestamp": (t0 + pd.Timedelta(minutes=15 * k)).tz_convert("UTC"), "close": precio})
    return pd.DataFrame(filas)


def test_sesion_y_perfil():
    s = intradia.sesion(_barras(2))
    assert len(s) == 52 and s["franja"].min() == 0 and s["franja"].max() == 25
    assert np.isclose(intradia.perfil(s).sum(), 1.0)


def test_vivo_pronostica_califica_y_no_duplica():
    barras = _barras(3)
    vix = pd.Series(20.0, index=pd.bdate_range("2026-12-09", periods=3))
    cal = {"SPY": {"z": np.random.default_rng(1).standard_normal(5000), "perfil": pd.Series(1 / 26, index=range(26))}}
    d = iv.actualizar([], barras, vix, cal)
    assert len(d) == 2 * 18  # el primer día no tiene σ del cierre anterior; 18 franjas con 2 h por delante
    assert all("resultado" in p for p in d)
    assert all(p["p05"] < 0 < p["p95"] and 0 < p["tamano"] <= 1 for p in d)
    p = d[0]
    i = barras.index[(barras["symbol"] == "SPY") & (pd.to_datetime(barras["timestamp"]).dt.tz_convert("America/New_York").astype(str) == p["inicio"])][0]
    assert np.isclose(p["resultado"]["r"], barras.at[i + 8, "close"] / p["cierre"] - 1)
    assert len(iv.actualizar(d, barras, vix, cal)) == len(d)
    json.dumps(d)  # el diario se guarda en JSON: sin tipos de numpy (falló en vivo el 2026-12-10)


def test_solo_entra_si_la_ventaja_supera_el_costo():
    c = intradia.costo_ida_vuelta("SPY")
    assert 2e-4 < c < 3e-4
    assert intradia.decidir(c * 1.1, "SPY")[0] and not intradia.decidir(c * 0.9, "SPY")[0]
    assert intradia.costo_ida_vuelta("XLF") > c


def test_cripto_dia_completo_y_costo():
    t = pd.date_range("2026-12-09", periods=96 * 2, freq="15min", tz="UTC")
    b = pd.DataFrame({"timestamp": t, "close": 100.0})
    s = intradia.sesion(b, cripto=True)
    assert len(s) == 192 and s["franja"].max() == 95
    assert intradia.costo_ida_vuelta("BTC/USD") > 2 * intradia.TARIFA_CRIPTO
