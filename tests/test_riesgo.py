from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal

from probable.cerebro import Evidencia, Hipotesis, Registro
from probable.riesgo import Contexto, Propuesta, revisar

T = datetime(2026, 12, 8, 15, 0, tzinfo=UTC)
BIEN = Evidencia(p=1e-6, exceso=0.01)


def _registro(validada=True):
    r = Registro([Hipotesis("H", "x", "f", "calendario", "mensual", "H")])
    fases = ("diseno", "validacion", "prueba_final") if validada else ("diseno",)
    for f in fases:
        r.registrar("H", f, BIEN)
    return r


P = Propuesta("H", "SPY", T - timedelta(minutes=1), T - timedelta(seconds=1), Decimal(100), Decimal("0.5"))
C = Contexto(T, True, 0, Decimal(1000))


def test_propuesta_correcta_se_aprueba():
    d = revisar(P, C, _registro())
    assert d.aprobada and d.motivos == []


def test_hipotesis_sin_ventaja_demostrada_se_veta():
    d = revisar(P, C, _registro(validada=False))
    assert not d.aprobada and "sin ventaja demostrada" in d.motivos[0]


def test_registro_real_veta_todo_hoy():
    d = revisar(replace(P, hipotesis="LAB-4"), C, Registro.cargar())
    assert not d.aprobada


def test_cada_regla_veta_por_separado():
    r = _registro()
    casos = {
        "solo se permite simulación": (replace(P, modo="real"), C),
        "señal caducada": (replace(P, hora_senal=T - timedelta(minutes=6)), C),
        "cotización atrasada": (replace(P, hora_cotizacion=T - timedelta(seconds=3)), C),
        "marca de tiempo en el futuro": (replace(P, hora_cotizacion=T + timedelta(seconds=1)), C),
        "sesión cerrada": (P, replace(C, sesion_abierta=False)),
        "sin conexión": (P, replace(C, desconectado=True)),
        "conciliación pendiente": (P, replace(C, conciliacion_pendiente=True)),
        "límite de posiciones": (P, replace(C, posiciones_abiertas=1)),
        "tamaño mayor": (replace(P, cantidad=Decimal(2)), C),
        "no válidos": (replace(P, precio=Decimal(0)), C),
        "pérdida diaria": (P, replace(C, perdida_del_dia=Decimal(20))),
        "no registrada": (replace(P, hipotesis="X"), C),
    }
    for texto, (p, c) in casos.items():
        d = revisar(p, c, r)
        assert not d.aprobada and any(texto in m for m in d.motivos), texto


def test_devuelve_todos_los_motivos():
    d = revisar(replace(P, modo="real", cantidad=Decimal(5)), replace(C, sesion_abierta=False), _registro())
    assert len(d.motivos) == 3


def test_fronteras_y_datos_no_finitos():
    for p, c in [
        (replace(P, hora_senal=T - timedelta(minutes=5)), C),
        (replace(P, hora_senal=P.hora_cotizacion), C),
        (replace(P, hora_senal=T.replace(tzinfo=None)), C),
        (replace(P, precio=Decimal("NaN")), C),
        (P, replace(C, capital=Decimal("Infinity"))),
        (P, replace(C, perdida_del_dia=Decimal(-1))),
    ]:
        assert not revisar(p, c, _registro()).aprobada
