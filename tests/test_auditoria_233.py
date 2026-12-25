"""Caracterización de 847146b. Actualizar los testigos cuando cambie el motor nocturno."""

import sys
from datetime import date
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from herramientas.auditoria_233 import frontera, mercado, suma_gamma
from probable import experimentador as ex


def test_auditoria_y_descarte_no_penalizan_rasgos_del_explorador():
    from probable import errores

    memoria = errores.cargar()
    ids = {"AUD-233", "LAB-PD1"}
    entradas = [e for e in memoria["errores"] if e["id"] in ids]
    assert len(entradas) == len(ids) and {e["id"] for e in entradas} == ids
    assert all(set(e["causas"]) <= memoria["causas"].keys() for e in entradas)
    assert errores.cicatrices(memoria) == errores.cicatrices(memoria, sin=ids)


def test_salida_en_enero_excluida_desde_238():
    if hasattr(ex, "amplitud"):
        assert frontera(0) is None and frontera(10) is None
        return
    assert frontera(0) == pytest.approx(-4)
    assert frontera(10) - frontera(0) == pytest.approx(1000)


def test_juicio_ya_no_incorpora_entrada_anterior():
    # Corregido en el PR 262: la entrada también debe caer en el tramo.
    idx = pd.bdate_range("2021-12-01", "2022-01-31").date
    precios = np.where(idx < date(2022, 1, 1), 100.0, 110.0)
    m = mercado(pd.DataFrame({"X": precios}, index=idx), [date(2022, 1, 3)])
    e = ex.Espec("fin_mes", "X", 0, 1, "largo")
    r = ex.medir(m, e, ex.VERIFICACION, np.random.default_rng(233))
    assert r["n"] == 0


def test_resolucion_del_metaanalisis():
    sorteos = ex.SORTEOS_VERIFICACION // 10
    suelo = 1 / (sorteos + 1)
    assert round(suelo, 4) < ex.nivel_lord(3, []) < suelo
    if hasattr(ex, "amplitud"):
        idx = pd.bdate_range("2022-01-03", periods=260).date
        entradas = np.arange(10, 250, 20)
        cambio = np.zeros(len(idx))
        cambio[entradas + 1] = 0.02
        precios = 100 * (1 + cambio).cumprod()
        m = mercado(pd.DataFrame({"X": precios, "Y": precios}, index=idx), [])
        r = ex.amplitud(m, entradas, 1, ex.VERIFICACION, np.random.default_rng(233), sorteos)
        assert r["p_direccion"] == pytest.approx(suelo)  # sin redondear
        fino = ex.amplitud(m, entradas, 1, ex.VERIFICACION, np.random.default_rng(233), sorteos, ex.nivel_lord(3, []))
        assert fino["p_direccion"] < ex.nivel_lord(3, [])  # con el nivel del turno, una señal perfecta sí puede pasar


def test_mismos_precios_previos_misma_decision_en_el_cierre():
    # Corregido en el PR 263: el filtro mira una sesión antes de entrar.
    idx = pd.bdate_range("2020-01-01", periods=80).date

    def medir(entrada):
        x = pd.DataFrame({"A": 100.0}, index=idx)
        x.iloc[-2, 0] = entrada
        m = mercado(x, [idx[-1]])
        e = ex.Espec("fin_mes", "A", 0, 1, "largo", "tend_arriba")
        return len(ex.ganancias(m, e))

    assert medir(99) == medir(101)


def test_filtros_no_necesitan_barras_posteriores_al_cierre():
    idx = pd.bdate_range("2017-01-02", periods=400).date
    x = pd.DataFrame({"A": np.random.default_rng(3).lognormal(5, 0.02, len(idx))}, index=idx)
    y = x.copy()
    y.iloc[350:] = 900
    for f in ("tend_arriba", "vol_alta", "vol_baja"):
        a, b = [mercado(z, []).condicion("A", f) for z in (x, y)]
        assert np.array_equal(a[:350], b[:350])


def test_feriado_inferido_por_hueco_y_subasta_fuera_de_rango(tmp_path, monkeypatch):
    monkeypatch.setitem(
        sys.modules, "probable.calendario", SimpleNamespace(FOMC=[], EMPLEO=[], IPC=[])
    )
    d = tmp_path / "calibraciones"
    d.mkdir()
    (d / "subastas_tesoro.json").write_text('{"fechas":["2016-01-13"]}')
    idx = list(pd.bdate_range("2021-02-01", "2021-02-26").date)
    idx.remove(date(2021, 2, 10))
    c = ex.calendarios(idx, raiz=tmp_path)
    assert date(2021, 2, 9) in c["vispera_feriado"]
    # La auditoría halló que esta subasta de 2016 se movía a 2021; main ya lo corrigió (PR 241) y debe seguir vacío.
    assert c["subasta_larga"] == []


def test_costes_por_pata_empate_y_tasa_de_acierto_neto():
    idx = pd.bdate_range("2018-01-01", periods=20).date
    precios = pd.DataFrame({"A": 100.0, "SPY": 100.0}, index=idx)
    precios.iloc[-1, 0] = 100.01
    m = mercado(precios, [idx[-1]])
    m.costos = {"SPY": 0.000236, "A": 0.0006}

    def pb(modo):
        return 10000 * ex.ganancias(m, ex.Espec("fin_mes", "A", 0, 1, modo)).iloc[0]

    assert pb("vs_SPY") == pytest.approx(1 - 6 - 2.36)
    assert pb("largo") == pytest.approx(-5)  # El signo era correcto.
    assert pb("sigue5") == pytest.approx(-6)  # No habría exposición.
    assert pb("corto") == pytest.approx(-7)  # No carga préstamo.


def test_dos_ids_una_exposicion():
    idx = pd.bdate_range("2018-01-01", periods=20).date
    m = mercado(pd.DataFrame({"A": np.arange(len(idx)) + 30.0}, index=idx), [idx[-2]])
    m.eventos["inicio_mes"] = [idx[-1]]
    f = ex.Espec("fin_mes", "A", 0, 1, "largo")
    i = ex.Espec("inicio_mes", "A", -1, 1, "largo")
    assert f.id != i.id
    assert ex.ganancias(m, f).tolist() == ex.ganancias(m, i).tolist()


def test_formula_lord_y_redondeo_puede_invertir_veredicto():
    assert ex.nivel_lord(8, [2, 6]) == pytest.approx(
        ex.W0 * ex.gamma(8) + (ex.ALFA - ex.W0) * ex.gamma(6) + ex.ALFA * ex.gamma(2)
    )
    lo, hi = suma_gamma()
    assert 0.946 < lo < hi < 0.947
    p = 10 / 40001
    assert round(p, 4) < ex.nivel_lord(3, []) < p
