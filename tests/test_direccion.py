"""Pruebas de las decisiones, controles y estado online con datos artificiales."""

import json

import pytest

from probable import direccion as d


def entrenar(n=80):
    m = d.Modelo()
    for i in range(n):
        s = 1 if i % 2 == 0 else -1
        m.aprender(m.predecir(s, 0.5, 0.001), s * 0.01)
    return m


def test_arranque_lento_sin_mutar_y_con_costos():
    m = d.Modelo()
    uno = m.predecir(1, 0.5, 0.001)
    assert uno["dir"] == 0 and uno["p_sube"] == 0.5
    assert uno == m.predecir(1, 0.5, 0.001)
    m.aprender(uno, 0.01)
    dos = m.predecir(1, 0.5, 0.001)
    assert dos["n"] == 1 and dos["frecuencia"] == 2 / 3
    assert dos["p_sube"] == pytest.approx(((1 + 8 * 2 / 3) / 9 + (0.5 + 2 / 3) / 2) / 2)
    assert dos["dir"] == 0
    m = entrenar()
    assert m.predecir(1, 0.5, 0.001)["dir"] == 1
    assert m.predecir(-1, 0.5, 0.001)["dir"] == -1
    assert m.predecir(0, 0.5, 0.001)["dir"] == 0
    caro = m.predecir(1, 0.5, 0.02)
    assert caro["dir"] == 0 and "costos" in caro["motivo"]


def test_el_brier_aprende_de_lo_emitido_incluso_si_pasa_y_reacciona_a_un_giro():
    m = entrenar()
    antes = m.predecir(1, 0.5, 0.001)
    copia = json.loads(json.dumps(antes))
    for i in range(20):
        s = 1 if i % 2 == 0 else -1
        m.aprender(m.predecir(s, 0.5, 0.001), -s * 0.01)
    despues = m.predecir(1, 0.5, 0.001)
    assert antes == copia
    assert despues["p_sube"] < antes["p_sube"]
    assert despues["dir"] == 0 and despues["peso"] < antes["peso"]
    # Dos predicciones simultáneas emitidas antes de conocer las etiquetas.
    m = d.Modelo()
    pred = dict(m.predecir(1, 0.25, 0.001), p_sube=0.9)
    m.aprender(pred, 0.01)
    m.aprender(pred, 0.0)
    assert m.predecir(1, 0.25, 0.001)["ventajas_brier"]["neutral"] == pytest.approx(
        0.98 * (0.25 - 0.1**2) + (0.25 - 0.9**2))


def test_observaciones_antiguas_pierden_peso_aunque_el_contexto_desaparezca():
    m = entrenar()
    for _ in range(100):
        m.aprender(m.predecir(-1, 0.5, 0.001), -0.01)
    p = m.predecir(1, 0.5, 0.001)
    assert p["masa"] < d.MINIMOS and p["dir"] == 0


@pytest.mark.parametrize("clave,valor", [
    ("version", "otra"), ("dir", True), ("contexto", 2), ("costo", -0.1),
    ("p_sube", float("nan")), ("frecuencia", float("inf")), ("referencia", 1.1),
])
def test_pronostico_corrupto_no_modifica_el_aprendizaje(clave, valor):
    m = entrenar()
    p = m.predecir(1, 0.5, 0.001)
    with pytest.raises(ValueError):
        m.aprender(p | {clave: valor}, 0.01)
    for r in (True, -1, float("nan"), float("inf")):
        with pytest.raises(ValueError):
            m.aprender(p, r)
    assert p == m.predecir(1, 0.5, 0.001)
