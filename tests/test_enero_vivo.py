from datetime import UTC, date, datetime

import numpy as np
import pandas as pd
import pytest

from herramientas import enero_vivo as ev


def precios(n=520):
    ses = [t.date() for t in pd.bdate_range("2025-12-01", "2026-12-28")]
    rng = np.random.default_rng(2)
    m = rng.normal(4e-4, 0.008, len(ses))
    c = {"SPY": 100 * np.cumprod(1 + m)}
    for i in range(n):
        c[f"S{i}"] = 50 * np.cumprod(1 + 1.2 * m + (i - n / 2) * 1e-5)
    return pd.DataFrame(c, index=ses)


def test_elige_el_quinto_peor_de_las_500_mas_negociadas():
    c = precios()
    dinero = pd.Series({f"S{i}": 1000 - i for i in range(520)})  # quedan S0 a S499
    c.loc[c.index[:30], "S3"] = np.nan  # sin el año completo: entra S500
    e = ev.elegir(c, dinero)
    assert len(e["perdedoras"]) == 100 and len(e["resto"]) == 400
    assert set(e["perdedoras"]) == {f"S{i}" for i in range(101) if i != 3}
    assert "S500" in e["resto"] and e["beta_perdedoras"] == pytest.approx(1.2, abs=0.01)


def test_la_formacion_no_mira_diciembre():
    c, dinero = precios(), pd.Series({f"S{i}": 1000 - i for i in range(520)})
    antes = ev.elegir(c, dinero)["perdedoras"]
    c.loc[c.index > date(2026, 11, 30), "S0"] *= 9
    assert ev.elegir(c, dinero)["perdedoras"] == antes


def test_califica_solo_las_cinco_sesiones():
    ses = [date(2026, 12, 30), *ev.SESIONES]
    c = pd.DataFrame({"SPY": 100 * 1.01 ** np.arange(6), "A": 10 * 1.03 ** np.arange(6), "B": 10 * 1.02 ** np.arange(6)}, ses)
    lista = {"perdedoras": ["A"], "resto": ["B"], "beta_perdedoras": 1.5, "beta_resto": 1.0}
    r = ev.calificar(lista, c)
    assert r["perdedoras"]["neto_pb"] == pytest.approx(5 * 150 - 40)
    assert r["resto"]["bruto_pb"] == pytest.approx(500)
    with pytest.raises(KeyError):
        ev.calificar(lista, c.iloc[:-1])


def test_no_se_anota_tarde_ni_se_cambia(monkeypatch, tmp_path):
    with pytest.raises(SystemExit):
        ev.registrar(datetime(2026, 12, 30, 21, 0, tzinfo=UTC))
    monkeypatch.setattr(ev, "LISTA", tmp_path / "x.json")
    ev.LISTA.write_text("{}")
    monkeypatch.setattr(ev, "CALIFICA", datetime(2100, 1, 1, tzinfo=UTC))
    with pytest.raises(SystemExit):
        ev.main("datos")
    assert ev.LISTA.read_text() == "{}"


@pytest.mark.parametrize(("nombre", "simbolo", "vale"), [
    ("Apple Inc. Common Stock", "AAPL", True), ("Berkshire Hathaway Inc.", "BRK.B", True),
    ("Alibaba Group Holding Limited American Depositary Shares", "BABA", False), ("Invesco QQQ Trust ETF", "QQQ", False),
    ("Northern Trust Corporation Common Stock", "NTRS", True), ("Foo Acquisition Corp. Units", "FOOU", False),
    ("Bank 5% Preferred", "BAC.PRB", False)])
def test_solo_empresas(nombre, simbolo, vale):
    assert ev.es_empresa(nombre, simbolo) is vale


def test_texto():
    e = {"anotada": "2026-12-26 10:00", "perdedoras": ["A"], "resto": ["B"], "beta_perdedoras": 1.5, "beta_resto": 1.0,
         "corte_rendimiento": -0.2, "ultimo_cierre_usado": "2026-12-24"}
    assert "Pendiente" in ev.texto(e)
    e["resultado"] = {"perdedoras": {"neto_pb": 10.0, "bruto_pb": 50.0, "con_precio": 1.0}, "resto": {"bruto_pb": 1.0}, "spy_pb": 2.0}
    assert "+10 pb" in ev.texto(e)
