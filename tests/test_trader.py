"""La decisión de trader: junta todo, solo entra con una señal que votó, y con datos vencidos espera."""

from datetime import UTC, datetime

import pandas as pd
import pytest

from probable import consejo, mente, trader

AHORA = datetime(2027, 1, 7, 19, 0, tzinfo=UTC)  # jueves, 14:00 en Nueva York: víspera del informe de empleo
PIEZA = {"id": "empleo", "nombre": "acciones contra bonos", "grupo": "empleo", "papel": "direccion", "lab": "X", "paso": True,
         "evidencia": {"media_pb": 19.5, "error_pb": 6.2, "n": 174, "tramo": "1994–2015"}, "dudas": [],
         "regla": {"evento": "empleo", "entra": -1, "sale": 0, "patas": {"SPY": 1, "TLT": -1},
                   "filtro": {"activo": "SPY", "tipo": "sobre_media50"}}}
CLAVE = "empleo@2027-01-08"


def _mirada(t, posicion=0.5):
    return {"precio": 740.0, "posicion": posicion, "rango_tipico": 0.012, "soporte": {"precio": 735.0}, "resistencia": {"precio": 745.0},
            "tendencia": {"hoy": t, "semana": t, "mes": t}}


@pytest.fixture
def s():
    x = mente.Saber(piezas=[PIEZA])
    x.ojos = {"cierre_vela": "2027-01-07T18:45:00+00:00", "miradas": {"SPY": _mirada("sube"), "TLT": _mirada("baja"), "QQQ": _mirada("sube", 0.97)}}
    x.graficos = {a: {"fecha": "2027-01-06", "cierre": 700.0, "senales": {"a": n, "b": n, "c": -n}} for a, n in (("SPY", 1), ("QQQ", 1), ("TLT", -1))}
    x.rangos = {"SPY": {1: {"fecha": "2027-01-06", "cierre": 700.0, "p05": -0.013, "p95": 0.011, "h": 1}}}
    x.consejo = [{"tipo": "revision", "clave": CLAVE, "pieza": "empleo", "frena": False, "condicion": True}]
    return x


def test_entra_solo_con_la_senal_que_voto_y_dice_los_dos_lados(s):
    spy, tlt, qqq = (trader.decidir(s, a, AHORA) for a in ("SPY", "TLT", "QQQ"))
    assert (spy.accion, tlt.accion, qqq.accion) == ("COMPRAR", "VENDER", "ESPERAR")
    assert "vendo TLT" in spy.porque and spy.salida == "2027-01-08"
    assert qqq.inclina == 1 and qqq.a_favor == 2  # todo a favor, y aun así no apuesta
    assert "pegado al máximo" in " ".join(trader.contar(s, "QQQ", AHORA))
    assert "COMPRAR SPY y VENDER TLT" in " ".join(trader.oportunidades(s, AHORA))


def test_con_datos_vencidos_no_entra_y_lo_dice(s):
    s.ojos["cierre_vela"] = "2027-01-06T20:45:00+00:00"
    d = trader.decidir(s, "SPY", AHORA)
    assert d.accion == "ESPERAR" and "vencidos" in d.porque and d.inclina == 0
    assert "No conté por viejo: gráfico" in " ".join(trader.contar(s, "SPY", AHORA))


def test_no_persigue_despues_de_la_hora_ni_entra_si_se_freno(s):
    assert "no persigo" in trader.decidir(s, "SPY", datetime(2027, 1, 7, 20, 58, tzinfo=UTC)).porque
    for nota, dice in (({"frena": True}, "perseguir"), ({"condicion": False}, "no se cumple"), ({"condicion": None}, "no comprobé")):
        s.consejo = [{"tipo": "revision", "clave": CLAVE, "pieza": "empleo", **nota}]
        d = trader.decidir(s, "SPY", AHORA)
        assert d.accion == "ESPERAR" and dice in d.porque


def test_la_condicion_se_mira_con_la_sesion_anterior():
    ses = [x.date() for x in pd.bdate_range("2026-10-01", periods=60)]
    v = pd.DataFrame({"fecha": ses, "close": range(100, 160)})
    v.loc[v.index[-1], "close"] = 1.0  # el día de la entrada se hunde: al decidir no se sabía
    assert consejo.cumple_filtro(PIEZA["regla"], {"SPY": v}, ses[-1]) is True
    v.loc[v.index[-2], "close"] = 1.0
    assert consejo.cumple_filtro(PIEZA["regla"], {"SPY": v}, ses[-1]) is False
    assert consejo.cumple_filtro(PIEZA["regla"], {"SPY": v.head(20)}, ses[-1]) is None


def test_lo_abierto_va_primero(s):
    s.consejo = [{"tipo": "decision", "accion": "APOSTAR", "clave": "k", "pieza": "z", "nombre": "fin de mes", "entrada": "2027-01-04",
                  "salida": "2027-01-11", "hora_entra": "cierre", "hora_sale": "cierre", "regla": PIEZA["regla"]},
                 {"tipo": "revision", "clave": "k", "pieza": "z", "detalle": {"QQQ": {"lado": "vende"}, "TLT": {"lado": "compra"}}}]
    d = trader.decidir(s, "QQQ", AHORA)
    assert d.accion == "MANTENER" and "vendí QQQ" in d.porque
    assert trader.oportunidades(s, AHORA)[0].startswith("Primero lo abierto")
    s.consejo.append({"tipo": "calificada", "clave": "k", "pieza": "z", "accion": "APOSTAR"})
    assert trader.decidir(s, "QQQ", AHORA).accion == "ESPERAR"


def test_muchos_indicadores_son_una_sola_voz():
    v = [trader.Voz("a", 1, "", ""), trader.Voz("b", -1, "", ""), trader.Voz("c", 0, "", "")]
    assert trader.inclinacion(v) == (0, 0, 2)
    assert trader.inclinacion([v[0]]) == (0, 0, 1)
    assert trader.inclinacion([v[0], v[0], trader.Voz("d", 1, "", "", vieja=True)]) == (1, 2, 2)


def test_anota_antes_de_abrir_y_califica_una_vez(s):
    madrugada = datetime(2027, 1, 7, 9, 0, tzinfo=UTC)
    s.ojos["cierre_vela"] = "2027-01-06T20:45:00+00:00"
    f = trader.anotar(s, madrugada, [])
    assert {x["sesion"] for x in f} == {"2027-01-07"} and {x["base"] for x in f} == {"2027-01-06"} and len(f) == 3
    assert not trader.anotar(s, madrugada, f)
    assert not trader.anotar(s, AHORA, [])  # ya abrió y para mañana aún no hay cierre
    cierres = {("2027-01-07", "SPY"): 707.0, ("2027-01-07", "TLT"): 707.0}
    assert trader.calificar(f, cierres) == 2 and trader.calificar(f, cierres) == 0
    assert {x["activo"]: x.get("acerto") for x in f} == {"SPY": 1, "TLT": 0, "QQQ": None}
    assert "50 % de 2" in trader.marcador(f) and "muy poco" in trader.marcador(f)


@pytest.mark.parametrize(("q", "tipo"), [
    ("¿qué harías con SPY?", "activo"), ("¿compro o vendo Tesla?", "activo"), ("¿qué dicen los indicadores de QQQ?", "activo"),
    ("¿cuál es la mejor oportunidad?", "oportunidad"), ("busca lo mejor", "oportunidad"), ("¿qué compro hoy?", "oportunidad"),
    ("si pongo 100 en SPY, ¿cuánto puedo perder?", "riesgo"), ("¿SPY o QQQ?", "comparar"), ("¿qué hago hoy?", "hoy"),
    ("prueba comprar QQQ un día antes de la Fed", "pedido")])
def test_entiende_cuando_le_piden_decidir(q, tipo):
    assert mente.intencion(q) == tipo


def test_la_mente_contesta_con_la_decision(s):
    r = mente.responder(s, "¿qué harías con SPY?", AHORA)
    assert r["respuesta"].startswith("SPY: COMPRAR (simulación)") and "9 de cada 10" in r["respuesta"]


def test_con_la_bolsa_abierta_una_vela_vieja_del_mismo_dia_no_sirve(s):
    s.ojos["cierre_vela"] = "2027-01-07T15:00:00+00:00"  # 10:00 en Nueva York; ya son las 14:00
    assert "vencidos" in trader.decidir(s, "SPY", AHORA).porque
    s.ojos["cierre_vela"] = "2027-01-07T21:00:00+00:00"  # tras el cierre, la última vela del día sigue valiendo
    assert not trader.voces(s, "SPY", datetime(2027, 1, 7, 23, 30, tzinfo=UTC))[0].vieja


def test_en_un_dia_corto_la_operacion_termina_a_la_una(s):
    s.consejo = [{"tipo": "decision", "accion": "APOSTAR", "clave": "k", "pieza": "z", "nombre": "x", "entrada": "2026-11-20",
                  "salida": "2026-11-27", "hora_entra": "cierre", "hora_sale": "cierre", "regla": PIEZA["regla"]}]
    assert trader.abiertas(s, datetime(2026, 11, 27, 17, 30, tzinfo=UTC))
    assert not trader.abiertas(s, datetime(2026, 11, 27, 19, 0, tzinfo=UTC))


def test_al_vender_el_riesgo_es_que_suba(s):
    s.rangos["TLT"] = {1: {"fecha": "2027-01-06", "cierre": 80.0, "p05": -0.005, "p95": 0.02, "h": 1}}
    assert "vendidos, 1 día de cada 20 perderías más de 2.00" in " ".join(trader.contar(s, "TLT", AHORA))
    assert "comprados, 1 día de cada 20 perderías más de 1.30" in " ".join(trader.contar(s, "SPY", AHORA))
