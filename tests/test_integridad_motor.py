"""Regresiones del simulador local, sin datos de mercado ni red."""

from datetime import timedelta
from decimal import Decimal

import pytest

from probable.config import Parametros
from probable.escenario import eventos, registro_demo
from probable.motor import Motor

DEMO = registro_demo()  # evidencia inventada solo para el escenario ficticio


def preparar(tmp_path, comision="0"):
    p = Parametros(comision_por_operacion=Decimal(comision))
    motor = Motor(tmp_path / "registro.jsonl", "DEMO", p, registro=DEMO)
    for e in eventos():
        if e["id"] == "q2":
            return motor, e
        motor.procesar(e)
    raise AssertionError("falta la cotización de entrada")


@pytest.mark.parametrize(
    "cambio",
    [
        {"origen": "2026-12-07T15:30:04Z"},
        {"venta": "NaN"},
        {"compra": "-1"},
        {"compra": "101"},
        {"venta": "Infinity"},
    ],
)
def test_cotizacion_invalida_no_altera_estado(tmp_path, cambio):
    m, q = preparar(tmp_path)
    previo = m.ruta.read_bytes(), m.ultima, m.pendiente.copy(), list(m.avisos)
    with pytest.raises(ValueError):
        m.procesar(q | cambio)
    assert (m.ruta.read_bytes(), m.ultima, m.pendiente, m.avisos) == previo
    m.procesar(q)
    assert len(m.operaciones) == 1


@pytest.mark.parametrize(
    "cambio",
    [
        {"inicio": "2026-12-07T15:59:00Z"},
        {"maximo": "99", "cierre": "100"},
        {"maximo": "NaN"},
        {"cierre": "0"},
    ],
)
def test_barra_invalida_no_caduca_senal(tmp_path, cambio):
    m, q = preparar(tmp_path)
    barra = next(e for e in eventos() if e["id"] == "b22")
    with pytest.raises(ValueError):
        m.procesar(barra | cambio)
    assert m.pendiente and m.avisos[-1].estado == "ESPERAR"
    m.procesar(q)
    assert m.posicion


def test_limite_exacto_de_caducidad(tmp_path):
    m, q = preparar(tmp_path)
    t = m.pendiente["vence"].isoformat()
    m.procesar(q | {"origen": t, "recepcion": t})
    assert m.avisos[-1].estado == "DESCARTAR"
    assert m.posicion is None and m.pendiente is None


@pytest.mark.parametrize("reiniciar", [True, False])
def test_resultado_neto_con_ambas_comisiones(tmp_path, reiniciar):
    m, q = preparar(tmp_path, "0.35")
    m.procesar(q)
    salida = m.posicion["salida_programada"]
    if reiniciar:
        m = Motor(m.ruta, m.activo, m.p, registro=DEMO)
        m.procesar(
            {
                "id": "conc",
                "tipo": "conciliacion",
                "recepcion": q["recepcion"],
                "cantidad": str(m.posicion["cantidad"]),
                "efectivo": str(m.efectivo),
            }
        )
    t = salida.isoformat()
    m.procesar(q | {"id": "fin", "recepcion": t, "origen": t, "compra": q["venta"]})
    assert (
        Decimal(m.operaciones[-1]["resultado"])
        == m.efectivo - m.p.capital_ficticio
        == Decimal("-0.70")
    )


def test_dato_futuro_no_adelanta_salida(tmp_path):
    m, q = preparar(tmp_path)
    m.procesar(q)
    salida = m.posicion["salida_programada"]
    with pytest.raises(ValueError):
        m.procesar(
            q
            | {
                "id": "futuro",
                "origen": salida.isoformat(),
                "recepcion": (salida - timedelta(seconds=1)).isoformat(),
            }
        )
    assert m.posicion and len(m.operaciones) == 1


def test_registro_real_veta_toda_entrada(tmp_path):
    """Con el registro real del cerebro (G01 descartada) el motor no abre ninguna posición."""
    m = Motor(tmp_path / "real.jsonl", "DEMO")
    for e in eventos():
        m.procesar(e)
    assert not m.operaciones
    vetos = [a for a in m.avisos if "Veto del agente de riesgo" in a.motivo]
    assert vetos
    assert "no registrada" in vetos[0].motivo or "sin ventaja demostrada" in vetos[0].motivo


def test_dictamen_se_reproduce_al_reiniciar_aunque_cambie_el_registro(tmp_path):
    from probable.cerebro import Registro

    ruta = tmp_path / "r.jsonl"
    m = Motor(ruta, "DEMO", registro=DEMO)
    for e in eventos():
        m.procesar(e)
    antes = (m.efectivo, len(m.operaciones))
    assert antes[1] > 0
    otra = Motor(ruta, "DEMO", registro=Registro())  # registro vacío: hoy vetaría todo
    assert (otra.efectivo, len(otra.operaciones)) == antes


def test_perdida_del_dia_se_cuenta_por_fecha_de_lima(tmp_path):
    from probable.motor import instante

    m = Motor(tmp_path / "x.jsonl", "DEMO", registro=DEMO)
    m.operaciones.append({"tipo": "venta", "hora": "2026-01-05T15:00:00+00:00", "resultado": "-25"})
    m.operaciones.append({"tipo": "venta", "hora": "2026-01-05T16:00:00+00:00", "resultado": "5"})
    assert m._perdida_del_dia(instante("2026-01-05T17:00:00+00:00")) == Decimal(20)
    assert m._perdida_del_dia(instante("2026-01-06T17:00:00+00:00")) == Decimal(0)


def test_veto_por_perdida_diaria_descarta_la_senal(tmp_path):
    motor, entrada = preparar(tmp_path)
    motor.operaciones.append({"tipo": "venta", "hora": entrada["recepcion"], "resultado": "-30"})
    motor.procesar(entrada)
    assert motor.posicion is None
    assert any("pérdida diaria máxima" in a.motivo for a in motor.avisos)
