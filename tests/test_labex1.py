import json
from datetime import date

import numpy as np
import pandas as pd
import pytest

from herramientas import labex1 as ex
from herramientas.lab75 import pesos_base
from probable import calendario
from probable import consejo as co


@pytest.fixture(scope="module")
def h():
    """Precios inventados sin ninguna ventaja: solo deriva en acciones."""
    ses = [d.date() for d in pd.bdate_range("2016-01-01", "2024-12-31")]
    rng = np.random.default_rng(1)
    r = rng.normal(0, 0.01, (len(ses), 6)) + [5e-4, 0, 0, 5e-4, 5e-4, 3e-4]
    c = pd.DataFrame(100 * np.cumprod(1 + r, axis=0), index=ses, columns=["SPY", "TLT", "IEF", "QQQ", "IWM", "EFA"])
    fed = [d for d in calendario.FOMC if d in set(ses) and d < date(2025, 1, 1)]
    ev = pd.DataFrame([{"tipo": "fed", "dir": 1, "salida": d, "r": x} for d, x in zip(fed, rng.normal(6e-4, 0.007, len(fed)), strict=True)])
    return ex.construir(c, ev, list(calendario.EMPLEO)), c


def test_pesa_igual_que_el_consejo():
    pieza = {p["id"]: p for p in co.leer_piezas()}
    rng = np.random.default_rng(0)
    for i, nombre in enumerate(ex.PIEZAS[:4]):
        for n in (0, 3, 5, 30):
            x = rng.normal(-20 + 10 * i, 60, n)
            regs = [{"tipo": "calificada", "pieza": nombre, "neto_pb": v} for v in x]
            v = co.vivido(regs).get(nombre)
            w = co.pesar(pieza[nombre], v, **co.PRIMERA)
            med = np.array([v["media_pb"] if v else np.nan])
            err = np.array([v["error_pb"] if v and v["error_pb"] else np.nan])
            peso, tam = ex.tamanos(pieza[nombre], np.array([float(n)]), med, err)
            assert peso[0] == pytest.approx(w["peso"], abs=0.06)
            espero = co.TAMANO_MAX * (w["peso"] / w["espero_pb"]) * (2 * w["prob"] - 1) if w["vota"] else 0
            assert tam[0] == pytest.approx(espero, abs=0.003)


def test_decide_solo_con_lo_ya_terminado():
    g, k = np.full((1, 40, 5), -80.0), np.ones((1, 40, 5))
    g[:, ::2] = -60.0
    s = ex.decidir(g, k, 12)
    assert (s[0, :12] == 0).all() and s[0, 12, 1] > 0 and s[0, 12, 0] == 0  # manda una sola versión del fin de mes
    assert s[0, 39].sum() == 0  # si en vivo pierde siempre, se calla
    g2 = g.copy()
    g2[:, 20:] = 500
    assert np.array_equal(ex.decidir(g2, k, 12)[:, :21], s[:, :21])


def test_defensa_es_la_de_la_cuenta(h):
    r = h[0].spy
    c = pd.Series(np.cumprod(1 + r))
    assert np.array_equal(ex.defensa(r[None])[0], pesos_base(c).to_numpy())


def test_sentido_y_reparto_del_rebalanceo(h):
    x, c = h
    ses = x.dias
    fin = [i for i, d in enumerate(ses) if (d.year, d.month) == (2020, 5)][-1]
    previo = [i for i, d in enumerate(ses) if (d.year, d.month) == (2020, 4)][-1]
    a, b = c.SPY.to_numpy(), c.TLT.to_numpy()
    mes = a[fin - 5] / a[previo] - b[fin - 5] / b[previo]
    dif = sum((a[i] / a[i - 1] - b[i] / b[i - 1]) for i in range(fin - 4, fin + 1))
    assert x.u["rebalanceo"][fin - 4:fin + 1].sum() == pytest.approx(-np.sign(mes) * dif)
    assert x.u["rebalanceo"][fin - 5] == 0 and x.dia["rebalanceo"][fin - 4:fin + 1].sum() == pytest.approx(1)


def test_ajuste_deja_la_media_supuesta(h):
    x = h[0]
    todo = np.ones(len(x.dias), bool)
    for v, meta in (("cero", lambda p: -x.costos[p]), ("medida", None)):
        s = ex.ajuste(x, v, todo)
        for p in ("rebalanceo", "fed", "empleo"):
            m = (x.u[p] + s[p] * x.dia[p]).sum() / x.n[p].sum() - x.costos[p] - x.base_pb[p] / 1e4
            assert s[p] == 0 if meta is None else m == pytest.approx(meta(p))


def test_caminos_encadenados_y_dentro_de_la_bolsa():
    M = ex.sortear(np.random.default_rng(0), 500, 36, np.arange(12, 60), 108)
    assert M.min() >= 12 and M.max() < 60
    assert 0.55 < (np.diff(M, axis=1) == 1).mean() < 0.75


def test_la_cuenta_cuadra_y_no_inventa_ventaja(h):
    x = h[0]
    r = ex.correr(x, ex.Escenario(), "cero", 400, 7)[36]
    assert r["cerebro"]["media_us"] < r["sin señales (solo defensa)"]["media_us"]  # sin ventaja solo quedan costos
    assert abs(r["cerebro"]["media_us"] - r["moneda"]["media_us"]) < 60
    caro = ex.correr(x, ex.Escenario(costos=2.0), "cero", 400, 7)[36]
    assert caro["cerebro"]["media_us"] < r["cerebro"]["media_us"] and caro["solo SPY"]["media_us"] == r["solo SPY"]["media_us"]
    ids = [i for i, m in enumerate(x.meses) if m >= (2022, 1)]
    v = ex.real(x, ((2022, 1), (2024, 12)), sorteos=200)["variantes"]
    dias = np.isin(x.mes, ids)
    assert v["solo SPY"]["mediana_us"] == pytest.approx(ex.CAPITAL * np.prod(1 + x.spy[dias]))
    w = pesos_base(pd.Series(np.cumprod(1 + x.spy))).to_numpy()
    neto = w * x.spy
    neto[1:] -= np.abs(np.diff(w)) * ex.costo("SPY") / 2 * dias[:-1]
    assert v["sin señales (solo defensa)"]["mediana_us"] == pytest.approx(ex.CAPITAL * np.prod(1 + neto[dias]))


def test_informe_completo_con_piezas_de_otros(h, tmp_path, monkeypatch):
    x = h[0]
    diario = {d.isoformat(): 5.0 for d in x.dias if d.year >= 2022}
    (tmp_path / "a.json").write_text(json.dumps({"pieza": "cuentas_cerebro", "diario": diario}), encoding="utf-8")
    monkeypatch.setattr(ex, "ESCENARIOS", {k: ex.ESCENARIOS[k] for k in ("general", "costos dobles", "crisis", "todo mal")})
    s = ex.examen(x, 40, tmp_path)
    t = ex.informe(s)
    assert "Veredicto" in t and "cuentas_cerebro" in t and s["otras"]["cuentas_cerebro"]["dif_media_us"] > 0
    assert s["otras"]["cuentas_cerebro"]["desde"] == "2022-01" and "nan" not in t
