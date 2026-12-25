"""Reloj, memoria, costes y controles de exposición. Todo el mercado es ficticio."""

import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from herramientas import cx04 as lab


def mercado():
    dias = pd.bdate_range("2018-01-02", "2020-12-31")
    r = np.random.default_rng(261).normal(0.0002, 0.015, (len(dias), 4))
    return pd.DataFrame(
        100 * np.cumprod(1 + r, axis=0), index=dias, columns=["spy", "tlt", "gld", "qqq"]
    )


def test_la_memoria_aprende_sin_aceptar_y_se_apaga():
    sale = np.tile([True, False], 11)
    precio = np.array([100, 98] * 5 + [100, 110] * 6)
    w, registro = lab.memoria(sale, precio)
    assert w[:10].all() and w[10] == 0
    assert registro[5]["positivos"] == 5 and registro[5]["previos"] == 5
    assert w[12] == 1 and registro[-1]["positivos"] == 0
    assert all(z["fin"] < y["inicio"] for z, y in itertools.pairwise(registro))


def test_no_aprender_de_episodio_inconcluso():
    _, d = lab.memoria(np.array([True] * 7), np.arange(1.0, 8.0))
    assert len(d) == 1 and "ahorro" not in d[0]


@pytest.mark.parametrize("k", [1, 2, 3, 4, 5, 6, 7])
def test_reescribir_cierre_actual_y_futuro_no_altera_decision(k):
    def emitir(x):
        if k == 4:
            return lab.analogos(x, {})[0]
        if k == 5:
            return lab.debate(x)[0]
        if k in (6, 7):
            return lab.cuota(x, obligatoria=k == 6)[0]
        return lab.posiciones(x, k)

    x = mercado()
    original = emitir(x)
    for corte in [250, 251, 252, 253, 260, 261, 262, 500]:
        y = x.copy()
        y.iloc[corte:] *= [3.0, 4.0, 0.1, 5.0]
        np.testing.assert_array_equal(emitir(y)[: corte + 1], original[: corte + 1])


def test_analogo_no_puede_recordar_la_segunda_pasada():
    x = mercado()
    archivo = {}
    _, a = lab.analogos(x, archivo)
    assert a["consultas"] == 34 and sum(map(len, archivo.values())) == 34
    assert min(d for grupo in archivo.values() for d, _ in grupo).month == 3
    cambiado = x.copy()
    cambiado.iloc[-1] *= 100
    otra = {}
    lab.analogos(cambiado, otra)

    def previas(m):
        return {d: clave for clave, grupo in m.items() for d, _ in grupo}

    assert previas(otra) == previas(archivo)
    with pytest.raises(ValueError):
        lab.analogos(x, archivo)


def test_el_critico_separa_concentracion_y_riesgo():
    d = np.zeros((63, 2))
    d[:2, 1] = 0.1
    assert lab.argumentos(d) == (False, False)
    d[2:, 1] = 0.002
    assert lab.argumentos(d) == (True, False)
    d[3, 1] = -0.03
    assert lab.argumentos(d) == (True, True)


def test_coste_de_las_dos_patas_incluido_el_cierre():
    w = np.array([1, 2, 2, 1])
    r = np.zeros((4, 2))
    assert np.exp(lab.libro(w, r).sum()) == pytest.approx((1 - 0.000118) ** 4 * (1 - 0.0003) ** 2)
    with pytest.raises(ValueError):
        lab.libro(w, np.zeros(4))


def test_cuota_y_controles_por_contabilidad_independiente():
    x = mercado()
    w, bloques, veces = lab.cuota(x)
    assert len(bloques) == sum(veces) > 0
    assert (w == 2).sum() == 5 * len(bloques)
    assert np.count_nonzero(np.diff(w)) == 2 * len(bloques)
    r = x[["spy", "qqq"]].pct_change().to_numpy()[1:]
    fijo, azar = lab.controles(bloques, r)
    # Construir un universo corto donde se puedan recalcular las 10.000 carteras.
    assert np.isfinite([fijo, azar]).all()
    b = bloques[0]
    elecciones = np.random.default_rng(261).integers(0, 3, 10000)
    esperados = []
    for inicio in b:
        cartera = np.ones(len(r), dtype=int)
        cartera[inicio : inicio + 5] = 2
        esperados.append(lab.resumen(lab.libro(cartera, r))[0])
    fijo, azar = lab.controles([b], r)
    assert fijo == pytest.approx(esperados[0])
    assert azar == pytest.approx(np.median(np.array(esperados)[elecciones]))


def test_no_se_pierden_intentos_ni_presupuesto():
    assert lab.presupuesto(7, 1121)["resolucion_suficiente"]
    assert lab.presupuesto(5, 752)["resolucion_suficiente"]
    assert not lab.presupuesto(6, 752)["resolucion_suficiente"]
    assert not lab.presupuesto(6, 840)["resolucion_suficiente"]
    fichero = Path(__file__).resolve().parents[1] / "investigacion" / "CX04_resultados.json"
    t = json.loads(fichero.read_text(encoding="utf8"))["vueltas"]
    assert list(t) == list("ABCDEFG")
    for k, v in enumerate(t.values(), 1):
        assert v["resolucion_suficiente"] == (k != 6)
        assert v["alfa"] == pytest.approx(0.05 / (k * (k + 1)))
        assert not v["pasa"]
        for fase in ("diseno", "juicio"):
            assert v[fase]["p"] >= 1 / v[fase]["n"]
            assert v[fase]["spy"] == t["A"][fase]["spy"]


def test_nulo_condicional_contra_todas_las_carteras():
    x = mercado().iloc[:20]
    r = x[["spy", "qqq"]].pct_change().to_numpy()[1:]
    w = np.ones(len(r), dtype=int)
    vacio = lab.condicionado(x.index, w, r)
    assert vacio["denominador"] == 1 and vacio["p_condicional"] == 1
    riqueza = []
    for i in range(1, 14):
        w[:] = 1
        w[i : i + 5] = 2
        riqueza.append(lab.resumen(lab.libro(w, r))[0])
    c = lab.condicionado(x.index, w, r)
    assert c["denominador"] == 13 and c["exacto"]
    assert c["p_condicional"] == pytest.approx(np.mean(np.array(riqueza) >= riqueza[-1]))
    assert c["azar_condicional"] == pytest.approx(np.median(riqueza))
    w[-1] = 2
    with pytest.raises(ValueError):
        lab.condicionado(x.index, w, r)


def test_conserva_empates_y_meses_en_montecarlo():
    x = mercado()
    w, bloques, _ = lab.cuota(x)
    c = lab.condicionado(x.index, w, np.zeros((len(w), 2)))
    assert not c["exacto"] and c["denominador"] == 100001
    assert c["meses_activos"] == len(bloques) and c["p_condicional"] == 1
