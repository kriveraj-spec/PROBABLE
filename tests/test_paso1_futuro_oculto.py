"""Criterios del paso 1: rechazo, espera, bloqueo y futuro oculto. Datos ficticios, sin red."""

from dataclasses import replace
from datetime import UTC, datetime

from demos.paso1_futuro_oculto import (
    cotizaciones_atrasadas,
    cotizaciones_normales,
    ejecutar,
    escenario_barras,
)

DECISION_1030 = datetime(2026, 12, 7, 15, 30, 1, tzinfo=UTC)


def estados(decisiones):
    return [d.estado for d in decisiones]


def test_rechazo_espera_y_observacion_con_cotizacion_vigente():
    d = ejecutar(escenario_barras(), cotizaciones_normales())
    assert estados(d)[:3] == ["ESPERAR (RECHAZO)", "ESPERAR", "OBSERVAR"]


def test_cotizacion_atrasada_bloquea_y_la_senal_vence():
    d = ejecutar(escenario_barras(), cotizaciones_atrasadas())
    assert estados(d)[:4] == ["ESPERAR (RECHAZO)", "ESPERAR", "BLOQUEO", "DESCARTAR"]


def test_sin_limites_aprobados_nunca_hay_entrada():
    for cots in (cotizaciones_normales(), cotizaciones_atrasadas()):
        assert "ENTRADA SIMULADA" not in estados(ejecutar(escenario_barras(), cots))


def test_cotizacion_anterior_a_la_decision_no_sirve():
    solo_vieja = cotizaciones_normales()[:1]
    d = ejecutar(escenario_barras(), solo_vieja)
    assert "OBSERVAR" not in estados(d)
    assert "DESCARTAR" in estados(d)


def test_futuro_oculto_no_cambia_decisiones_previas():
    base = ejecutar(escenario_barras(), cotizaciones_normales())
    barras = escenario_barras()
    barras[-1] = replace(barras[-1], maximo=150.0, minimo=50.0, cierre=140.0, volumen_relativo=9.0)
    alterado = ejecutar(barras, cotizaciones_normales())
    previas = [d for d in base if d.hora <= DECISION_1030]
    assert previas == [d for d in alterado if d.hora <= DECISION_1030]
    assert base != alterado  # el futuro sí cambia lo que se decide después


def test_reproducible():
    a = ejecutar(escenario_barras(), cotizaciones_atrasadas())
    b = ejecutar(escenario_barras(), cotizaciones_atrasadas())
    assert a == b


def test_aviso_incluye_campos_obligatorios():
    texto = ejecutar(escenario_barras(), cotizaciones_normales())[1].aviso()
    for campo in ("Lima", "SIMULACIÓN", "Motivo", "Invalidación", "Próxima revisión"):
        assert campo in texto
