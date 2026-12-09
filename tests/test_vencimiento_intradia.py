import numpy as np
import pandas as pd

from herramientas import intradia_vivo as vivo


def muestra():
    dias = pd.bdate_range("2026-12-09", periods=7)
    indices = [
        pd.date_range(
            str(d.date()) + " 09:30", periods=26, freq="15min", tz="America/New_York"
        )
        for d in dias
    ]
    ts = indices[0].append(indices[1:])
    b = pd.DataFrame(
        {
            "timestamp": ts,
            "symbol": "SPY",
            "close": 100 + np.sin(np.arange(len(ts)) / 5),
        }
    )
    cal = {"SPY": {"z": np.linspace(-2, 2, 50), "perfil": pd.Series(np.ones(26) / 26)}}
    return b, pd.Series(20, index=dias), cal


def test_hueco_no_alarga_el_horizonte(monkeypatch):
    monkeypatch.setattr(vivo, "SIMBOLOS", ["SPY"])
    b, v, c = muestra()
    x = b.iloc[26].timestamp
    d = vivo.actualizar([], b.drop(b.index[30]), v, c)
    p = next(p for p in d if p["inicio"] == str(x))
    assert "resultado" not in p
    q = vivo.actualizar(d, b, v, c)
    p = next(p for p in q if p["inicio"] == str(x))
    assert p["resultado"]["r"] == b.iloc[34].close / b.iloc[26].close - 1


def test_calibracion_es_igual_en_lote_o_por_sesion(monkeypatch):
    monkeypatch.setattr(vivo, "SIMBOLOS", ["SPY"])
    b, v, c = muestra()
    completo = vivo.actualizar([], b, v, c)
    parcial = []
    for n in range(26, len(b) + 1, 26):
        vivo.actualizar(parcial, b.iloc[:n], v, c)
    assert completo == parcial
    assert any(p["ajuste"] != 1 for p in completo)
