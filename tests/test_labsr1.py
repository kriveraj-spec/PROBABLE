import io
import zipfile

import numpy as np
import pandas as pd
import pytest

from herramientas import labsr1 as sr
from herramientas import labsr1b as sb

GICS = [10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60]


def _pais(semilla, impulso=0.0, meses=444):
    g = np.random.default_rng(semilla)
    i = pd.period_range("1988-01", periods=meses, freq="M")
    propio = np.zeros((meses, 11))
    for t in range(1, meses):
        propio[t] = 0.98 * propio[t - 1] + g.normal(0, 1, 11)
    r = 0.005 + g.normal(0, 0.04, (meses, 1)) + g.normal(0, 0.03, (meses, 11)) + impulso * propio
    return pd.DataFrame(r, i, GICS), pd.DataFrame(20.0, i, GICS)


def _zip(t):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("x.csv", t.to_csv(index=False))
    return b.getvalue()


def test_leer_corta_en_2024_y_rechaza_otra_forma():
    t = pd.DataFrame({"gics": [10, 15, 10, 10], "date": ["2024-11-30", "2024-11-30", "2024-12-31", "2025-01-31"], "n": [9, 8, 9, 9], "ret": [0.1, 0.2, 0.3, 9.0]})
    ret, n = sr.leer(_zip(t))
    assert list(ret.index.astype(str)) == ["2024-11", "2024-12"] and ret.loc["2024-12", 10] == 0.3 and n.loc["2024-11", 15] == 8
    with pytest.raises(ValueError, match="dos cifras"):
        sr.leer(_zip(t.assign(gics=101010)))
    with pytest.raises(ValueError, match="Faltan"):
        sr.leer(_zip(t.drop(columns="ret")))


def test_pesos_solo_miran_el_pasado_y_piden_empresas():
    ret, n = _pais(0)
    w, igual = sr.pesos(ret, n)
    assert not w.iloc[:12].to_numpy().any() and np.allclose(w.iloc[12:].sum(axis=1), 1) and np.allclose(igual.iloc[12:], 1 / 11)
    otro = ret.copy()
    otro.iloc[100:] = 0.5
    assert sr.pesos(otro, n)[0].iloc[:101].equals(w.iloc[:101])
    mejor = np.log1p(ret.iloc[38:50]).sum().nlargest(3).index
    assert set(w.columns[w.iloc[50] > 0]) == set(mejor)
    n.iloc[49, GICS.index(mejor[0])] = 4
    assert sr.pesos(ret, n)[0].iloc[50][mejor[0]] == 0


def test_azar_no_pasa_e_impulso_plantado_si():
    for impulso, esperado in ((0.0, False), (0.003, True)):
        paises = {k: sr.medir_pais(*_pais(i, impulso)) for i, k in enumerate(sr.PAISES)}
        res, pais = sr.historico(sr.juntar(paises), sr.TRAMOS), sr.por_pais(paises)
        assert res["juicio"]["n"] == 360
        assert sr.veredicto(res, pais) is esperado
        assert ("no pasa" in sr.informe(res, pais, esperado)) is not esperado


def test_robustez_parte_de_la_misma_regla():
    datos = {k: _pais(i) for i, k in enumerate(list(sr.PAISES)[:3])}
    base = sb.version(datos)
    for k, d in datos.items():
        pd.testing.assert_frame_equal(base[k], sr.medir_pais(*d)[["neto", "x", "costo"]])
    r = sb.estudiar(datos, _pais(9))
    assert r["filas"]["costo doble"]["x"] < r["filas"]["tal como se registró"]["x"] and r["anos"] == 30
    assert "describe, no decide" in sb.informe(r, sb.cobertura({**datos, "usa": _pais(9)}))
