import json

import numpy as np
import pandas as pd
import pytest

from herramientas import labpl1
from probable import plan as pn


def azar(n=700, semilla=0, deriva=0.0):
    r = np.random.default_rng(semilla)
    x = r.normal(deriva, 0.002, (n, 40))
    p = 100 * np.exp(np.cumsum(x.ravel())).reshape(n, 40)
    o = np.r_[100.0, p[:-1, -1]]
    return pd.DataFrame({"open": o, "high": np.maximum(p.max(1), o), "low": np.minimum(p.min(1), o), "close": p[:, -1]},
                        index=pd.bdate_range("2021-01-04", periods=n))


def test_no_mira_el_futuro():
    d = azar()
    for t in (300, 455):
        otro = d.copy()
        otro.iloc[t + 1:] *= 1.5
        a, b, c = (pn.leer(pn.preparar(x), t) for x in (d, otro, d.iloc[:t + 1]))
        assert a == b == c
        pl = pn.planear(a, 1)
        assert pn.chances(pn.preparar(d), t, pl) == pn.chances(pn.preparar(otro), t, pl)


def test_de_cabeza_es_lo_contrario():
    d = azar(semilla=3)
    inv = pd.DataFrame({"open": 200 - d.open, "high": 200 - d.low, "low": 200 - d.high, "close": 200 - d.close}, index=d.index)
    a, b = (pn.leer(pn.preparar(x), 400) for x in (d, inv))
    assert a["votos"] == {k: -x for k, x in b["votos"].items()}
    assert [round(200 - x[0], 6) for x in a["soportes"]] == [round(x[0], 6) for x in b["resistencias"]]
    x, y = pn.planear(a, 1), pn.planear(b, -1)
    assert x["stop"] == pytest.approx(200 - y["stop"]) and x["objetivo2"] == pytest.approx(200 - y["objetivo2"])


def test_el_plan_respeta_sus_limites():
    p = pn.preparar(azar(semilla=5))
    for t in range(210, 690, 7):
        v = pn.leer(p, t)
        for lado in (1, -1):
            pl = pn.planear(v, lado)
            r = lado * (pl["entrada"] - pl["stop"])
            assert 1 - 1e-9 <= r / v["atr"] <= 3 + 1e-9
            assert 1 - 1e-9 <= pl["beneficio_riesgo"] <= 2 + 1e-9 and pl["beneficio_riesgo2"] > pl["beneficio_riesgo"]


def test_seguir_a_mano():
    pl = {"lado": 1, "entrada": 100.0, "stop": 98.0, "objetivo1": 103.0, "objetivo2": 105.0}
    f = lambda *x: pn.seguir(pl, np.array(x, float))
    assert f([100, 101, 97, 99], [99, 110, 99, 110]) == {"fin": "stop", "pct": pytest.approx(-0.02), "r": pytest.approx(-1)}
    assert f([100, 104, 99, 104], [104, 104, 97, 98])["pct"] == pytest.approx(0.5 * 0.03 - 0.5 * 0.02)
    assert f([100, 106, 99, 104])["pct"] == pytest.approx(0.04)
    assert f([100, 101, 99, 101])["fin"] == "tiempo"
    assert f([100, 101, 99, 99], [96, 97, 95, 96])["pct"] == pytest.approx(-0.04)  # abrió bajo el stop: sale ahí
    assert f([97.5, 101, 97, 99]) is None and f([100, 104, 97, 99])["fin"] == "stop"


def test_en_un_paseo_al_azar_los_planes_no_ganan_y_las_chances_aciertan():
    t = pd.concat([labpl1.recorrer((f"A{i}", azar(900, 20 + i))) for i in range(6)], ignore_index=True)
    bruto = 1e4 * (t.pct + labpl1.COSTO)
    assert abs(bruto.mean()) < 25
    assert (t.fin == "objetivo").mean() == pytest.approx(t.p_objetivo.mean(), abs=0.05)
    r = labpl1.juzgar(t)
    assert not (r["pasa"]["H2"] or r["pasa"]["H3"] or r["pasa"]["H4"])
    assert any("H3" in x for x in labpl1.escribir(r))


def test_contar_no_ordena():
    v = pn.mirar(azar(semilla=8))
    txt = " ".join(pn.contar(v))
    assert "Sesgo del gráfico" in txt and "COMPRAR" not in txt


def test_resumen_se_guarda_en_json():
    vistos = set()
    for i in range(12):
        r = pn.resumen(azar(260, 40 + i))
        json.dumps(r, allow_nan=False)
        vistos.add(r["lado"])
        assert ("sin_plan" in r) == (r["lado"] == 0)
    assert {1, -1} <= vistos and "sin_plan" in pn.resumen(azar(100))
