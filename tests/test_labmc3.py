from datetime import date

import numpy as np
import pandas as pd

from herramientas import labmc3 as l3
from herramientas.miles import CASOS


def test_solo_coins_y_solo_con_lo_que_se_sabia():
    assert l3.coins(["BTCUSDT", "BTCUPUSDT", "JUPUSDT", "USDCUSDT", "ETHBTC", "BEARUSDT"]) == ["BTC", "JUP"]
    t = pd.to_datetime(["2020-01-10", "2020-02-10"], utc=True)
    d = pd.DataFrame({"symbol": "X/USD", "timestamp": t, "close": 1.0, "volume": [7e7, 1.0]})
    assert l3.elegibles(d) == {("X/USD", "2020-02")}


def test_encuentra_el_rebote_y_lo_mide_desde_la_vela_siguiente():
    s = CASOS["cripto"].sesiones(date(2020, 1, 1), date(2020, 1, 16))
    t = pd.date_range(s.market_open.iloc[0], s.market_close.iloc[-1], freq="5min", inclusive="left").tz_convert("UTC")
    rng, partes = np.random.default_rng(1), []
    cae = int(np.flatnonzero(t == s.market_open.iloc[13].tz_convert("UTC"))[0]) + 100
    for a in ("BTC/USD", "X/USD"):
        r = rng.normal(0, 1e-4, len(t))
        if a == "X/USD":
            r[cae : cae + 5] = -0.02
            r[cae + 5] = 0.03  # gira
            r[cae + 7 : cae + 17] = 0.002  # y sube 2 % en la hora siguiente
        c = 100 * np.exp(np.cumsum(r))
        o = np.r_[100.0, c[:-1]]
        partes.append(pd.DataFrame({"symbol": a, "timestamp": t, "open": o, "high": np.maximum(o, c), "low": np.minimum(o, c), "close": c, "volume": 1.0}))
    v = pd.concat(partes, ignore_index=True)
    q = l3.casos(pd.concat([v, v.iloc[-3:]]), s, ("BTC/USD", "X/USD"), {("X/USD", "2020-01")})
    q = q.loc[q.fecha == s.index[13].date()]
    assert len(q) == 1 and q.vela.item() == 105 and abs(q.sube.item() - 0.02) < 0.003 and abs(q.cualquier_dia.item()) < 0.002
    assert l3.casos(v, s, ("BTC/USD", "X/USD"), set()).empty


def test_el_informe_exige_las_tres_en_los_dos_tramos():
    rng = np.random.default_rng(2)
    f = [x.date() for x in pd.date_range("2018-01-01", "2024-12-01", freq="3D")]
    c = pd.DataFrame({"fecha": f, "coin": "X/USD", "vela": 9, "sube": rng.normal(0.02, 0.02, len(f)), "cualquier_dia": 0.0})
    c["aparte"] = c.sube
    assert "**Veredicto (las tres al 5 % en los dos tramos): pasa.**" in l3.informe(c)
    c.loc[c.fecha < date(2021, 1, 1), ["sube", "aparte"]] -= 0.02
    assert "no pasa" in l3.informe(c)
