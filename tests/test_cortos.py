"""Pieza de cortos (LAB-63): lee el archivo de FINRA y la señal usa solo días anteriores."""

import numpy as np
import pandas as pd

from probable import cortos

ARCHIVO = """Date|Symbol|ShortVolume|ShortExemptVolume|TotalVolume|Market
20240102|SPY|500|0|1000|B,Q,N
20240102|ZZZZ|1|0|2|Q
20240102|TLT|300|0|1000|B,Q,N
1234
"""


def test_lee_solo_los_simbolos_pedidos():
    d = cortos.leer(ARCHIVO, {"SPY", "TLT"})
    assert list(d.activo) == ["SPY", "TLT"] and d.corto.tolist() == [500.0, 300.0]


def test_senal_no_mira_adelante_y_marca_extremos():
    fechas = pd.bdate_range("2024-01-01", periods=120).date
    rng = np.random.default_rng(0)
    t = pd.DataFrame({"fecha": fechas, "activo": "SPY", "corto": 500 + rng.normal(0, 10, 120), "total": 1000.0})
    t.loc[100, "corto"] = 700
    s = cortos.senal(t)
    assert s.loc[100, "dir"] == -1 and np.isnan(s.loc[10, "z"])
    t2 = t.copy()
    t2.loc[110:, "corto"] = 900
    assert np.allclose(cortos.senal(t2).loc[:109, "z"].fillna(0), s.loc[:109, "z"].fillna(0))
