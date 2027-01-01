from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pandas_market_calendars as mcal

from herramientas import vigia as hv
from probable import mente
from probable import vigia as v

FLUJO = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "vigia.yml"


def h(t: str) -> datetime:
    return datetime.fromisoformat(t).replace(tzinfo=UTC)


def test_el_reloj_coincide_con_el_calendario_oficial():
    s = mcal.get_calendar("NYSE").schedule("2026-12-01", "2027-12-31")
    dias = [date(2026, 12, 1) + timedelta(days=k) for k in range(396)]
    assert [d for d in dias if v.hay_bolsa(d)] == [x.date() for x in s.index]
    assert all(v.horario(x.date())[1] == c for x, c in s.market_close.items())


def test_sesiones_y_cierres():
    assert v.sesion_mas(date(2026, 12, 31), 1) == date(2027, 1, 4)  # año nuevo y fin de semana
    assert v.cierres(h("2026-12-24T17:00"), h("2026-12-28T20:00")) == 1  # el 24 cierra a las 13:00 y el lunes sigue abierta
    assert v.abierta(h("2026-12-29T15:00")) and not v.abierta(h("2026-12-25T15:00")) and not v.abierta(h("2026-12-24T18:30"))


def _merc(**mas) -> dict:
    return {"ops": [{"id": "a", "simbolo": "UNI/USD", "lectura": "ruptura", "plazo": "corta", "abierta": "2026-12-29T01:00:00+00:00",
                     "precio": 10.0, "usd_entrada": 50.0, "cerrada": None, "objetivo": 11.0, "freno": 9.5, "vence": 26} | mas]}


def test_mide_cuanto_falta_y_cuando_vence():
    o, = v.de_mercados(_merc(), {"UNI/USD": 10.5})
    assert (o["va_pct"], o["falta_pct"], o["al_freno_pct"]) == (5.0, 4.76, -9.52)
    assert o["limite"] == "2026-12-29T14:00:00+00:00"
    assert v.de_mercados(_merc(cerrada="2026-12-29T03:00:00+00:00"), {}) == []
    bolsa, = v.de_mercados(_merc(simbolo="SPY", abierta="2026-12-30T15:00:00+00:00"), {})
    assert datetime.fromisoformat(bolsa["limite"]) == v.horario(date(2027, 1, 4))[1]  # dos sesiones, saltando el feriado


def test_compara_con_el_plan():
    def va(precio, t, **mas):
        o, = v.de_mercados(_merc(**mas), {mas.get("simbolo", "UNI/USD"): precio})
        x = v.plan(o, h(t))
        return x["tiempo_pct"], x["camino_pct"], x["plan"]
    assert va(10.1, "2026-12-29T07:30") == (50, 10, "estancada")
    assert va(10.1, "2026-12-29T02:18") == (10, 10, "en plan")
    assert va(10.8, "2026-12-29T07:30") == (50, 80, "adelantada")
    assert va(9.7, "2026-12-29T02:18") == (10, -60, "cerca del freno")
    assert va(9.4, "2026-12-29T02:18")[2] == "pasó su freno"
    assert va(10.1, "2026-12-29T14:00")[2] == "pasó su tiempo"
    assert va(10.1, "2026-12-29T04:15", tarda=13)[:1] == (50,)  # si trae lo que suele tardar, manda eso
    # en bolsa solo cuenta el tiempo con la bolsa abierta: del cierre del 29 a la mitad de la sesión del 30
    assert va(10.1, "2026-12-30T17:45", simbolo="SPY", abierta="2026-12-29T21:00:00+00:00")[0] == 25


def test_dinero_quieto():
    m = _merc() | {"inicio": {"fecha": "2026-12-29", "valor": 100.0, "spy": 700.0}, "valor": [["2026-12-29", 100.0]]}
    m["ops"][0]["cantidad"] = 4.0
    c = {"cuentas": {"a": {"valor": 1000.0, "nacio": "2026-12-23", "pos": {"X": {"acciones": 3.0, "precio": 100.0, "ultimo": 110.0}}}}}
    lib = {"mantener_spy": {"efectivo": 5.0, "historia": [["2026-12-09", 100.0], ["2026-12-28", 103.0]]}}
    md = "- **Va ganando US$ -1,133.43** desde el 2026-12-29"  # manda la última pasada, no el primer valor del día
    assert round(v.dinero(m, {}, {}, {}, md)[0]["va"], 2) == -1133.43
    assert [round(d["quieto"]) for d in v.dinero(m, lib, c, {"UNI/USD": 11.0})] == [5, 56, 670]


def test_la_base_en_spy_cuenta_con_su_resultado():
    f = {"simbolo": "SPY", "fecha": "2026-12-21", "hora": "2026-12-21T15:35:45-05:00", "orden_id": "a"}
    base = [f | {"cantidad": 16.0, "precio": 700.0}, f | {"cantidad": -8.0, "precio": 710.0}, f | {"cantidad": 9.0, "precio": None},
            {"simbolo": "SPY", "fecha": "x", "hora": "x", "cantidad": 5.0, "error": "rechazada"}]
    o, = v.de_paper({}, [], [], {"SPY": 721.0}, None, base)
    assert (o["que"], o["entrada"], o["va_pct"], o["limite"]) == ("base", 700.0, 3.0, None)
    d, = v.dinero({}, {}, {}, {"SPY": 721.0}, "", None, base)
    assert (d["va"], d["vale"], round(d["spy_pct"], 2)) == (16 * 21 - 8 * 11, 8 * 721.0, 3.0)
    assert v.de_paper({}, [], [], {}, None, base[:1] + [f | {"cantidad": -16.0, "precio": 710.0}]) == []  # todo vendido


def test_una_orden_rechazada_nunca_se_abrio():
    a = {"simbolo": "TLT", "error": "insufficient qty"}
    assert v.entraron([a, a | {"entrada_id": "1"}, {"simbolo": "EFA"}]) == [a | {"entrada_id": "1"}, {"simbolo": "EFA"}]


def test_el_relleno_no_es_dinero_quieto_ni_una_operacion_trabada():
    f = {"simbolo": "VOO", "precio": None, "patrimonio": 1000.0, "usado_por_otros": 600.0}
    filas = [f | {"llenada": 4.0}, f | {"llenada": -1.0}, f | {"llenada": None}]
    lib = {"a": {"efectivo": 400.0, "historia": [["2026-12-09", 100.0], ["2026-12-28", 103.0]]}}
    d, = v.dinero({}, lib, {}, {"VOO": 100.0}, "", filas)
    assert (d["quieto"], d["vale"]) == (100.0, 1000.0)
    ops = v.de_paper({}, [], [], {"VOO": 100.0}, filas) + v.de_mercados(_merc(lectura="relleno", simbolo="SPY", objetivo=None, freno=None, vence=None), {"SPY": 9.0})
    assert [o["activo"] for o in ops] == ["VOO", "SPY"] and all("pide ese dinero" in o["sale"] for o in ops)
    assert v.revisar_operaciones(ops, [], [], h("2027-03-01T16:00")) == []


def test_avisa_si_no_cierra_a_su_hora():
    ops = v.de_mercados(_merc(), {"UNI/USD": 10.0})
    assert v.revisar_operaciones(ops, [], [], h("2026-12-29T14:40")) == []
    a, = v.revisar_operaciones(ops, [], [], h("2026-12-29T14:50"))
    assert a["grave"] and "debía cerrar el 29-12 09:00" in a["texto"]


def test_la_bolsa_cerrada_no_es_una_falla():
    hora = {"fecha": "2026-12-29", "estrategia": "dia_completo", "simbolo": "SPY", "entrada_hora": "2026-12-29T10:05:00-05:00",
            "vence": "2026-12-29T14:00:00-05:00", "precio_entrada": 700.0}
    ops = v.de_paper({}, [hora], [], {"SPY": 707.0})
    assert ops[0]["va_pct"] == 1.0
    assert len(v.revisar_operaciones(ops, [], [], h("2026-12-29T20:00"))) == 1
    assert v.revisar_operaciones(ops, [], [], h("2026-12-29T23:00")) == []
    assert v.de_paper({}, [hora | {"salida_hora": "x"}], [], {}) == []


def test_el_precio_pasado_se_confirma_antes_de_avisar():
    def aviso(p, t):
        return v.revisar_operaciones(v.de_mercados(_merc(), {"UNI/USD": p}), [], [], t)
    t0 = h("2026-12-29T05:00")
    vivos, nacen, _ = v.seguir(aviso(9.4, t0), {}, t0)
    assert not nacen and len(vivos) == 1
    t1 = t0 + timedelta(minutes=50)
    vivos, nacen, _ = v.seguir(aviso(9.4, t1), vivos, t1)
    assert len(nacen) == 1 and "ya pasó su freno" in nacen[0]["texto"]
    vivos, nacen, _ = v.seguir(aviso(9.4, t1), vivos, t1)
    assert not nacen  # no se repite
    vivos, _, fin = v.seguir(aviso(10.0, t1), vivos, t1 + timedelta(hours=1))
    assert not vivos and fin[0]["hasta"] > fin[0]["desde"]


def test_par_con_una_sola_mitad():
    base = {"fecha": "2026-12-23", "par": "EFA−TLT", "entrada_hora": "2026-12-23T15:35:00-05:00", "salida_prevista": "2026-12-31", "lado": 1}
    a, b = base | {"simbolo": "EFA", "salida_hora": "x"}, base | {"simbolo": "TLT"}
    x, = v.revisar_operaciones([], [], [a, b], h("2026-12-29T15:00"))
    assert "queda abierto TLT" in x["texto"] and not x["grave"]
    assert v.revisar_operaciones([], [], [b, b], h("2026-12-29T15:00")) == []
    ops = v.de_paper({}, [], [b, b], {})
    assert v.revisar_operaciones(ops, [], [], h("2027-01-01T03:00")) == []  # sale al cierre: se espera un cierre más
    assert len(v.revisar_operaciones(ops, [], [], h("2027-01-05T03:00"))) == 2


def test_senales_abiertas_por_entrar_y_sin_nota():
    d = {"tipo": "decision", "accion": "APOSTAR", "nombre": "x"}
    regs = [d | {"clave": "1", "entrada": "2026-12-23", "salida": "2026-12-31"}, d | {"clave": "2", "entrada": "2027-01-07", "salida": "2027-01-08"},
            d | {"clave": "3", "entrada": "2026-12-01", "salida": "2026-12-04"}, d | {"clave": "4", "entrada": "2026-12-01", "salida": "2026-12-04"},
            {"tipo": "calificada", "clave": "4"}]
    ab, vi, sin = v.de_senales(regs, [], date(2026, 12, 29))
    assert [x["clave"][-1] for x in (*ab, *vi, *sin)] == ["1", "2", "3"]
    assert "todavía no tiene nota" in v.revisar_operaciones([], sin, [], h("2026-12-29T15:00"))[0]["texto"]
    # Salió antes de su evento: la nota se pone cuando el evento pasa, así que antes no falta.
    idea = [{"tipo": "anotada", "clave": "5", "descripcion": "x", "entrada": "2026-12-22", "salida": "2026-12-24", "evento_fecha": "2026-12-31"}]
    assert v.de_senales([], idea, date(2026, 12, 29)) == ([], [], [])
    assert len(v.de_senales([], idea, date(2027, 1, 5))[2]) == 1


def test_trabajos_callados():
    ahora = h("2026-12-29T16:00")
    bien = dict.fromkeys(v.TRABAJOS, ahora - timedelta(minutes=20)) | {"dibujante": h("2026-12-28T23:25"), "cuentas-cripto": None}
    assert v.revisar_trabajos(bien, ahora) == []
    mal = bien | {"mercados": h("2026-12-29T14:00"), "movimientos": h("2026-12-27T23:25"), "cuentas": h("2026-12-29T14:35")}
    assert [(a["clave"], a["grave"]) for a in v.revisar_trabajos(mal, ahora)] == [("trabajo|mercados", True), ("trabajo|cuentas", True), ("trabajo|movimientos", False)]
    noche = h("2026-12-30T04:00")  # de noche no se exige a los de la sesión
    assert not [a for a in v.revisar_trabajos({"cuentas": h("2026-12-29T21:00"), "estado-paper": h("2026-12-29T22:00")}, noche)]


def test_informe_mente_y_controles_aparte():
    ahora = h("2026-12-29T15:00")
    ops = v.de_mercados(_merc(), {"UNI/USD": 10.5}) + v.de_mercados(_merc(id="b", control=True), {"UNI/USD": 9.0})
    r, = v.resumen(ops)
    assert (r["abiertas"], r["controles"], r["ganan"], r["media_pct"]) == (1, 1, 1, 5.0)
    plata = v.dinero({"inicio": {"fecha": "2026-12-29", "valor": 100.0, "spy": 700.0}, "valor": [["2026-12-29", 99.0]]}, {}, {}, {"SPY": 707.0})
    cer = v.cerebros({}, {}, {"empleo": True, "fed": False})
    vivos = {"k": {"texto": "algo no cerró", "grave": True, "desde": "2026-12-29T14:00:00+00:00", "dicho": True}}
    t = v.redactar(ahora, ops, [], vivos, [], cer, [], [], plata)
    assert "🔴 algo no cerró" in t and "**-1.00** (-1.00 %) | +1.00 % | US$ 99 (100 %)" in t and "le hace caso a 1: empleo" in t
    s = mente.Saber()
    s.vigia = {"cuando": ahora.isoformat(), "hora_lima": "29-12 10:00", "resumen": v.resumen(ops), "dinero": plata, "avisos": vivos, "cerebros": cer}
    dice = " ".join(mente.contar_vigia(s, ahora))
    assert "sigo 1 operaciones" in dice and "Por atender: algo no cerró" in dice


def test_lee_quien_vota():
    assert v.piezas_que_votan("| pieza | ¿vota? | peso | por qué |\n|---|---|---:|---|\n| a | sí | 1 | x |\n| b | no | 0 | y |") == {"a": True, "b": False}


def test_no_puede_mandar_ordenes():
    raiz = FLUJO.parents[2]
    codigo = (raiz / "herramientas" / "vigia.py").read_text(encoding="utf-8") + (raiz / "probable" / "vigia.py").read_text(encoding="utf-8")
    assert "alpaca.trading" not in codigo and "paper-api" not in codigo and "/orders" not in codigo
    flujo = FLUJO.read_text(encoding="utf-8")
    assert "MERCADOS_API_KEY" not in flujo and "actions: write" not in flujo and "RAMA: vigia" in flujo


def test_lee_si_la_cuenta_gana_o_pierde():
    assert v.va_mercados("- **Va perdiendo US$ 256.78** desde") == -256.78
    assert v.va_mercados("- **Va ganando US$ 1,256.78** desde") == 1256.78
    assert v.va_mercados("- **Va ganando US$ -47.71** desde") == -47.71
    assert v.va_mercados("otra cosa") is None


def test_recuerda_lo_mejor_que_llego_cada_operacion():
    mem = {}
    for hora, p in (("02:00", 10.8), ("03:00", 9.9), ("04:00", None)):
        o, = v.de_mercados(_merc(), {"UNI/USD": p} if p else {})
        mem = v.recordar([o], mem, h(f"2026-12-29T{hora}"))
        if p == 9.9:
            assert (o["mejor_pct"], o["peor_pct"], o["mejor_camino_pct"], o["devolvio"]) == (8.0, -1.0, 80, True)
            assert o["mejor_hora"].startswith("2026-12-29T02:00")
    assert o["mejor_pct"] == 8.0  # sin precio en esta mirada no olvida
    assert v.recordar([], mem, h("2026-12-29T05:00"), todo=False) == mem  # no pude leer: no es que cerró
    assert v.recordar([], mem, h("2026-12-29T05:00")) == {}


def _turno(monkeypatch, tmp_path, miradas, minutos=0.0, cambio=None):
    """Corre un turno sin red ni esperas. `miradas`: por cada una, los avisos que nacen o un error."""
    tmp_path.mkdir()
    subidas, cola = [], iter(miradas)

    class Ramas:
        main = "x"

        def actualizar(self):
            pass

    def mirar(ahora, r, avisos, huellas):
        x = next(cola)
        if isinstance(x, Exception):
            raise x
        return "informe", {"avisos": {a["clave"]: a for a in x}, "huellas": {}, "cuando": "t"}, x, []

    for k, y in {"ESTADO": tmp_path / "vigia.json", "DIARIO": tmp_path / "d.jsonl", "INFORME": tmp_path / "V.md", "Ramas": Ramas, "mirar": mirar,
                 "publicar": lambda c: subidas.append(c) or True, "cambio_en_main": lambda a, b: cambio}.items():
        monkeypatch.setattr(hv, k, y)
    monkeypatch.setattr(hv.time, "sleep", lambda s: None)
    rc = hv.turno(minutos, tmp_path)
    return rc, len(subidas)


def test_el_turno_publica_y_aguanta_fallas(monkeypatch, tmp_path):
    grave = {"clave": "k", "texto": "algo", "grave": True, "dicho": True}
    assert _turno(monkeypatch, tmp_path / "a", [[]]) == (0, 1)
    monkeypatch.setattr(hv, "ROJO", hv.timedelta(0))
    assert _turno(monkeypatch, tmp_path / "b", [OSError("red"), [], [grave]], minutos=99)[0] == 0  # sigue tras una falla; lo grave corta el turno
    assert (tmp_path / "b" / "vigia_grave").read_text(encoding="utf-8") == "algo"
    rc, _ = _turno(monkeypatch, tmp_path / "c", [OSError("red")] * hv.FALLAS, minutos=99)
    assert rc == 1  # nunca pudo mirar: queda en rojo
    assert _turno(monkeypatch, tmp_path / "d", [], minutos=99, cambio="apagar") == (0, 0)
