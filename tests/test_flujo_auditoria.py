"""Relojes adversarios, selección, prueba exacta y simulación sin datos de mercado."""

import numpy as np
import pandas as pd
import pytest

from investigacion.flujos01.auditoria import fed, marcas, tramos
from investigacion.flujos01.contrastes import lotes, trimestral
from investigacion.flujos01.datos import INV, alinear, coste, horarios, leer, validar
from investigacion.flujos01.eventos import actividad, cierre, eventos, par, reembolso, terceros
from investigacion.flujos01.inferencia import familia, holm, mensual


@pytest.fixture(scope="module")
def h():
    return horarios()


def test_calendarios_independientes(h):
    def leer_csv(nombre):
        t = pd.read_csv(INV / f"flujo_{nombre}.csv", parse_dates=["fecha"], index_col="fecha")
        assert t.index.isin(h.index).all()
        return t

    a = leer_csv("anuncios_tesoro")
    validar(a.index)
    assert a.tipo.value_counts().to_dict() == {"nominal": 275, "TIPS": 75}
    dist = h.index.get_indexer(a.index) - h.index.get_indexer(pd.to_datetime(a.anuncio))
    assert ((dist < 5).sum(), (dist == 5).sum(), (dist > 5).sum()) == (178, 139, 33)
    fechas = leer_csv("fomc").index
    validar(fechas)
    assert len(fechas) == 71 and "2020-03-18" not in fechas and "2017-02-01" in fechas
    eventos = leer_csv("fechas_publicas")
    assert eventos.tipo.value_counts().to_dict() == {"russell": 9, "reembolso": 36}
    assert len(terceros(h.index)) == 35 and "2020-03-20" not in terceros(h.index)


def test_filtrado_en_lectura_de_ambos_relojes(tmp_path):
    ruta = tmp_path / "sintetico.parquet"
    idx = pd.to_datetime(["2015-01-01", "2021-01-01", "2022-01-01", "2025-01-01"], utc=True)
    pd.DataFrame({"t": idx, "c": idx[[0, 1, 3, 2]]}).to_parquet(ruta)
    assert leer(ruta, "t", "c").t.tolist() == [idx[1]]
    with pytest.raises(ValueError):
        validar(idx)


def test_medias_sesiones_y_hora_de_verano(h):
    hor = h.loc[["2024-07-03", "2024-12-02"]]
    ts = pd.to_datetime(
        [
            "2024-07-03 16:45",
            "2024-07-03 17:45",
            "2024-07-03 19:45",
            "2024-12-02 18:45",
            "2024-12-02 20:45",
        ],
        utc=True,
    )
    barras = pd.DataFrame({"timestamp": ts, "open": 1.0, "close": [1.0, 99.0, 100.0, 2.0, 3.0]})
    x = alinear(barras, hor)
    assert x.close.tolist() == [1.0, 3.0]
    assert x.fijo_close.tolist() == [100.0, 3.0]
    assert np.isnan(x.c1400.iloc[0]) and x.c1400.iloc[1] == 2.0
    with pytest.raises(ValueError):
        alinear(pd.concat([barras, barras]), hor)


def test_fed_no_saltar_ni_sustituir_activos():
    idx = pd.bdate_range("2022-01-03", periods=4)
    b = pd.DataFrame({"c1400": [1, np.nan, 2, 3], "c1345": [2, np.nan, 8, 9]}, index=idx)
    d = {"SPY": b, "QQQ": b.fillna(3)}
    assert fed(d, idx, activos=list(d))[0].index.tolist() == [idx[-1]]
    assert len(fed(d, idx, activos=["SPY"], saltar=True)[0]) == 2


def test_unir_ventanas_y_respetar_publicacion():
    idx = pd.bdate_range("2022-01-03", periods=10)
    avisos = pd.DataFrame({"anuncio": idx[[2, 4]]}, index=idx[[6, 8]])
    m = marcas(idx, avisos, 5)
    assert np.flatnonzero(m).tolist() == list(range(2, 9))
    assert np.flatnonzero(marcas(idx, avisos, 5, causal=True)).tolist() == list(range(4, 9))
    assert np.flatnonzero(marcas(idx, avisos, 3, posterior=True)).tolist() == [7, 8, 9]
    r = tramos(pd.Series(np.arange(10.0, 20.0), index=idx), m, "TLT")
    assert len(r) == 1 and r.entrada.iloc[0] == idx[1]
    assert r.bruto.iloc[0] == pytest.approx((1 - 18 / 11) * 10000)
    assert r.coste.iloc[0] == pytest.approx(2.82 + 100 * (idx[8] - idx[1]).days / 365)
    avisos["anuncio"] = avisos.index
    assert not marcas(idx, avisos, causal=True).any()


def test_actividad_solo_hasta_ayer_y_sin_imputacion():
    x = pd.DataFrame({"volume": np.arange(22), "close_raw": 1.0})
    base = actividad(x, x)
    assert base.iloc[:20].isna().all() and base.iloc[20]
    x.loc[20, "volume"] = np.nan
    cambio = actividad(x, x)
    assert cambio.iloc[20] and pd.isna(cambio.iloc[21])


def test_intradia_signo_antes_de_entrada_y_dos_patas():
    b = pd.DataFrame(
        {"close": [100, 102], "c1515": [90, 101], "o1530": [100, 104], "completa": True}
    )
    y = b.assign(close=100, c1515=100, o1530=100)
    r = cierre(b, y)
    assert np.isnan(r.bruto.iloc[0])
    assert r.bruto.iloc[1] == pytest.approx((102 / 104 - 1) * 10000)
    assert r.coste.iloc[1] == pytest.approx(5.0)
    assert cierre(y, y).coste.iloc[1] == 0
    assert cierre(y, b, fijo=True).bruto.iloc[1] == pytest.approx(-r.bruto.iloc[1])


def test_par_no_mira_cierre_de_entrada_y_si_cobra_prestamo(h):
    idx = h.loc["2022-01":"2022-02"].index
    b = pd.DataFrame({"open": 100.0, "close": 100.0}, index=idx)
    datos = {"SPY": b.copy(), "TLT": b}
    datos["SPY"].loc[idx[-7], "close"] = 110.0
    datos["SPY"].loc[idx[-6], "close"] = 90.0
    r = par(datos, anticipo=1)
    assert r.lado.iloc[0] == -1 and par(datos).lado.iloc[0] == 1
    assert r.senal.iloc[0] == idx[-7] and r.entrada.iloc[0] == idx[-6]
    assert par(datos, apertura=True).entrada.iloc[0] == idx[-5]
    assert r.coste.iloc[0] == pytest.approx(5.18 + 100 * (idx[-1] - idx[-6]).days / 365)
    datos["SPY"].loc[idx[-7], "close"] = np.nan
    assert np.isnan(par(datos, anticipo=1).bruto.iloc[0])


def test_reembolso_antes_de_apertura_y_fin_de_semana():
    idx = pd.to_datetime(["2022-02-04", "2022-02-07"])
    b = pd.DataFrame({"open": [91.0, 98.0], "close": [100.0, 101.0]}, index=idx)
    x = reembolso(b, idx[-1:])
    assert x.bruto.iloc[0] == pytest.approx(200)
    assert x.coste.iloc[0] == pytest.approx(coste("TLT") + 300 / 365)


def test_bloques_no_independizan_dias_ni_omiten_igualdades():
    idx = pd.to_datetime(["2022-06-01", "2022-06-02", "2023-06-01", "2024-06-01"])
    assert mensual(pd.Series([1, 1, 1, 1], index=idx)) == 0.125
    assert mensual(pd.Series([1, -1, 1, 1], index=idx)) == 0.25
    serie = pd.Series(1.0, index=pd.date_range("2022-01-01", periods=36, freq="MS"))
    assert mensual(serie) == 1 / 20001


def test_holm_mantiene_seis_y_exige_diseno_y_cobertura():
    assert holm({"a": 0.01, "b": 0.012, "c": 0.08}) == {"a": 0.03, "b": 0.03, "c": 0.08}
    idx = pd.date_range("2016-01-01", "2024-12-01", freq="MS")
    casos = {k: pd.DataFrame({"bruto": 1.0, "coste": 0.1}, index=idx) for k in range(1, 7)}
    casos[2].loc[:"2021", "bruto"] = -1
    casos[3].loc["2024", "bruto"] = np.nan
    r = familia(casos)
    assert r[1]["pasa"] and r[1]["holm"] == pytest.approx(6 / 20001)
    assert not r[2]["pasa"] and r[3]["p"] == 1
    del casos[3]
    with pytest.raises(ValueError):
        familia(casos)


def test_bruto_mismo_dia_salida_entrada_dos_convenciones():
    idx = pd.bdate_range("2021-01-04", periods=13)
    avisos = pd.DataFrame({"anuncio": idx[[0, 5]]}, index=idx[[6, 11]])
    c = pd.Series(100.0, index=idx)
    c.iloc[6] = 110.0
    lab76 = lotes(c, avisos.index)
    unido = tramos(c, marcas(idx, avisos), "TLT")
    assert len(lab76) == 2 and len(unido) == 1
    assert lab76.bruto.sum() < 0 and unido.bruto.iloc[0] == 0
    assert lab76.coste.sum() == pytest.approx(5.64)


def test_trimestre_contra_mes_con_misma_ejecucion(h):
    precios = pd.DataFrame({"close": 100.0, "open": 100.0}, index=h.index)
    d = {"SPY": precios.copy(), "TLT": precios}
    d["SPY"].loc["2022-02-28", "close"] = 120.0
    t = h.loc[:"2022-03"].index
    d["SPY"].loc[t[-7], "close"] = 110.0
    d["SPY"].loc[t[-1], "close"] = 105.0
    r = trimestral(d, par(d, trimestre=True, anticipo=1))
    # Marzo invierte el lado. En junio sólo la trimestral conserva como base
    # el cierre de marzo, por lo que abre y paga aun cuando el precio no varía.
    coste_junio = 5.18 + 100 * 7 / 365
    assert r["trimestre_menos_mes"]["juicio"]["neto"] == pytest.approx((-1000 - coste_junio) / 12)
    assert r["coinciden_juicio"] == 10


def test_familia_completa_desde_relojes_sinteticos(h):
    x = pd.DataFrame(
        {
            "close": 100.0,
            "open": 100.0,
            "c1515": 101.0,
            "o1530": 100.0,
            "completa": h.market_close.dt.hour == 16,
        },
        index=h.index,
    )
    e = pd.DataFrame({"close_raw": 100.0, "volume": np.arange(len(x)) + 1}, index=h.index)
    sin_vx = pd.DataFrame(index=pd.DatetimeIndex([]), columns=["bruto", "coste"], dtype=float)
    casos = eventos({"SPY": x, "IWM": x, "TLT": x}, {"UPRO": e, "SPXU": e}, sin_vx)
    r = familia(casos)
    assert [r[k]["juicio"]["n"] for k in casos] == [747, 12, 3, 0, 12, 12]
    assert r[4]["p"] == 1 and not r[4]["cobertura"]
    assert not any(v["pasa"] for v in r.values())
