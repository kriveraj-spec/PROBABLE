from datetime import UTC, date, datetime, time, timedelta

import pytest

from herramientas import consejo as cli
from probable import consejo as co
from probable import mente as m
from probable import sombra_mente as sm

AHORA = datetime(2027, 1, 4, 9, 3, tzinfo=UTC)


def _p(**k):
    return {"id": "x", "nombre": "x", "grupo": "x", "papel": "direccion", "lab": "LAB-X", "paso": True, "dudas": [],
            "evidencia": {"media_pb": 40.0, "p": 0.01}, **k}


def _vivo(n, media, sd=10.0, pieza="x"):
    return [{"tipo": "calificada", "pieza": pieza, "accion": "ESCUCHAR", "tamano": 0.0,
             "neto_pb": media + (sd if i % 2 else -sd)} for i in range(n)]


def test_las_piezas_reales_se_leen_y_solo_vota_lo_que_paso_su_prueba():
    piezas = co.leer_piezas()
    w = co.pesos(piezas, [])
    assert {k for k, x in w.items() if x["vota"]} == {"empleo"}
    w1 = co.pesos(piezas, [], **co.PRIMERA)
    assert {k for k, x in w1.items() if x["vota"]} == {"fed", "rebalanceo", "rebalanceo_pares", "empleo"}
    assert 0.75 < w["fed"]["prob"] < 0.80 and w["fed"]["prob"] > co.pesos(piezas, [], con_vieja=False)["fed"]["prob"]
    for p in piezas:
        assert p["dudas"] is not None and p["lab"], p["id"]
        if w[p["id"]]["vota"]:
            assert p["paso"] is True and p["papel"] == "direccion" and p["regla"]


def test_encoge_y_cada_duda_corta_a_la_mitad():
    limpio, dudoso = co.pesar(_p(), tau=20), co.pesar(_p(dudas=["a"]), tau=20)
    assert 0 < limpio["peso"] < 40 and dudoso["peso"] == pytest.approx(limpio["peso"] / 2, abs=0.1)
    debil = co.pesar(_p(evidencia={"media_pb": 200.0, "p": 0.30}))  # mucho pb pero casi todo ruido
    assert 0 < co.pesar(_p())["prob"] < limpio["prob"]  # la previa de hoy desconfía más
    assert not debil["vota"] and debil["peso"] == 0


def test_lo_nuevo_no_pesa_hasta_que_lo_demuestra_en_vivo_y_lo_validado_puede_perder_el_voto():
    nueva = _p(paso=False)
    assert not co.pesar(nueva)["vota"]
    v = co.vivido(_vivo(19, 30.0))["x"]
    assert not co.pesar(nueva, v)["vota"]  # todavía no llega a 20
    v = co.vivido(_vivo(20, 30.0))["x"]
    assert co.pesar(nueva, v)["vota"]
    ruido = co.vivido(_vivo(20, 5.0, 10.0))["x"]  # t = 2,2: alcanza sola, no entre 12 que lo intentan
    assert co.pesar(nueva, ruido, 1)["vota"] and not co.pesar(nueva, ruido, 12)["vota"]
    malo = co.vivido(_vivo(20, -40.0))["x"]
    assert not co.pesar(_p(), malo)["vota"]
    assert not co.pesar(_p(papel="extremos"), v)["vota"]


def _agenda(hoy, dias=14):
    ses = sm.sesiones_nyse(date(2026, 11, 1), date(2027, 3, 15))
    return co.agenda(co.leer_piezas(), ses, sm.calendarios_futuros(ses), hoy, hoy + timedelta(days=dias))


def test_agenda_usa_las_reglas_de_cada_laboratorio():
    a = {v["pieza"]: v for v in _agenda(date(2027, 1, 4), 25)}
    assert (a["empleo"]["entrada"], a["empleo"]["salida"]) == ("2027-01-07", "2027-01-08")
    assert (a["fed"]["entrada"], a["fed"]["hora_entra"], a["fed"]["salida"]) == ("2027-01-26", "14:00", "2027-01-27")
    d = {v["pieza"]: v for v in _agenda(date(2026, 12, 21))}
    assert (d["rebalanceo"]["entrada"], d["rebalanceo"]["salida"]) == ("2026-12-23", "2026-12-31")


def test_decide_antes_una_sola_vez_y_no_cuenta_dos_veces_la_misma_causa():
    w = co.pesos(co.leer_piezas(), [], **co.PRIMERA)
    voces, ya = _agenda(date(2026, 12, 21)), set()
    temprano = datetime(2026, 12, 23, 9, 3, tzinfo=UTC)
    d = {x["pieza"]: x for x in co.decidir(voces, w, temprano, ya)}
    assert d["rebalanceo_pares"]["accion"] == "APOSTAR" and co.TAMANO_MAX < d["rebalanceo_pares"]["tamano"] <= co.MULTIPLO * co.TAMANO_MAX
    assert d["rebalanceo"]["accion"] == "ESCUCHAR" and "dos veces" in d["rebalanceo"]["motivo"]
    assert sum("Le hago caso" in f for f in co.frases(voces, w)) == 1
    assert co.decidir(voces, w, temprano, ya) == []
    tarde = datetime(2026, 12, 23, 20, 45, tzinfo=UTC)  # 15:45 NY
    assert [x["pieza"] for x in co.decidir(voces, w, tarde, set())] == ["enero"]  # la suya entra el 30: todavía hay tiempo
    assert not co.a_tiempo("2026-12-24", "cierre", datetime(2026, 12, 24, 17, 45, tzinfo=UTC), time(13, 0))


def _calificar(pieza, voces, precio):
    v = next(x for x in voces if x["pieza"] == pieza)
    d = {**v, "accion": "APOSTAR", "tamano": 0.1}
    return co.calificar(d, sm.sesiones_nyse(date(2026, 9, 1), date(2027, 3, 1)), precio, lambda a: 1e-4)


def test_califica_con_costos_sentido_del_mes_y_filtro_sin_mirar_el_cierre_de_entrada():
    # SPY sube 10 % en diciembre hasta la entrada: la regla vende SPY y compra TLT; SPY cae 2 % después.
    def mes(a, d, h):
        return 100.0 if a == "TLT" or d < date(2026, 12, 1) else 110.0 if d <= date(2026, 12, 23) else 107.8
    r = _calificar("rebalanceo", _agenda(date(2026, 12, 21)), mes)
    assert r["resultado"] == "acierto" and r["neto_pb"] == pytest.approx(200 - 2, abs=0.2)

    voces = _agenda(date(2027, 1, 4))

    def alza(a, d, h):
        return 100.0 if a == "TLT" else 100.0 + (d - date(2026, 9, 1)).days
    assert _calificar("empleo", voces, alza)["resultado"] == "acierto"

    def engano(a, d, h):  # solo el cierre de entrada está sobre la media: al decidir no se sabía
        return 100.0 if a == "TLT" else 200.0 if d >= date(2027, 1, 7) else 300.0 - (d - date(2026, 9, 1)).days
    assert _calificar("empleo", voces, engano)["resultado"].startswith("no aplica")
    assert _calificar("empleo", voces, lambda a, d, h: None)["resultado"] == "sin datos"


def test_fed_solo_se_lleva_lo_que_agrega_al_indice():
    def precio(a, d, h):
        return 100.0 if h == "14:00" else 100.05  # +5 pb: menos que un día cualquiera
    r = _calificar("fed", _agenda(date(2027, 1, 20)), precio)
    assert r["resultado"] == "fallo" and r["neto_pb"] == pytest.approx(5 - 1 - 5.6, abs=0.1)


def test_flujo_de_la_nube(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "REGISTRO", tmp_path / "consejo.jsonl")
    monkeypatch.setattr(cli, "INFORME", tmp_path / "Consejo.md")
    n = cli.decidir(AHORA)
    assert [(x["pieza"], x["accion"]) for x in n] == [("empleo", "APOSTAR")]
    assert cli.decidir(AHORA) == [] and "informe de empleo" in (tmp_path / "Consejo.md").read_text(encoding="utf-8")
    luego = datetime(2027, 1, 11, 9, 3, tzinfo=UTC)
    assert cli.calificar(luego, lambda ahora: lambda a, d, h: None) == []  # sin datos: reintenta otra noche
    sube = lambda ahora: lambda a, d, h: 100.0 if a == "TLT" else 100.0 + (d - date(2026, 1, 1)).days
    assert cli.calificar(luego, sube)[0]["resultado"] == "acierto"
    assert cli.calificar(luego, sube) == []
    k = co.marcador(sm.leer(tmp_path / "consejo.jsonl"))
    assert k["apostadas"] == 1 and k["aciertos"] == 1


def test_la_mente_usa_el_consejo():
    s = m.Saber(piezas=co.leer_piezas())
    for q in ("¿qué tienes en cuenta?", "¿cuánto pesan los indicadores de TradingView?", "¿a qué le haces caso?"):
        assert m.intencion(q) == "consejo", q
    t = "\n".join(m.contar_consejo(s))
    assert "informe de empleo, con el mercado al alza: peso" in t and "víspera de la Fed (78 %)" in t and "Escucho sin hacerles caso" in t and "LAB-85" in t
    j = "\n".join(m.juntar(s, AHORA))
    assert "lo correcto es esperar" in j and "2027-01-07" in j
    j = "\n".join(m.juntar(s, datetime(2027, 1, 7, 15, 0, tzinfo=UTC)))
    assert "Hoy sí hay algo que pesa" in j
    freno = {"tipo": "revision", "clave": "empleo@2027-01-08", "pieza": "empleo", "accion": "APOSTAR", "dia": "2027-01-07",
             "momento": "entrada", "lecturas": 6, "a_favor": 6, "en_contra": 0, "con_extremo": 4, "pegadas": 4, "frena": True}
    j = "\n".join(m.juntar(m.Saber(piezas=co.leer_piezas(), consejo=[freno]), datetime(2027, 1, 7, 15, 0, tzinfo=UTC)))
    assert "no entro" in j and "Hoy sí hay algo que pesa" not in j and "2027-01-07 al cierre: acciones" not in j
    assert any("se ganaron votar" in p.texto for p in m.pensar(s, AHORA))


# ---------------------------------------------------------------- cambiar de idea
def _con_historia(**k):
    return {"id": "x", "nombre": "x", "papel": "direccion", "paso": True, "lab": "L", "regla": {"evento": "fomc"},
            "evidencia": {"media_pb": 20.0, "error_pb": 6.0, "n": 170}, **k}


def test_lo_vivido_puede_desmentir_la_historia_pero_no_dar_votos():
    p = _con_historia()
    assert co.pesar(p)["vota"]
    malo = {"n": 60, "media_pb": -2.0, "error_pb": 9.0, "aciertos": 28}
    assert not co.pesar(p, malo)["vota"] and "dejo de hacerle caso" in co.pesar(p, malo)["motivo"]
    assert co.pesar(p, malo)["peso"] == 0
    assert not co.desmentida(p, {**malo, "n": 19})  # pocos casos
    assert not co.desmentida(p, {**malo, "media_pb": 1.0, "error_pb": 1.0})  # gana algo: no se calla por ganar menos
    assert not co.desmentida(p, {**malo, "error_pb": 40.0})  # puede ser mala suerte
    floja = _con_historia(evidencia={"media_pb": 1.0, "error_pb": 6.0, "n": 170})
    assert not co.pesar(floja, malo)["vota"]


def test_dice_cuantos_casos_la_harian_cambiar():
    si, no = _con_historia(), _con_historia(evidencia={"media_pb": 19.0, "error_pb": 9.0, "n": 66})
    a, b = co.cambiaria(si), co.cambiaria(no)
    assert a["vota"] and a["casos"] >= co.VIVO_MIN and a["anos"] == round(a["casos"] / 8, 1)
    assert not b["vota"] and 0 < b["casos"] < 60
    assert co.cambiaria(_con_historia(paso=False)) is None
    assert "dejaría de hacerle caso" in co.cambios([si], [])[0] and "le haría caso" in co.cambios([no], [])[0]
