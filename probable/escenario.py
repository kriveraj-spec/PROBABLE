"""Escenario ficticio del paso 3 (lunes 7-dic-2026; Lima = UTC-5). Sin datos reales."""

from datetime import UTC, datetime, timedelta

DURACION = timedelta(minutes=15)


def _h(h, m, s=0):
    return datetime(2026, 12, 7, h, m, s, tzinfo=UTC)


def _barra(id_, inicio, maximo, cierre, vol="1.0", latencia=1):
    return {"id": id_, "tipo": "barra", "inicio": inicio.isoformat(),
            "recepcion": (inicio + DURACION + timedelta(seconds=latencia)).isoformat(),
            "maximo": maximo, "cierre": cierre, "volumen_relativo": vol}


def _cot(id_, origen, recepcion, compra, venta):
    return {"id": id_, "tipo": "cotizacion", "origen": origen.isoformat(),
            "recepcion": recepcion.isoformat(), "compra": compra, "venta": venta}


def _evento(id_, tipo, recepcion, **otros):
    return {"id": id_, "tipo": tipo, "recepcion": recepcion.isoformat(), **otros}


def eventos() -> list[dict]:
    ev = []
    t0 = _h(10, 0)
    for i in range(20):  # historia tranquila bajo 100, con máximo exacto 100.00
        maximo = "100.00" if i == 12 else f"{99.60 + (i % 5) * 0.05:.2f}"
        ev.append(_barra(f"b{i:02d}", t0 + i * DURACION, maximo, "99.50"))
    ev.append(_barra("b20", _h(15, 0), "100.70", "99.30", "1.2"))  # 10:15 Lima, rechazo
    ev.append(_cot("q1", _h(15, 29, 58), _h(15, 29, 59), "100.75", "100.78"))  # anterior
    ev.append(_barra("b21", _h(15, 15), "100.90", "100.80", "1.7"))  # 10:30 Lima, ruptura
    ev.append(_cot("q2", _h(15, 30, 3), _h(15, 30, 3), "100.82", "100.85"))  # entrada
    ev.append(_barra("b22", _h(15, 30), "101.20", "100.40", "1.1"))  # 10:45 Lima
    ev.append(_evento("d1", "desconexion", _h(16, 0)))  # 11:00 Lima, se cae la red
    ev.append(_evento("r1", "reconexion", _h(20, 40)))  # 15:40 Lima, después de 14:30
    ev.append(_cot("q3", _h(20, 40, 5), _h(20, 40, 5), "101.10", "101.14"))  # bloqueada
    ev.append(_evento("c1", "conciliacion", _h(20, 41), cantidad="0.9915",
                      efectivo="900.007225"))
    ev.append(_cot("q4", _h(20, 41, 2), _h(20, 41, 2), "101.05", "101.09"))  # salida tardía
    ev.append(_evento("f1", "fin_sesion", _h(21, 0)))  # 16:00 Lima
    return ev


def registro_demo():
    """Registro del cerebro SOLO para el escenario ficticio: una hipótesis 'G01-demo' con evidencia
    inventada que pasa las tres fases, para poder mostrar y probar el flujo de entrada del motor.
    No sale de las pruebas ni de la demostración; el motor real carga el registro del repositorio,
    donde G01 está descartada y toda entrada queda vetada."""
    from probable.cerebro import Evidencia, Hipotesis, Registro

    r = Registro([Hipotesis("G01-demo", "Escenario ficticio de demostración", "demo", "ficticia",
                            "intradía", "demo", "")])
    e = Evidencia(p=1e-6, exceso=0.001, t=[6.0], ncp=3.0, nota="evidencia inventada (demostración)")
    for fase in ("diseno", "validacion", "prueba_final"):
        r.registrar("G01-demo", fase, e)
    return r
