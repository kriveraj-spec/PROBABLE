"""LAB-MM2: sin mirar adelante, contratos retirados, financiación y costos."""

import io
import zipfile
from datetime import UTC, date, datetime, timedelta

import numpy as np
import pandas as pd
import pytest

from herramientas import labmm2 as mm

DIAS = [date(2022, 1, 1) + timedelta(days=k) for k in range(140)]
NOMBRES = [*mm.MAYORES, *[f"M{i:02d}USDT" for i in range(28)]]


def _panel(semilla=0):
    rng = np.random.default_rng(semilla)
    c = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.03, (len(DIAS), len(NOMBRES))), axis=0)), DIAS, NOMBRES)
    return c, c * 0 + 1e6 + np.arange(len(NOMBRES)), c * 0.0


def _zip(texto):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("x.csv", texto)
    return b.getvalue()


@pytest.mark.parametrize("nota", [mm.impulso, mm.financiacion_barata])
def test_cruzada_no_mira_adelante(nota):
    c, v, f = _panel()
    f = f + np.random.default_rng(2).normal(0, 1e-4, f.shape)
    a = mm.cruzada(c, v, f, nota)
    corte = a.fecha.iloc[5]
    futuro = [d for d in DIAS if d > corte]
    c2, v2, f2 = c.copy(), v.copy(), f.copy()
    rng = np.random.default_rng(9)
    c2.loc[futuro] *= rng.uniform(0.2, 5, (len(futuro), len(NOMBRES)))
    v2.loc[futuro] *= rng.uniform(0.2, 5, (len(futuro), len(NOMBRES)))
    f2.loc[futuro] += 0.01
    b = mm.cruzada(c2, v2, f2, nota)
    pd.testing.assert_frame_equal(a.iloc[:6], b.iloc[:6])
    assert len(a) > 10


def test_cartera_es_neutral_y_usa_un_capital():
    w = mm.cartera(pd.Series(np.arange(50.0)))
    assert (w > 0).sum() == 10 and w.sum() == pytest.approx(0) and w.abs().sum() == pytest.approx(1)
    assert w[49] > 0 > w[0]


def test_impulso_constante_gana_y_paga_solo_el_primer_cambio():
    c, v, f = _panel()
    crece = np.linspace(-0.01, 0.01, len(NOMBRES))
    c = pd.DataFrame(100 * (1 + crece) ** np.arange(len(DIAS))[:, None], DIAS, NOMBRES)
    ev = mm.cruzada(c, v, f, mm.impulso)
    assert ev.costo.iloc[0] == pytest.approx(mm.COSTO_PERP) and ev.costo.iloc[1:].max() == pytest.approx(0)
    assert (ev.neto > 0).all()


def test_el_comprado_paga_la_financiacion_y_el_vendido_la_cobra():
    c, v, f = _panel()
    c[:] = 100.0
    f["M27USDT"], f["M26USDT"] = 0.001, -0.001  # cara: se vende; barata: se compra. Las dos cobran
    ev = mm.cruzada(c, v, f, mm.financiacion_barata)
    n = len(NOMBRES) // mm.QUINTO
    assert ev.cobrado.iloc[1] == pytest.approx(2 * 0.007 * 0.5 / n)


def test_contrato_retirado_sale_al_ultimo_precio():
    c, _, f = _panel()
    a, z = date(2022, 3, 6), date(2022, 3, 13)
    c.loc[date(2022, 3, 9), "M05USDT"] = 1.0
    c.loc[c.index > date(2022, 3, 9), "M05USDT"] = np.nan
    r, _ = mm.semana(c, f, a, z, ["M05USDT"])
    assert r.iloc[0] == pytest.approx(1 / c.at[a, "M05USDT"] - 1)


def test_financiacion_incompleta_cuenta_como_dato_faltante():
    c, _, f = _panel()
    a, z = date(2022, 3, 6), date(2022, 3, 13)
    f.loc[date(2022, 3, 10), "M05USDT"] = np.nan  # hueco con el contrato vivo
    c.loc[c.index > date(2022, 3, 9), "M06USDT"] = np.nan  # retirado: sin pago ese día ni después
    f.loc[f.index >= date(2022, 3, 9), "M06USDT"] = np.nan
    _, g = mm.semana(c, f, a, z, ["M05USDT", "M06USDT", "M07USDT"])
    assert np.isnan(g["M05USDT"]) and g["M06USDT"] == 0 and g["M07USDT"] == 0


def test_c3_neutral_cobra_sobre_la_letra_y_se_queda_fuera_si_no_compensa():
    c, _, f = _panel()
    letra = pd.Series({date(2021, 12, 31): 0.02})
    f[mm.MAYORES] = 0.0003  # 11 % anual
    ev = mm.c3_base(c, c, f, letra).iloc[2:]
    assert ev.neto.to_numpy() == pytest.approx(0.0021 / 1.5 - 0.02 * 7 / 365)
    f[mm.MAYORES] = 0.00001
    assert (mm.c3_base(c, c, f, letra).iloc[2:].neto == 0).all()


def test_leer_con_y_sin_encabezado_y_pago_de_medianoche(monkeypatch):
    ms = int(datetime(2022, 1, 2, tzinfo=UTC).timestamp() * 1000)
    fila = f"{ms},1,2,3,4,5,6,7,8,9,10,11\n"
    for texto in (fila, "open_time,o,h,l,c,v,ct,qv,n,tb,tq,i\n" + fila):
        assert mm.leer(_zip(texto), [0, 4, 7]).iloc[0].tolist() == [ms, 4, 7]
    monkeypatch.setattr(mm, "listar", lambda *a: ["x-fundingRate-2022-01.zip", "x-fundingRate-2025-01.zip"])
    monkeypatch.setattr(mm, "_get", lambda k: _zip(f"calc_time,h,r\n{ms + 3},8,0.0001\n{ms + 8 * 3600000},8,0.0002\n"))
    s = mm.pagos("X")
    assert s[date(2022, 1, 1)] == pytest.approx(0.0001) and s[date(2022, 1, 2)] == pytest.approx(0.0002)


def test_listar_recorre_paginas(monkeypatch):
    paginas = {"": b"<IsTruncated>true</IsTruncated><Key>a</Key><Key>b</Key>", "b": b"<IsTruncated>false</IsTruncated><Key>c</Key>"}
    monkeypatch.setattr(mm, "_get", lambda url, **p: paginas[p["marker"]])
    assert mm.listar("p", False) == ["a", "b", "c"]
