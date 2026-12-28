from types import SimpleNamespace

import pytest
from alpaca.common.exceptions import APIError

from herramientas.descargar_barras import con_paciencia


def error(codigo):
    return APIError('{"message": "x"}', SimpleNamespace(response=SimpleNamespace(status_code=codigo)))


def test_espera_ante_demasiados_pedidos_y_sigue():
    respuestas = [error(429), error(429), "barras"]

    def pedir():
        r = respuestas.pop(0)
        if isinstance(r, Exception):
            raise r
        return r

    assert con_paciencia(pedir, espera=0) == "barras"


@pytest.mark.parametrize(("codigo", "veces"), [(429, 3), (403, 1)])
def test_se_rinde_al_final_y_no_repite_otros_errores(codigo, veces):
    llamadas = []

    def pedir():
        llamadas.append(1)
        raise error(codigo)

    with pytest.raises(APIError):
        con_paciencia(pedir, intentos=3, espera=0)
    assert len(llamadas) == veces
