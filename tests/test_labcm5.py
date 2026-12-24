"""LAB-CM5: lee las horas correctas, no mira el futuro y encuentra una ventaja plantada."""

from datetime import date

import numpy as np
import pandas as pd
import pytest

from herramientas import cuentas as h
from herramientas import labcm5 as c5


def _barras(plantar: float):
    s = h.sesiones(date(2024, 1, 2), date(2024, 12, 31))
    rng = np.random.default_rng(3)
    filas = []
    for a in ("SPY", *c5.ACCIONES):
        for ab, ci in zip(s.market_open, s.market_close, strict=True):
            t = pd.date_range(ab, ci, freq="30min", inclusive="left").tz_convert("UTC")
            r = rng.normal(0, 0.002, len(t))
            r[2:-1] += plantar * np.sign(r[:2].sum()) if a != "SPY" else 0
            c = 100 * np.exp(np.cumsum(r))
            filas.append(pd.DataFrame({"t": t.strftime("%Y-%m-%dT%H:%M:%SZ"), "o": np.r_[100, c[:-1]], "c": c, "symbol": a}))
    return pd.concat(filas, ignore_index=True), s


def test_horas_y_dias_cortos():
    b, s = _barras(0)
    p = c5.precios(b, s)
    for f, sale in (("2024-07-03", "12:30"), ("2024-07-02", "15:30")):
        def en(hora, col, f=f):
            t = pd.Timestamp(f"{f} {hora}", tz="America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
            return b.loc[(b.t == t) & (b.symbol == "JPM"), col].item()
        assert [p[n].loc[f, "JPM"] for n in ("apertura", "decide", "entra", "tarde", "sale")] == [
            en("09:30", "o"), en("10:00", "c"), en("10:30", "o"), en("11:00", "o"), en(sale, "o")]


def test_no_mira_el_futuro():
    b, s = _barras(0)
    p = c5.precios(b, s)
    q = {n: x.copy() for n, x in p.items()}
    for x in q.values():
        x.iloc[100:] *= np.linspace(1, 3, len(c5.ACCIONES) + 1)
    pd.testing.assert_frame_equal(c5.medir(p).iloc[:80], c5.medir(q).iloc[:80])


def test_elige_solo_con_lo_que_se_sabe_al_decidir():
    b, s = _barras(0)
    p = c5.precios(b, s)
    f = c5.medir(p).query("ops == 4").index[5]
    z = np.log(p["decide"] / p["apertura"]).loc[f].drop("SPY")
    fuerte = z.idxmax()
    t = pd.to_datetime(b.t, utc=True).dt.tz_convert("America/New_York")
    hoy = (t.dt.date == f.date()) & (b.symbol == fuerte)
    sin_salida = c5.precios(b[~(hoy & (t.dt.strftime("%H:%M") == "15:30"))], s)
    assert sin_salida["sale"].loc[f, fuerte] == b[hoy & (t.dt.strftime("%H:%M") == "15:00")].c.item()
    assert c5.medir(sin_salida).ops[f] == 4
    sin_entrada = c5.medir(c5.precios(b[~(hoy & (t.dt.strftime("%H:%M") == "10:30"))], s))
    assert sin_entrada.ops[f] == 3  # no se cambia por otra


@pytest.mark.parametrize("plantar,pasa", [(0.0004, True), (0.0, False)])
def test_encuentra_lo_plantado(plantar, pasa):
    b, s = _barras(plantar)
    p = c5.precios(b, s)
    assert ("** pasa" in c5.tabla(p)) == pasa
    assert c5.medir(p).neto.mean() == pytest.approx(c5.medir(p, 0).neto.mean() - 5 * c5.medir(p).ops.mean() / 4)
