import lzma

import numpy as np
import pandas as pd
import pytest

from herramientas import labr9 as r9


def _vela(abre, alto=None):
    return pd.DataFrame({"abre": abre, "alto": alto if alto is not None else abre}, index=range(len(abre)))


def _tabla(semilla=0, planta=0.0):
    g, h = np.random.default_rng(semilla), r9.habiles()
    es = h.isin(r9.gotobi(h))
    n = len(h)
    return pd.DataFrame({"fecha": h.date, "dia": h.day_of_week, "gotobi": es, "stop": False, "g1": (g.normal(0, 8, n) + planta * es) / 1e4,
                         "g2": g.normal(0, 25, n) / 1e4, "c1": 1.2e-4, "c2": 1.2e-4})


def test_leer_formato():
    v = np.array([(0, 110000, 110010, 109990, 110020, 5.0), (60, 110010, 110010, 110010, 110010, 0.0)], r9.CAMPOS)
    d = r9.leer(lzma.compress(v.tobytes(), lzma.FORMAT_ALONE))
    assert list(d.index) == [0] and d.abre[0] == 110.0 and d.alto[0] == 110.02
    assert r9.leer(b"").empty
    with pytest.raises(ValueError):
        v["abre"] = 5
        r9.leer(lzma.compress(v.tobytes(), lzma.FORMAT_ALONE))


def test_gotobi_se_adelanta_al_habil_anterior():
    g = set(r9.gotobi(r9.habiles()).strftime("%Y-%m-%d"))
    assert {"2014-06-20", "2014-06-13", "2014-12-30"} <= g  # el 15 fue domingo
    assert "2014-06-16" not in g


def test_vender_y_su_stop():
    p = np.full(100, 100.0)
    p[r9.CIERRE:] = 99.9
    assert r9.vender(_vela(p)) == (pytest.approx(0.1), False)
    alto = p.copy()
    alto[70] = 100.12
    assert r9.vender(_vela(p, alto)) == (pytest.approx(-0.12), True)
    salto = p.copy()
    salto[70] = 100.30  # abrió más allá del stop: se paga peor
    assert r9.vender(_vela(salto))[0] == pytest.approx(-0.30)
    alto[70], alto[r9.CIERRE] = 100.0, 101.0  # lo que pasa después de cerrar no cuenta
    assert not r9.vender(_vela(p, alto))[1]
    assert np.isnan(r9.vender(_vela(p[:60]))[0])


def test_tabla_usa_la_tarde_utc_del_dia_previo_y_el_costo_real():
    h = pd.DatetimeIndex(["2014-06-19", "2014-06-20"])
    dia = _vela(np.r_[np.full(r9.MADRUGADA, 100.0), np.full(360, 99.0)])
    compra = {pd.Timestamp(x).date(): dia for x in ("2014-06-18", "2014-06-19", "2014-06-20")}
    t = r9.tabla(h, compra, {pd.Timestamp("2014-06-20").date(): dia + 0.01})
    f = t.iloc[1]
    assert f.gotobi and f.g2 == pytest.approx(0.01) and f.c1 == pytest.approx(1.2e-4) and f.g1 == 0


def test_azar_no_gana_y_lo_plantado_se_detecta():
    medias = [r9.operaciones(_tabla(s), "g1", "c1").x.mean() for s in range(10)]
    assert abs(1e4 * np.mean(medias) + 1.2) < 0.3
    for planta, pasa in ((0.0, False), (3.2, True)):
        res = {r9.G1: r9.historico(r9.operaciones(_tabla(1, planta), "g1", "c1"), r9.TRAMOS)}
        assert r9.veredicto(res)[r9.G1] is pasa
