import json

import numpy as np
import pytest

from herramientas.auditar_lab1 import RAIZ
from herramientas.confirmacion_f3 import confirmar, contraste, simular
from probable.fiabilidad import pronosticar
from probable.recuperacion import alertas, estres


@pytest.mark.parametrize("motor", [alertas, confirmar])
def test_sin_futuro_y_equivalencia(motor):
    y = np.random.default_rng(11).binomial(18, 0.23, (4, 100)) / 18
    a, b = motor(y)
    assert (b <= a).all()
    for i in range(100):
        for j in range(4):
            assert a[j, i] == pronosticar(y[j, :i])["cautela"]
    y[:, 50:] = 1
    for antes, despues in zip((a, b), motor(y), strict=True):
        np.testing.assert_array_equal(antes[:, :51], despues[:, :51])


@pytest.mark.parametrize("motor", [alertas, confirmar])
def test_cortos_y_huecos(motor):
    assert not motor(np.ones((1, 20)))[1].any()
    with pytest.raises(ValueError):
        motor(np.array([[0.2, np.nan]]))


def test_pausa_variable_da_un_voto_por_serie():
    a = np.array([[1, 0], [0, 0]], dtype=bool)
    r = contraste(a, np.zeros_like(a), np.array([[1, 0], [1, 1]], dtype=bool))
    assert r["reduccion"] == 0.5


@pytest.mark.parametrize(("nombre", "motor"), [("F2", estres), ("F3", simular)])
def test_repeticion_de_escenarios(nombre, motor):
    registro = json.loads((RAIZ / "coordinacion" / (nombre + ".json")).read_text(encoding="utf-8"))
    r = motor()
    if nombre == "F3":
        r = r["escenarios"]
    for escenario, datos in r.items():
        esperado = registro["resultado"]["escenarios"][escenario]
        for clave, valor in datos.items():
            assert esperado[clave] == pytest.approx(valor)
