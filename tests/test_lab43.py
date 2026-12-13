import json

import numpy as np
import pandas as pd

from herramientas import lab43
from herramientas import liga_direccion as liga


def _barras(dias, efecto=0.0, simbolo="SPY", semilla=0):
    """26 velas por sesión. Si el día va alcista a las 11:00 (franja 5) y efecto > 0, las 2 h siguientes suben."""
    rng = np.random.default_rng(semilla)
    filas = []
    for dia in pd.bdate_range("2016-01-04", periods=dias):
        p = 100.0
        alcista = False
        for k in range(26):
            t = pd.Timestamp(dia.date()).tz_localize("America/New_York") + pd.Timedelta(minutes=570 + 15 * k)
            paso = rng.normal(0, 0.002)
            if 6 <= k <= 13 and alcista:
                paso += efecto
            p *= 1 + paso
            if k == 5:
                alcista = p > 100.0 * 1.001
            filas.append({"symbol": simbolo, "timestamp": t.tz_convert("UTC"), "close": p})
    return pd.DataFrame(filas)


def test_decisiones_mide_mov_y_r_con_velas_cerradas():
    x = lab43.decisiones(_barras(3))
    b = _barras(3)
    b = b.assign(t=b.timestamp.dt.tz_convert("America/New_York"))
    dia = b.loc[b.t.dt.date == b.t.dt.date.iloc[0]].reset_index(drop=True)
    f5 = x.loc[x.franja == 5].iloc[0]
    assert np.isclose(f5.mov, dia.close[5] / dia.close[0] - 1) and np.isclose(f5.r, dia.close[13] / dia.close[5] - 1)
    assert set(x.franja) == {1, 5, 9, 13, 17}


def test_elige_el_rincon_plantado():
    x = lab43.decisiones(_barras(2300, efecto=0.002))
    x = lab43.con_tercil(x, lab43.cortes(x))
    elegidos, todos = lab43.elegir(x)
    # El efecto también cae en ventanas que se solapan (franjas 1 y 9); lo clave: el rincón plantado entra.
    assert (5, 2, 1) in {(e["franja"], e["tercil"], e["dir"]) for e in elegidos}
    assert all(e["dir"] == 1 for e in elegidos)
    texto = lab43.informe(x, elegidos, todos, lab43.persistencia(x))
    assert "| SPY | 5 | 2 | +1 |" in texto and f"Rincones que entran a `rincones-v1`: {len(elegidos)}" in texto
    assert len(todos) == 15


def test_sin_efecto_no_entra_ninguno():
    x = lab43.decisiones(_barras(2300))
    x = lab43.con_tercil(x, lab43.cortes(x))
    assert lab43.elegir(x)[0] == []


def test_liga_rincones_v1_apuesta_solo_en_su_rincon(tmp_path, monkeypatch):
    ruta = tmp_path / "t.json"
    ruta.write_text(json.dumps({"cortes": {"SPY": {"5": [-0.001, 0.001]}},
                                "rincones": [{"activo": "SPY", "franja": 5, "tercil": 2, "dir": -1}]}))
    monkeypatch.setattr(liga, "RINCONES", ruta)
    t = pd.DataFrame({"activo": ["SPY", "SPY", "SPY", "QQQ"], "franja": [5, 5, 9, 5],
                      "cierre": [101.0, 99.0, 101.0, 101.0], "c0": [100.0, 100.0, 100.0, 100.0]})
    assert liga.rincones_v1(t).tolist() == [-1.0, 0.0, 0.0, 0.0]


def test_liga_sin_tabla_no_apuesta(tmp_path, monkeypatch):
    monkeypatch.setattr(liga, "RINCONES", tmp_path / "no.json")
    t = pd.DataFrame({"activo": ["SPY"], "franja": [5], "cierre": [101.0], "c0": [100.0]})
    assert liga.rincones_v1(t).tolist() == [0.0]
