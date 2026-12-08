"""El pre-registro se niega a etiquetar si C7 objeta y la adenda no responde cada objeción."""

import json

from herramientas.etiquetar import comprobar
from probable.cerebro import Hipotesis, Registro

BASE = {"id": "X-1", "mecanismo": "un mecanismo económico suficientemente explícito", "referencia": "Autor 2020",
        "informacion": "info nueva", "frecuencia": "diaria", "variantes": 1, "n_esperado": 4000, "sigma": 0.01,
        "efecto_esperado": 0.002}


def protocolo(propuesta, adenda=""):
    return f"# P\n\n```propuesta\n{json.dumps(propuesta)}\n```\n{adenda}"


def test_sin_objeciones_se_etiqueta():
    _, obj, pend = comprobar(protocolo(BASE), Registro())
    assert obj == [] and pend == []


def test_objecion_sin_adenda_bloquea_y_con_adenda_pasa():
    p = {**BASE, "efecto_esperado": 1e-6}
    _, obj, pend = comprobar(protocolo(p), Registro())
    assert obj and pend == obj
    adenda = "\n## Adenda C7\n\n- " + obj[0] + ": se acepta como exploratorio.\n\n## Otra sección\n"
    _, _, pend = comprobar(protocolo(p, adenda), Registro())
    assert pend == []
    # una cita fuera de la sección de adenda no cuenta
    _, _, pend = comprobar(protocolo(p, "\n## Otra\n\n" + obj[0]), Registro())
    assert pend == obj


def test_id_repetido_nunca_pasa():
    r = Registro()
    r.agregar(Hipotesis("X-1", "t", "f", "otra", "diaria", "", ""))
    _, _obj, pend = comprobar(protocolo(BASE, "\n## Adenda C7\n\nel id ya existe: una variación necesita un id nuevo"), r)
    assert any(o.startswith("el id ya existe") for o in pend)


def test_alta_propia_sin_resultados_no_cuenta_como_repetida():
    r = Registro()
    r.agregar(Hipotesis("X-1", "t", "f", "info nueva", "diaria", "X-1", "doc"))
    _, obj, pend = comprobar(protocolo(BASE), r)
    assert obj == [] and pend == []
