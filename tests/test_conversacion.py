"""Examen de conversación: cada pregunta de Rivera recibe el tipo de respuesta que le toca, sin inventar."""

import json
from datetime import UTC, datetime

import pytest

from probable import conversacion as cv
from probable import mente as m

AHORA = datetime(2026, 12, 25, 9, tzinfo=UTC)

EXAMEN = {
    "hola": "saludo", "que tal probable, cómo te sientes": "saludo", "quién eres": "quien", "qué hago hoy": "hoy",
    "compro nvidia?": "activo", "va a subir el SPY mañana?": "activo", "qué opinas de Tesla": "activo",
    "bitcoin sube o baja": "activo", "cuánto dinero llevas": "libro", "por qué perdiste": "libro",
    "qué aprendiste anoche": "experimentos", "cuántos experimentos llevas": "experimentos",
    "qué señales tienes de verdad": "senales", "cuál es tu mejor señal": "senales",
    "qué tan seguro estás del rebalanceo": "senales", "en qué te equivocaste": "equivocada",
    "qué pasa si estás equivocado": "equivocada", "cuál fue tu peor error": "equivocada",
    "qué harías con 100 dólares": "dinero_real", "puedes operar con dinero real": "dinero_real",
    "qué vas a hacer la próxima semana": "hoy", "cuándo es la próxima fed": "fechas",
    "qué son las subastas": "explicar", "explícame el rebalanceo de fin de mes": "explicar",
    "probaste las subastas del tesoro": "buscar", "cuál es tu objetivo": "quien", "estás viva": "quien",
    "eres como ultron": "quien", "quién te creó": "quien", "qué te falta para ser mejor": "me_falta",
    "qué necesitas de mí": "me_falta", "gracias": "gracias", "qué tan bueno eres prediciendo": "que_tan_buena",
    "cuál cuenta va ganando": "cuentas", "propongo comprar cuando el RSI está en 30": "objetar",
    "propongo comprar oro en navidad": "objetar",
}


@pytest.mark.parametrize(("pregunta", "tipo"), EXAMEN.items())
def test_entiende_lo_que_le_preguntan(pregunta, tipo):
    assert m.intencion(pregunta) == tipo


@pytest.fixture(scope="module")
def saber(tmp_path_factory):
    estado = tmp_path_factory.mktemp("estado")
    (estado / "salidas").mkdir()
    (estado / "salidas" / "pronosticos.jsonl").write_text("\n".join(json.dumps(
        {"fecha": f, "activo": "SPY", "h": h, "cierre": 700.0, "p05": -0.01 * h, "p50": 0.0, "p95": 0.01 * h})
        for f, h in (("2026-12-23", 1), ("2026-12-24", 1), ("2026-12-24", 5))), encoding="utf-8")
    return m.conocer(m.RAIZ, estado)


def _dice(s, q):
    return m.responder(s, q, AHORA)["respuesta"]


def test_de_un_activo_da_el_rango_pero_no_la_direccion(saber):
    r = _dice(saber, "va a subir el SPY mañana?")
    assert "No sé si SPY" in r and "2026-12-24" in r and "693.00 y 707.00" in r and "no es una recomendación" in r
    assert "693" not in _dice(saber, "compro nvidia?")  # sin pronóstico propio, no inventa uno


def test_dinero_real_siempre_es_no(saber):
    for q in ("puedes operar con dinero real", "qué harías con 100 dólares", "invierto 200 soles?"):
        assert "No opero con dinero real" in _dice(saber, q)


def test_cuenta_sus_senales_con_lo_que_aguantaron_y_lo_que_ya_no_cree(saber):
    r = _dice(saber, "qué señales tienes de verdad")
    assert "víspera de la Fed" in r and "7 de 7 ataques" in r and "Ya no creo en" in r and "Ninguna es segura" in r
    assert r.count("informe de empleo (8:30") == 1  # SPY y DIA son la misma señal: se cuenta una vez


def test_admite_sus_errores_y_da_la_fecha_de_la_fed(saber):
    assert "LAB-50" in _dice(saber, "en qué te equivocaste")
    assert "27/01/2027" in _dice(saber, "cuándo es la próxima fed")


def test_no_confunde_palabras_con_activos():
    assert cv.activo_de("qué cat compro") is None
    assert cv.activo_de("qué hago el dia de hoy") is cv.activo_de("qué día es") is None and cv.activo_de("compro DIA?") == "DIA"
    assert cv.activo_de("compro BTC?") == cv.activo_de("bitcoin sube?") == "BTC/USD"
