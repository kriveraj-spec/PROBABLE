import json

import pytest

from herramientas import estres_direccion as ed


def test_dos_denominadores_y_control_en_las_mismas_ventanas():
    m = ed._Medidas()
    m.registrar({"p_sube": 0.9, "frecuencia": 0.7, "dir": 0}, -0.02)
    abstencion = m.resumen()
    assert abstencion["cobertura"] == 0
    assert abstencion["acierto"] is abstencion["neto_pb"] is abstencion["sobre_deriva_pb"] is None
    m.registrar({"p_sube": 0.2, "frecuencia": 0.6, "dir": -1}, -0.005)
    m.registrar({"p_sube": 0.8, "frecuencia": 0.6, "dir": 1}, -0.001)
    r = m.resumen()
    assert r["cobertura"] == 2 / 3
    assert r["brier"] == pytest.approx((0.9**2 + 0.2**2 + 0.8**2) / 3)
    assert r["brier_frecuencia"] == pytest.approx((0.7**2 + 2 * 0.6**2) / 3)
    assert r["brier_referencia"] == 0.25
    assert r["acierto"] == 0.5
    assert r["neto_pb"] == pytest.approx(15)
    assert r["sobre_deriva_pb"] == pytest.approx(50)


def test_escenarios_adversariales_sin_ajuste():
    for s in (-1, 1):
        assert ed._retorno("moneda", s, 0.55, False) == -0.005
        assert ed._retorno("deriva", s, 0.55, False) == 0.005
        assert ed._retorno("cola", s, 0.84, False) == 0.001
        assert ed._retorno("cola", s, 0.85, False) == -0.02
        assert ed._retorno("continuacion", s, 0.75, True) == -s * 0.005
        assert ed._retorno("inversion", s, 0.7, False) == s * 0.005
        assert ed._retorno("inversion", s, 0.7, True) == -s * 0.005
        assert abs(ed._retorno("bajo_costo", s, 0.7, False)) < ed.COSTO


def test_reproduccion_y_segmentos_de_la_inversion():
    r = ed.simular(2, 44)
    assert json.loads(json.dumps(r, allow_nan=False)) == ed.simular(2, 44)
    assert len(r["escenarios"]) == 6
    for m in r["escenarios"].values():
        assert m["ventanas"] == 88
        assert m["brier_referencia"] == 0.25
    t = r["tramos_inversion"]
    assert t["primeros_20"]["ventanas"] == 40
    assert t["antes"]["ventanas"] == t["despues"]["ventanas"] == 44
    total = r["escenarios"]["inversion"]
    assert total["decisiones"] == t["antes"]["decisiones"] + t["despues"]["decisiones"]
    assert total["brier"] == pytest.approx((t["antes"]["brier"] + t["despues"]["brier"]) / 2)


def test_orden_de_aprendizaje_y_aislamiento(monkeypatch):
    eventos = []

    class Espia:
        def __init__(self):
            eventos.append("inicio")

        def predecir(self, contexto, referencia, costo):
            assert contexto in (-1, 1) and referencia == 0.5 and costo == 0.0005
            eventos.append("predecir")
            return {"dir": 0, "p_sube": 0.5, "frecuencia": 0.5}

        def aprender(self, pred, retorno):
            eventos.append("aprender")
            pred["p_sube"] = float(retorno > 0)

    monkeypatch.setattr(ed, "Modelo", Espia)
    r = ed.simular(2, 4)
    assert eventos == (["inicio"] + ["predecir", "aprender"] * 4) * 12
    assert all(m["brier"] == 0.25 for m in r["escenarios"].values())
