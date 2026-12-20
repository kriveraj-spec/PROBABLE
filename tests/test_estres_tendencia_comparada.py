"""Controles de la evaluación sintética de tendencia a dos horas."""

import json

import pytest

from herramientas import estres_tendencia_comparada as estres


def test_inversion_solo_cambia_el_resultado_desde_la_sesion_81():
    original = list(estres.serie("persistencia"))
    inversion = list(estres.serie("inversion"))
    assert len(original) == len(inversion) == 160
    assert original[:80] == inversion[:80]
    assert [(dia, signo, -r) for dia, signo, r in original[80:]] == inversion[80:]
    assert len({dia for dia, _, _ in original}) == 160
    with pytest.raises(ValueError):
        list(estres.serie("desconocido"))


def test_una_prediccion_por_sesion_y_solo_etiquetas_previas(monkeypatch):
    secuencia = list(estres.serie("ruido"))
    llamadas = []

    def observar(rasgos, cerebros, historia, costo, riesgo, vetos):
        i = len(llamadas)
        assert len(historia) == i
        fecha, signo, _ = secuencia[i]
        assert rasgos == dict.fromkeys(estres.RASGOS, signo)
        assert cerebros == {"v1": 0.5 + 0.15 * signo, "v2": 0.5, "v3": 0.5}
        assert costo == 0.00025 and riesgo and not vetos
        if i:
            previa = historia[-1]
            assert previa["fecha"] == secuencia[i - 1][0] < fecha
            assert previa["r"] == previa["ejecutable"] == secuencia[i - 1][2]
            assert previa["id"] == i - 1
        llamadas.append(fecha)
        return {"id": i}

    monkeypatch.setattr(estres, "predecir", observar)
    assert len(estres.recorrer("ruido")) == len(llamadas) == 160


def test_brier_incluye_esperas_y_costos_solo_penalizan_las_entradas():
    fila = {"dir": 1, "p": 0.75, "base": 0.5, "sin_grafico": 0.5, "grafico": 0.75,
            "r": 0.005, "ejecutable": 0.001, "costo": 0.00025}
    espera = fila | {"dir": 0, "r": -0.005}
    ambos = estres.resumen([fila, espera])
    assert ambos["brier"] == 0.3125
    assert ambos["brier_base"] == ambos["brier_sin_grafico"] == 0.25
    assert ambos["cobertura"] == ambos["acierto_inclinacion"] == 0.5
    assert ambos["acierto_entradas"] == 1.0
    assert ambos["neto_pb_por_oportunidad"] == 3.75
    assert ambos["neto_doble_costo_pb_por_oportunidad"] == 2.5
    solo_espera = estres.resumen([espera])
    assert solo_espera["acierto_entradas"] is None
    assert solo_espera["neto_pb_por_oportunidad"] == 0


def test_reproducible_y_acierto_alto_no_implica_ganancia():
    informe = estres.simular()
    assert informe == estres.simular()
    json.dumps(informe, allow_nan=False)
    assert informe["semilla"] == 197
    casos = informe["casos"]
    assert set(casos) == {"persistencia", "inversion", "ruido", "cola"}
    assert casos["inversion"]["antes"]["oportunidades"] == 80
    assert casos["inversion"]["despues"]["oportunidades"] == 80
    assert casos["cola"]["seguir_siempre"] == {"acierto": 0.9, "neto_pb_por_oportunidad": -14.5}
    for m in casos.values():
        assert m["oportunidades"] == 160
        assert 0 <= m["brier"] <= 1
        diferencia = m["neto_pb_por_oportunidad"] - m["neto_doble_costo_pb_por_oportunidad"]
        assert diferencia == pytest.approx(informe["costo_pb"] * m["cobertura"], abs=1e-6)
