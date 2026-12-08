"""Criterios del paso 3 (Tablero y Arquitectura_Tiempo_Real). Datos ficticios, sin red."""

from collections import Counter
from decimal import Decimal

import pytest

from probable.config import Parametros
from probable.escenario import eventos, registro_demo
from probable.motor import Motor, instante

DEMO = registro_demo()  # evidencia inventada solo para el escenario ficticio

ACTIVO = "ACTIVO-FICTICIO"


def correr(ruta, evs):
    m = Motor(ruta, ACTIVO, registro=DEMO)
    for e in evs:
        m.procesar(e)
    return m


def estados(m):
    return [a.estado for a in m.avisos]


def indice(evs, id_):
    return next(i for i, e in enumerate(evs) if e["id"] == id_)


def test_flujo_completo(tmp_path):
    m = correr(tmp_path / "b.jsonl", eventos())
    assert estados(m).count("ENTRADA SIMULADA") == 1
    assert estados(m).count("SALIDA SIMULADA") == 1
    assert m.posicion is None
    venta = m.operaciones[1]
    assert venta["tardia"] is True  # la red volvió después de la salida programada
    assert Decimal(venta["precio"]) == Decimal("101.05")  # precio real recibido, no inventado
    assert m.efectivo == Decimal(1000) + Decimal(venta["resultado"])


def test_tamano_respeta_limites_aprobados(tmp_path):
    m = correr(tmp_path / "b.jsonl", eventos())
    compra = m.operaciones[0]
    monto = Decimal(compra["cantidad"]) * Decimal(compra["precio"])
    p = Parametros()
    assert monto <= p.capital_ficticio * p.fraccion_max_posicion


def test_reinicio_no_duplica_avisos_ni_posiciones(tmp_path):
    evs = eventos()
    corte = indice(evs, "q2") + 1  # se cae justo después de la entrada
    ruta = tmp_path / "b.jsonl"
    correr(ruta, evs[:corte])
    m = correr(ruta, evs)  # reinicio: reenvía todo, incluidos los ya procesados
    claves = [a.clave for a in m.avisos]
    assert len(claves) == len(set(claves))
    assert estados(m).count("ENTRADA SIMULADA") == 1
    assert estados(m).count("SALIDA SIMULADA") == 1
    assert "CONCILIAR" in estados(m)
    eventos_en_bitacora = [ln for ln in ruta.read_text(encoding="utf-8").splitlines()
                           if '"registro": "evento"' in ln]
    ids = Counter(ln.split('"id": "')[1].split('"')[0] for ln in eventos_en_bitacora)
    assert max(ids.values()) == 1


def test_reinicio_reconstruye_el_mismo_estado(tmp_path):
    evs = eventos()
    corte = indice(evs, "q2") + 1
    ruta = tmp_path / "b.jsonl"
    antes = correr(ruta, evs[:corte])
    despues = Motor(ruta, ACTIVO, registro=DEMO)
    assert despues.posicion == antes.posicion
    assert despues.efectivo == antes.efectivo
    assert despues.avisos[: len(antes.avisos)] == antes.avisos
    assert despues.conciliacion_pendiente  # conciliar antes de actuar


def test_tras_reinicio_no_se_entra_sin_conciliar(tmp_path):
    evs = eventos()
    corte = indice(evs, "b21")  # se cae antes de la ruptura
    ruta = tmp_path / "b.jsonl"
    correr(ruta, evs[:corte])
    m = correr(ruta, evs[corte: indice(evs, "q2") + 1])
    assert "ENTRADA SIMULADA" not in estados(m)
    assert m.posicion is None


def test_futuro_alterado_no_cambia_decisiones_previas(tmp_path):
    evs = eventos()
    base = correr(tmp_path / "a.jsonl", evs)
    alterados = [dict(e) for e in evs]
    for e in alterados[indice(evs, "b22"):]:
        if e["tipo"] == "barra":
            e.update(maximo="150.00", cierre="140.00")
        if e["tipo"] == "cotizacion":
            e.update(compra="90.00", venta="90.05")
    otro = correr(tmp_path / "b.jsonl", alterados)
    corte = instante(evs[indice(evs, "q2")]["recepcion"])
    def previos(m):
        return [a for a in m.avisos if instante(a.hora) <= corte]
    assert previos(base) == previos(otro)
    assert base.avisos != otro.avisos


def test_desconexion_conserva_posicion_y_avisa(tmp_path):
    evs = eventos()
    m = correr(tmp_path / "b.jsonl", evs[: indice(evs, "d1") + 1])
    assert m.posicion is not None  # no se asume cierre
    assert "posición ficticia abierta" in m.avisos[-1].motivo


def test_salida_bloqueada_hasta_conciliar(tmp_path):
    evs = eventos()
    m = correr(tmp_path / "b.jsonl", evs[: indice(evs, "q3") + 1])
    assert m.avisos[-1].estado == "BLOQUEO"
    assert m.posicion is not None


def test_conciliacion_incorrecta_genera_incidente(tmp_path):
    evs = [dict(e) for e in eventos()]
    evs[indice(evs, "c1")]["cantidad"] = "2.0000"
    m = correr(tmp_path / "b.jsonl", evs)
    assert "INCIDENTE" in estados(m)
    assert "SALIDA SIMULADA" not in estados(m)
    assert m.posicion is not None


def test_cotizacion_atrasada_bloquea_entrada(tmp_path):
    evs = [dict(e) for e in eventos()]
    q2 = evs[indice(evs, "q2")]
    q2["origen"] = "2026-12-07T15:29:59+00:00"  # se recibe 4 s después de originarse
    q2["recepcion"] = "2026-12-07T15:30:03+00:00"
    m = correr(tmp_path / "b.jsonl", evs)
    assert "ENTRADA SIMULADA" not in estados(m)


def test_fin_de_sesion_impide_entradas(tmp_path):
    evs = eventos()
    i = indice(evs, "q1")  # la sesión termina antes de la ruptura
    fin = {"id": "f0", "tipo": "fin_sesion", "recepcion": "2026-12-07T15:20:00+00:00"}
    m = correr(tmp_path / "b.jsonl", evs[:i] + [fin] + evs[i: indice(evs, "q2") + 1])
    assert "ENTRADA SIMULADA" not in estados(m)
    assert "OBSERVAR" in estados(m)


def test_vela_abierta_se_rechaza(tmp_path):
    e = dict(eventos()[0])
    e["recepcion"] = e["inicio"]  # llega antes de cerrar
    with pytest.raises(ValueError, match="vela abierta"):
        Motor(tmp_path / "b.jsonl", ACTIVO, registro=DEMO).procesar(e)


def test_orden_temporal(tmp_path):
    evs = eventos()
    m = correr(tmp_path / "b.jsonl", evs[1:2])
    with pytest.raises(ValueError, match="orden temporal"):
        m.procesar(evs[0])


def test_hora_sin_zona_se_rechaza():
    with pytest.raises(ValueError):
        instante("2026-12-07T15:00:00")
