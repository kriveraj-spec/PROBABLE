"""Lector de internet, expectativas anotadas antes de abrir, su nota después y cómo lo cuenta PROBABLE."""

from __future__ import annotations

import json
from datetime import UTC, date, datetime, timedelta

import numpy as np
import pandas as pd
import pytest

from herramientas import novedades as hn
from probable import conversacion, mente, mundo
from probable import novedades as nv

SES = [d.date() for d in pd.bdate_range("2025-01-01", "2027-01-29") if d.date() not in (date(2026, 12, 25), date(2027, 1, 1))]
MEDIDO = {"hora_edgar": "utc", "todas": {"pasa": True}, "sin_resultados": {"pasa": True},
          "medidas": {"resultados": {"n": 950, "de_mas": 400.0, "opina": True}, "anuncio": {"n": 3000, "de_mas": 90.0, "opina": True},
                      "deuda": {"n": 20, "de_mas": 15.0, "opina": False}}}


def _precios(hasta: date, salto: tuple[str, date] | None = None) -> pd.DataFrame:
    ses = [d for d in SES if d <= hasta]
    r = np.random.default_rng(1).normal(0, 0.01, (len(SES), 3))[:len(ses)]
    c = pd.DataFrame(r, index=ses, columns=["SPY", "AAPL", "TLT"])
    if salto and salto[1] in c.index:
        c.loc[salto[1], salto[0]] = 0.09
    return 100 * (1 + c).cumprod()


def _nov(id_: str, publicado: str, activos: list[str], clases: list[str], fuente: str = "SEC", titulo: str = "algo") -> dict:
    return {"id": id_, "fuente": fuente, "clases": clases, "titulo": titulo, "activos": activos, "publicado": publicado, "url": "https://x"}


def test_clases_de_la_sec():
    assert nv.clases_sec("8-K", "2.02,9.01") == ["resultados"]
    assert nv.clases_sec("8-K", "5.02,7.01") == ["directivos", "anuncio"]
    assert nv.clases_sec("8-K", "9.01") == ["otro 8-K"]
    assert nv.clases_sec("424B2") == ["emision"] and nv.clases_sec("4") == ["interno"]
    assert nv.clases_sec("10-Q") == ["informe"] and nv.clases_sec("10-Q/A") == [] and nv.clases_sec("8-K/A") == []


@pytest.mark.parametrize(("hora", "sesion"), [
    ("2026-12-28T09:29", date(2026, 12, 28)),  # antes de abrir: ese día
    ("2026-12-28T09:30", date(2026, 12, 29)),  # ya abrió: parte del movimiento pasó
    ("2026-12-24T16:30", date(2026, 12, 28)),  # víspera de Navidad: salta feriado y fin de semana
])
def test_cuenta_desde_la_primera_sesion_que_abre_despues(hora, sesion):
    assert nv.sesion_que_juzga(datetime.fromisoformat(hora), SES) == sesion


def test_la_vara_y_la_volatilidad_no_miran_el_dia_que_juzgan():
    c = _precios(SES[300])
    otro = c.copy()
    otro.iloc[-1] *= 1.5
    (f, v), (f2, v2) = nv.fuertes(c), nv.fuertes(otro)
    assert v.iloc[-1].equals(v2.iloc[-1]) and f.iloc[:-1].equals(f2.iloc[:-1]) and (f2.iloc[-1] == 1).all()


def test_expectativa_manda_la_clase_que_mas_se_aparta():
    m = MEDIDO["medidas"]
    p, k = nv.expectativa(0.3, ["anuncio", "resultados"], m)
    assert k == "resultados" and p == pytest.approx(0.3 + 400 / 1000)
    assert nv.expectativa(0.3, ["deuda", "nunca vista"], m) == (0.3, None)  # con pocos casos no opina


def test_aprende_en_vivo_y_no_le_carga_a_otros_lo_de_resultados():
    vivos = [{"claves": ["prensa"], "fuerte": 1, "vara": 0.3}] * 100 + [{"claves": ["prensa", "resultados"], "fuerte": 1, "vara": 0.3}] * 5
    m = nv.sumar_vivo(MEDIDO["medidas"], vivos)
    assert m["prensa"]["n"] == 100 and m["prensa"]["opina"] and m["resultados"]["n"] == 955
    assert "prensa" not in MEDIDO["medidas"] and MEDIDO["medidas"]["resultados"]["n"] == 950  # no toca lo medido


def test_lee_canales_y_arregla_enlaces():
    rss = """<rss><item><title><![CDATA[Fed &amp; tasas]]></title><link>/a.htm</link><category>Monetary Policy</category>
    <pubDate>Mon, 21 Dec 2026 16:00:00 EST</pubDate></item><item><title>sin fecha</title><link>https://x/b</link></item></rss>"""
    x = hn.leer_canal(rss, "Fed", "https://www.federalreserve.gov/feeds/press_all.xml")
    assert len(x) == 1 and x[0]["url"] == "https://www.federalreserve.gov/a.htm" and x[0]["titulo"] == "Fed & tasas"
    assert x[0]["publicado"] == "2026-12-21T21:00:00+00:00" and "TLT" in x[0]["activos"]
    atom = '<feed><entry><title>T</title><link href="https://x/c"/><updated>2026-12-21T10:00:00Z</updated></entry></feed>'
    assert hn.leer_canal(atom, "Casa Blanca")[0]["url"] == "https://x/c"


def test_toca_por_palabra_entera():
    assert nv.toca_oficial("Casa Blanca", "Reviving trade with China") == ["SPY", "FXI"]
    assert nv.toca_oficial("Casa Blanca", "A Proclamation on Foil Balloons") == []
    assert nv.toca_oficial("Fed", "Enforcement action against a bank", "Enforcement Actions") == []


@pytest.fixture
def leer(tmp_path, monkeypatch):
    medido = tmp_path / "medido.json"
    medido.write_text(json.dumps(MEDIDO), encoding="utf-8")
    monkeypatch.setattr(hn, "MEDIDAS", medido)
    monkeypatch.setattr(hn, "MACRO", tmp_path / "macro.json")
    monkeypatch.setattr(nv, "agenda", lambda d: [])
    monkeypatch.setattr(mente, "sesiones", lambda a, b: [d for d in SES if a <= d <= b])

    def f(cuando: str, items, salto=None):
        ahora = datetime.fromisoformat(cuando).replace(tzinfo=UTC)
        hoy = ahora.astimezone(mente.NY).date()
        lectores = {"SEC": (lambda: items) if not callable(items) else items}
        return hn.leer(ahora, tmp_path, lectores, lambda _: _precios(hoy - timedelta(days=1), salto), salir=False)
    f.carpeta = tmp_path
    return f


def test_anota_antes_de_abrir_califica_despues_y_no_reescribe(leer):
    a = _nov("1", "2026-12-28T21:30:00+00:00", ["AAPL"], ["anuncio"])
    b = _nov("2", "2026-12-29T12:00:00+00:00", ["AAPL"], ["resultados"])
    r = leer("2026-12-28T22:00", [a])
    assert [e["manda"] for e in r["expectativas"]] == ["anuncio"]
    leer("2026-12-28T23:00", [a])  # nada nuevo: no repite
    r = leer("2026-12-29T13:00", [a, b])  # antes de abrir llega algo más: otra versión, la primera queda igual
    filas = mente._leer_jsonl(leer.carpeta / "expectativas.jsonl")
    assert [e["claves"] for e in filas] == [["anuncio"], ["anuncio", "resultados"]] and filas[0]["registrada"].startswith("2026-12-28T22")
    r = leer("2026-12-30T12:00", [], salto=("AAPL", date(2026, 12, 29)))
    despues = mente._leer_jsonl(leer.carpeta / "expectativas.jsonl")
    assert all(e["fuerte"] == 1 for e in despues) and [e["prob"] for e in despues] == [e["prob"] for e in filas]
    assert r["marcador"]["casos"] == 1  # solo vale la última versión anotada antes de abrir


def test_lo_leido_sin_esperar_nada_distinto_tambien_se_cuenta():
    from probable import mundo
    filas = [{"sesion": "2026-12-28", "activo": a, "manda": None, "vara": 0.3, "prob": 0.3, "fuerte": 0} for a in "ABCDEFGHIJ"]
    m = nv.marcador(filas)
    assert m == {"casos": 0, "sin_cambio": 10, "sin_cambio_fuertes": 0, "sin_cambio_normal": 3.0}
    t = mundo._marcador(m)
    assert "10 casos" in t and "fuerte en 0 y lo normal eran 3" in t
    assert "Todavía no venció ninguna expectativa" in mundo._marcador(nv.marcador([]))


def test_lo_visto_tarde_no_se_apunta_como_acierto(leer):
    r = leer("2026-12-29T15:00", [_nov("1", "2026-12-28T21:30:00+00:00", ["AAPL"], ["resultados"])])  # 10:00 en Nueva York: ya abrió
    assert r["novedades"][0]["juzga"] == "2026-12-29" and r["expectativas"] == []


def test_una_fuente_caida_no_apaga_a_las_demas(leer):
    def cae():
        raise OSError("sin red")
    r = leer("2026-12-28T22:00", cae)
    assert r["fuentes"]["SEC"]["fallas"] == 1 and "sin red" in r["fuentes"]["SEC"]["error"] and r["fuentes"]["precios"]["fallas"] == 0
    leer("2026-12-28T22:30", cae)
    s = mente.Saber(mundo=json.loads((leer.carpeta / "novedades_resumen.json").read_text(encoding="utf-8")))
    assert "SEC" in mundo.salud(s, datetime(2026, 12, 28, 22, 40, tzinfo=UTC))
    assert leer("2026-12-28T23:00", [])["fuentes"]["SEC"]["fallas"] == 0


def test_si_solo_pasan_los_resultados_lo_demas_va_sin_numero(leer):
    hn.MEDIDAS.write_text(json.dumps({**MEDIDO, "sin_resultados": {"pasa": False}}), encoding="utf-8")
    r = leer("2026-12-28T22:00", [_nov("1", "2026-12-28T21:30:00+00:00", ["AAPL"], ["anuncio"]), _nov("2", "2026-12-28T21:30:00+00:00", ["TLT"], ["resultados"])])
    assert {e["activo"]: e["manda"] for e in r["expectativas"]} == {"AAPL": None, "TLT": "resultados"}


def test_la_fecha_oficial_lleva_numero_solo_donde_paso(leer, monkeypatch):
    monkeypatch.setattr(nv, "agenda", lambda d: ["empleo"])
    hn.MACRO.write_text(json.dumps({"empleo:tesoro": {"n": 250, "de_mas": 60.0, "pasa": True}, "empleo:bolsa": {"n": 250, "de_mas": 60.0, "pasa": False}}), encoding="utf-8")
    r = leer("2026-12-28T22:00", [])
    e = {x["activo"]: x for x in r["expectativas"]}
    assert e["TLT"]["manda"] == "empleo:tesoro" and e["TLT"]["prob"] == pytest.approx(e["TLT"]["vara"] + 0.2, abs=1e-3)
    assert e["SPY"]["manda"] is None and "dato de empleo" in mundo.frase_esperado(e["TLT"])


# ---------------------------------------------------------------- cómo lo cuenta
AHORA = datetime(2026, 12, 28, 23, 0, tzinfo=UTC)


def _saber(**k) -> mente.Saber:
    e = {"sesion": "2026-12-29", "activo": "AAPL", "claves": ["resultados"], "por": ["1"], "vara": 0.3, "prob": 0.7, "manda": "resultados", "registrada": "2026-12-28T22:00:00+00:00"}
    m = {"cuando": "2026-12-28T22:30:00+00:00", "fuentes": {"SEC": {"fallas": 0}}, "marcador": {"casos": 0}, "expectativas": [e],
         "novedades": [_nov("1", "2026-12-28T21:30:00+00:00", ["AAPL"], ["resultados"], titulo="AAPL: resultados del trimestre (8-K)"),
                       _nov("2", "2026-12-28T21:00:00+00:00", ["JPM"], ["emision"], titulo="JPM: emisión"),
                       _nov("3", "2026-12-28T20:00:00+00:00", ["AAPL"], ["prensa"], "Noticias", "")]}
    return mente.Saber(mundo={**m, **k})


def test_cuenta_lo_importante_y_no_los_tramites():
    t = "\n".join(mundo.contar(_saber(), AHORA))
    assert "salieron 3 cosas; esta me importa" in t and "70 %" in t and "JPM" not in t and "no hacia dónde" in t


def test_en_domingo_cuenta_desde_el_ultimo_cierre():
    d = mundo.desde_ultima(mente.Saber(), datetime(2026, 12, 27, 21, 0, tzinfo=UTC))
    assert d.astimezone(mente.NY).date() == date(2026, 12, 24)


def test_avisa_si_se_quedo_dormida():
    t = mundo.contar(_saber(cuando="2026-12-28T01:00:00+00:00"), AHORA)[0]
    assert "22 horas sin leer" in t
    assert mundo.pensamientos(_saber(cuando="2026-12-28T01:00:00+00:00"), AHORA)[0].tipo == "alerta"
    assert "no sé qué pasó" in mundo.contar(mente.Saber(), AHORA)[0]


def test_al_hablar_de_un_activo_no_repite_lo_vencido():
    fresco, viejo = (mundo.de_activo(_saber(), "AAPL", x) for x in (AHORA, datetime(2027, 1, 10, 20, 0, tzinfo=UTC)))
    assert "70 %" in fresco[-1] and "Llevo" not in fresco[0]
    assert len(viejo) == 1 and "horas sin leer" in viejo[0]
    assert mundo.esperado(_saber(), "AAPL", datetime(2026, 12, 29, 21, 0, tzinfo=UTC)) is None  # 16:00: esa sesión ya cerró


def test_avisa_del_riesgo_en_lo_que_tiene_abierto(monkeypatch):
    monkeypatch.setattr(mundo, "abiertos", lambda s, a: {"AAPL": "fin de mes"})
    p = mundo.pensamientos(_saber(), AHORA)
    assert any(x.tipo == "alerta" and "Tengo AAPL abierto" in x.texto for x in p)


@pytest.mark.parametrize("q", ["¿qué pasó hoy?", "que paso en internet", "¿hay noticias?", "¿qué cambió?", "¿qué novedades hay de Apple?", "te enteraste de algo?", "¿qué hay de nuevo?"])
def test_entiende_que_le_preguntan_por_afuera(q):
    assert conversacion.intencion(q) == "mundo"


@pytest.mark.parametrize("q", ["¿qué pasó con el RSI?", "¿qué cambió en tu memoria sobre la Fed? explícame qué es la Fed", "¿qué hay que hacer hoy?"])
def test_no_confunde_otras_preguntas(q):
    assert conversacion.intencion(q) != "mundo"


def test_responde_con_evidencia():
    r = mente.responder(_saber(), "¿qué noticias hay de Apple?", AHORA, de="rivera")
    assert r["tipo"] == "mundo" and "resultados del trimestre" in r["respuesta"] and "rama novedades" in r["evidencia"][0]
