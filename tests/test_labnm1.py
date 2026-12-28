import numpy as np
import pandas as pd

from herramientas import labnm1 as lab

ACTIVOS = {"SPY": 1.0, "AAPL": 1.5, "TLT": -0.5, "XLF": 1.0, "GLD": 0.2}


def mundo(senal=0.0, semilla=0):
    """Mercado común más algo propio; `senal`: cuánto del movimiento propio anuncia el rasgo `x1`."""
    rng = np.random.default_rng(semilla)
    filas = []
    for d in pd.bdate_range("2021-06-01", "2022-12-30", tz="America/New_York"):
        for h in (10, 12, 14):
            m = rng.normal(0, 0.004)
            t = d + pd.Timedelta(hours=h)
            for a, b in ACTIVOS.items():
                x1 = rng.normal()
                propio = 0 if a == "SPY" else 0.002 * (senal * x1 + rng.normal())
                filas.append({"decision": t, "fin": t + pd.Timedelta(hours=2), "fecha": d.tz_localize(None), "activo": a, "r": b * m + propio, "x1": x1})
    return pd.DataFrame(filas).sort_values(["decision", "activo"]).reset_index(drop=True)


def test_beta_solo_usa_sesiones_anteriores_y_cubre():
    x = mundo()
    c = lab.cubrir(x)
    assert "SPY" not in set(c.activo) and c.loc[c.fecha < "2021-06-25", "beta"].isna().all()
    u = c.loc[c.fecha > "2022-01-01"].groupby("activo").beta.mean()
    assert abs(u["AAPL"] - 1.5) < 0.1 and abs(u["TLT"] + 0.5) < 0.1
    y = x.copy()
    y.loc[y.fecha == y.fecha.max(), "r"] *= 50
    assert np.allclose(lab.cubrir(y).beta, c.beta, equal_nan=True)


def test_cubrir_quita_el_error_comun_pero_no_inventa_acierto():
    r = lab.estudio(mundo(), ["x1"])
    assert r["corregido"]["errores_del_mercado"] < r["como hoy"]["errores_del_mercado"]
    assert r["corregido"]["varia"] < r["como hoy"]["varia"] and r["pasa"] == {"H1": False, "H2": False}


def test_con_senal_propia_el_corregido_la_encuentra():
    r = lab.estudio(mundo(0.8), ["x1"])
    assert r["pasa"]["H1"] and r["corregido"]["acierto"] > r["como hoy"]["acierto"] and "corregido" in lab.informe(r)
