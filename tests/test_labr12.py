"""LAB-R12: las reglas de desplome y de cambio de tendencia no miran el futuro ni ganan con precios al azar."""

import numpy as np
import pandas as pd
import pytest

from herramientas import labr12 as r


def test_desplome_compra_al_cierre_y_vende_a_las_24_horas():
    s = pd.Series(100.0, pd.date_range("2013-01-01", periods=2000, freq="h"))
    s.iloc[1000:1010] = 84.0
    s.iloc[1010:] = 90.0
    ops = r.desplomes(s, r.D1, "BTC", np.random.default_rng(0))
    assert len(ops) == 1  # una a la vez, y 90 ya no es una caída de 15 %
    assert ops.neto[0] == pytest.approx(90 / 84 - 1 - 0.005) and ops.fecha[0] == s.index[1000].date()


def _divisa(dias=1500, semilla=1):
    g = np.random.default_rng(semilla)
    i = pd.date_range("2012-01-02", periods=dias * 96, freq="15min")
    x = 1.3 * np.exp(np.cumsum(g.normal(0, 3e-4, (len(i), 4)).ravel())).reshape(-1, 4)
    return pd.DataFrame({"o": x[:, 0], "h": x.max(1), "l": x.min(1), "c": x[:, 3]}, index=i)


def test_la_senal_de_tendencia_no_mira_el_futuro():
    v = r.velas15(_divisa(300))
    todas = {s: r.senales(v, r.diario(v), s) for s in (1, -1)}
    assert min(len(x) for x in todas.values()) >= 3
    for s, ops in todas.items():
        j, stop, meta = ops[len(ops) // 2]
        w = v.iloc[:j + 1]
        assert (j, stop, meta) in r.senales(w, r.diario(w), s)
        assert stop < s * v.c.iloc[j - 1] < meta


def test_con_precios_al_azar_no_gana():
    g = np.random.default_rng(5)
    ops = r.tendencia(_divisa(), "gbpusd", g)
    assert len(ops) > 60 and abs(ops.acierto.mean() - ops.esperado.mean()) < 4 * 0.5 / np.sqrt(len(ops))
    s = pd.Series(100 * np.exp(np.cumsum(g.normal(0, 0.02, 40000))), pd.date_range("2012-01-02", periods=40000, freq="h"))
    d = r.desplomes(s, r.D1, "BTC", g)
    assert len(d) > 60 and abs(d.x.mean() + 0.005) < 4 * d.x.std() / np.sqrt(len(d))
    e = d.assign(fecha=[f.replace(year=f.year + 6) if f.year < 2016 else f.replace(year=2023, day=1) for f in d.fecha])
    res = {r.D1: r.juicio(d, r.D1), r.D2: r.juicio(e, r.D2), r.S1: r.juicio(ops, r.S1)}
    assert set(r.veredicto(res)) == set(res) and "S1" in r.informe(res, r.veredicto(res))


def test_el_ataque_no_borra_a_la_moneda_que_quiebra():
    from herramientas import labr12b as b
    i = pd.date_range("2022-05-01", periods=200, freq="h")
    s = pd.Series(np.r_[np.full(100, 100.0), 80.0, 40.0, 1.0, np.full(97, np.nan)], i).dropna()
    s[pd.Timestamp("2022-06-01")] = 9.0  # vuelve a cotizar otra moneda con el mismo nombre
    ops = b.operar(s, "LUNA", pd.Series(100.0, i), np.random.default_rng(0))
    assert ops.neto[0] == pytest.approx(1 / 80 - 1 - 0.003) and ops.btc[0] == 0
    c = b.cuenta(ops.iloc[:1], 10)
    assert c["total"] == c["caida"] == pytest.approx(-9.905)


def test_el_ataque_corre_entero():
    from herramientas import labr12b as b
    g = np.random.default_rng(2)
    i = pd.date_range("2019-01-01", periods=30000, freq="h")
    m = {x: pd.Series(100 * np.exp(np.cumsum(g.normal(0, 0.02, len(i)))), i) for x in ("ETH", "LTC", "SOL", "LUNA", "BTC")}
    res = b.pruebas({x: m[x] for x in ("ETH", "LTC")}, {x: m[x] for x in ("SOL", "LUNA")}, m["BTC"])
    ok = b.aguanta(res)
    assert len(ok) == 7 and not all(ok.values()) and "NO AGUANTA" in b.informe(res, ok)
