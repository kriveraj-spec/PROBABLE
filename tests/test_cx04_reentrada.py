import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from herramientas import cx04_reentrada as m


def ejemplo():
    r = pd.Series([-0.04, 0.01, -0.04, -0.06, 0.01, -0.02, -0.05, 0.02, 0.0])
    q = pd.Series(0.02, index=r.index)
    return m.reentrada(r, q, pd.Series([True] * 4 + [False] + [True] * 4))


def test_retorno_maduro_cumple_incluso_en_el_limite_y_reinicia():
    df = ejemplo()
    assert df.w.tolist() == [0, 0, 0, 0.5, 0.5, 0, 0, 0.5, 0.5]
    assert df.episodio.tolist() == [1, 1, 1, 1, 0, 2, 2, 2, 2]
    assert df.elegible.sum() == 4
    exc = m.lab.cartera(df.r, df.w) - m.lab.cartera(df.r, df.i)
    a = m.episodios(df, exc)
    assert a["episodios"] == 2 and a["dias_recuperados"] == 3
    assert a["sin_mejor_relativo_i"] == pytest.approx(
        100 * np.expm1(min(exc[:5].sum(), exc[5:].sum()))
    )


def test_dos_cierres_y_coincidencia_con_h_e_i():
    x = pd.Series(
        100 * np.exp(np.cumsum(np.random.default_rng(13).normal(0, 0.02, 1000))),
        index=pd.bdate_range("2016-01-04", periods=1000),
    )
    df = m.preparar(x)
    assert (df.i != df.w).any()
    np.testing.assert_array_equal(df.h, m.lab.preparar(x, 8).w)
    np.testing.assert_array_equal(df.i, m.lab.preparar(x, 9).w)
    for j in np.flatnonzero(df.i != df.w)[:5]:
        y = x.copy()
        y.iloc[j - 1 :] *= 0.31
        pd.testing.assert_frame_equal(
            df.drop(columns="r").iloc[: j + 1], m.preparar(y).drop(columns="r").iloc[: j + 1]
        )


def test_permuta_exacto_y_respeta_limites_de_anio_y_tamano():
    df = ejemplo()
    df.index = pd.date_range("2020-12-27", periods=9)
    d = m.azar(df)
    assert d["exacto"] and d["posibles"] == d["evaluados"] == 2
    assert not d["resolucion_suficiente"]
    assert d["p"] == 1
    df.loc[df.index[2], "h"] = 0.25
    a = m.azar(df)
    assert a["posibles"] == 1 and a["p"] == 1
    assert a["azar"] == pytest.approx(m.lab.estadisticas(m.lab.cartera(df.r, df.w))["neto"])


def test_placebo_fecha_no_cambia_presupuesto_y_es_repetible(monkeypatch):
    df = pd.concat([ejemplo()] * 24, ignore_index=True)
    df.index = pd.date_range("2020-10-30", periods=len(df))
    b = m.grupos(df)
    monkeypatch.setattr(m.lab, "SORTEOS", 30)
    for w in m.calendarios(df.w.to_numpy(), df.h.to_numpy(), b, False):
        np.testing.assert_array_equal(w[~df.elegible], df.w[~df.elegible])
        for ii, _ in b:
            np.testing.assert_array_equal(np.sort(w[ii]), np.sort(df.w.to_numpy()[ii]))
    d = m.azar(df)
    assert d == m.azar(df)
    assert not d["exacto"] and d["posibles"] == math.prod(math.comb(len(ii), k) for ii, k in b)
    assert d["p"] == (1 + d["igualan"]) / 31
    assert d["alfa"] == pytest.approx(0.05 / 182)


def test_corte_no_reinicia_una_alarma_y_no_inventa_un_regreso():
    dias = pd.bdate_range("2021-12-30", periods=5)
    r = pd.Series([0.02, -0.04, -0.04, -0.04, 0.01], index=dias)
    q = pd.Series([0.02, 0.02, 0.02, 0.06, 0.02], index=dias)
    df = m.reentrada(r, q, pd.Series(True, index=dias))
    assert df.w.tolist() == [0, 0, 0.5, 0, 0.5]
    assert df.elegible.tolist() == [False, False, True, False, True]
    with pytest.raises(ValueError):
        m.reentrada(r, q.iloc[::-1], df.elegible)


def test_registro_misma_fuente_y_referencias_del_protocolo():
    carpeta = Path(__file__).resolve().parents[1] / "investigacion"

    def cargar(turno):
        return json.loads((carpeta / f"CX04-{turno}_resultado.json").read_text(encoding="utf8"))

    h, i, registro = map(cargar, "HIM")
    assert registro["sha256_spy"] == h["sha256_spy"] == i["sha256_spy"]
    for tramo in ["diseno", "juicio"]:
        a = registro[tramo]
        assert a["h"] == h[tramo]["regla"] and a["i"] == i[tramo]["regla"]
        assert a["spy"] == h[tramo]["spy"]
        assert a["esperas"] + a["dias_recuperados"] == i[tramo]["pesos"]["0"]
        assert a["alfa"] == pytest.approx(0.05 / 182)
        assert a["hasta"] <= ("2021-12-31" if tramo == "diseno" else "2024-12-31")
    j = registro["juicio"]
    assert j["exacto"] and j["posibles"] == j["evaluados"]
    assert j["p"] == j["igualan"] / j["posibles"]
    assert j["minimo_p"] > j["alfa"] and not j["resolucion_suficiente"]
    assert not registro["pasa"]
