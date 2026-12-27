"""Se hace preguntas, busca con límites y cuenta lo que no sabe."""

import json
from datetime import UTC, datetime, timedelta

import numpy as np
import pandas as pd
import pytest

from herramientas import curiosidad as hc
from probable import conversacion as con
from probable import curiosidad as cu
from probable import mente

AHORA = datetime(2026, 12, 23, 23, tzinfo=UTC)


def _precios(salto: dict[str, float], hasta="2026-12-23", despues: int = 0) -> pd.DataFrame:
    ses = [d.date() for d in pd.bdate_range(end=hasta, periods=200)]
    r = np.random.default_rng(7).normal(0, 0.005, (len(ses), 6))
    c = pd.DataFrame(r, index=ses, columns=["SPY", "NVDA", "AMD", "INTC", "SMH", "KO"])
    c.iloc[-1 - despues] = [salto.get(a, 0.0005) for a in c]
    return 100 * (1 + c).cumprod()


def _pub(a, cuando, clases, i="1"):
    return {"id": f"SEC:{i}", "fuente": "SEC", "clases": clases, "titulo": f"{a}: algo", "activos": [a], "publicado": cuando, "url": "https://www.sec.gov/Archives/edgar/data/1/2/3"}


def _responde(salto, nov=(), despues=0):
    c = _precios(salto, despues=despues)
    q = next(q for q in cu.raros(_precios(salto, despues=despues).iloc[:len(c) - despues]) if q["activo"] == "NVDA")
    return cu.responder_por_que(q, c, list(nov), AHORA)


def test_separa_mercado_grupo_y_publicacion():
    assert "NVDA" not in [q["activo"] for q in cu.raros(_precios({}))]
    solo = _responde({"NVDA": 0.08})
    assert solo["estado"] == "abierta" and "sigo buscando" in cu.en_palabras(solo)
    assert _responde({"NVDA": 0.08, "AMD": 0.07, "INTC": 0.06, "SMH": 0.07})["causas"] == ["grupo"]
    uno = _responde({"NVDA": 0.08, "AMD": 0.07})
    assert uno["estado"] == "abierta" and "AMD hizo algo parecido" in cu.en_palabras(uno)  # uno solo es pista, no grupo
    con_noticia = _responde({"NVDA": 0.08}, [_pub("NVDA", "2026-12-22T21:30:00+00:00", ["resultados"])])  # tras el cierre anterior
    assert con_noticia["causas"] == ["publicación"] and "no prueba" in cu.en_palabras(con_noticia)
    assert _responde({"NVDA": 0.08}, [_pub("NVDA", "2026-12-22T20:30:00+00:00", ["resultados"])])["estado"] == "abierta"  # antes: ya se sabía
    assert _responde({"NVDA": 0.08}, [_pub("NVDA", "2026-12-23T15:00:00+00:00", ["interno"])])["estado"] == "abierta"  # un trámite no explica


def test_insiste_unos_dias_y_luego_admite_que_no_sabe():
    assert _responde({"NVDA": 0.08}, despues=2)["estado"] == "abierta"
    q = _responde({"NVDA": 0.08}, despues=5)
    assert q["estado"] == "sin respuesta" and "dejé de buscar" in cu.en_palabras(q)
    tarde = _responde({"NVDA": 0.08}, [_pub("NVDA", "2026-12-18T15:00:00+00:00", ["acuerdo"])], despues=5)
    assert tarde["causas"] == ["publicación posterior"]


def test_ganancia_compara_el_mismo_trimestre():
    def x(ini, fin, val, acc, filed="2026-08-01"):
        return {"start": ini, "end": fin, "val": val, "accn": acc, "filed": filed}
    d = {"units": {"USD/shares": [x("2026-04-01", "2026-06-30", 2.0, "A"), x("2026-01-01", "2026-06-30", 3.5, "A"),
                                  x("2025-04-01", "2025-06-30", 1.5, "A"), x("2025-01-01", "2025-06-30", 2.9, "A"), x("2025-04-01", "2025-06-30", 15.0, "B", "2025-08-01"),
                                  x("2025-04-01", "2025-06-30", 0.15, "C", "2027-08-01")]}}
    g = cu.ganancia(d, "A")
    assert (g["ahora"], g["antes"], g["fin"]) == (2.0, 1.5, "2026-06-30")  # el trimestre, y el año anterior según el mismo documento
    assert "más que" in cu.frase_ganancia("KO", g) and cu.ganancia(d, "Z") is None


@pytest.mark.parametrize(("ahora", "antes", "dice"), [(-1.0, -2.0, "perdió US$1.00 por acción, menos que un año antes (US$2.00)"),
                                                      (-2.0, -1.0, "perdió US$2.00 por acción, más que un año antes (US$1.00)"),
                                                      (1.0, -2.0, "ganó US$1.00 por acción, cuando un año antes había perdido US$2.00"),
                                                      (-1.0, 2.0, "perdió US$1.00 por acción, cuando un año antes había ganado US$2.00")])
def test_las_perdidas_se_comparan_como_perdidas(ahora, antes, dice):
    assert dice in cu.frase_ganancia("F", {"fin": "2026-06-30", "dias": 90, "ahora": ahora, "antes": antes})


def test_solo_sale_el_termino_y_no_la_frase():
    assert cu.termino("PROBABLE, ¿qué es el gamma squeeze?") == "gamma squeeze"
    for mala in ("¿qué es lo mejor?", "qué es mi clave 12345", "¿qué es eso?", "vi a mi tío ayer y perdió plata"):
        assert cu.termino(mala) is None


def test_wikipedia_pide_calma_y_se_le_hace_caso(monkeypatch):
    llamadas = []

    def limite(*a, **k):
        llamadas.append(1)
        raise hc.Limite("Wikipedia respondió 429")
    monkeypatch.setattr(hc, "_wiki", limite)
    dialogo = [{"pregunta": "¿qué es el gamma squeeze?"}, {"pregunta": "¿qué es el contango?"}]
    oficial = [{"id": "Fed:1", "fuente": "Fed", "clases": ["oficial"], "titulo": "Federal funds rate target", "activos": [], "publicado": AHORA.isoformat(), "url": "https://x"}]
    r = hc.averiguar(AHORA, oficial, None, {}, dialogo)
    assert len(llamadas) == 1 and len(r["preguntas"]) == 2 and all(q["estado"] == "abierta" for q in r["preguntas"])
    hc.averiguar(AHORA + timedelta(hours=5), oficial, None, r, dialogo)
    assert len(llamadas) == 1  # dentro de la pausa no vuelve
    hc.averiguar(AHORA + timedelta(hours=7), oficial, None, r, dialogo)
    assert len(llamadas) == 2


def test_un_termino_se_aprende_una_vez_y_se_cuenta(monkeypatch):
    nota = cu.nota("Contango", "El contango es una situación del mercado de futuros.[1] Otra frase. Y otra más.", "https://es.wikipedia.org/wiki/Contango", "contango", AHORA)
    assert nota["dice"] == "El contango es una situación del mercado de futuros. Otra frase."
    monkeypatch.setattr(hc, "buscar_termino", lambda t, a: nota)
    r = hc.averiguar(AHORA, [], None, {}, [{"pregunta": "¿qué es el contango?"}])
    r = hc.averiguar(AHORA, [], None, json.loads(json.dumps(r)), [{"pregunta": "¿qué es el contango?"}])
    assert len(r["cuaderno"]) == len(r["preguntas"]) == 1
    s = mente.Saber()
    assert "No sé" in cu.que_es(s, "¿qué es el contango?")[0]
    s.curiosidad = r
    assert "futuros" in cu.que_es(s, "¿qué es el contango?")[0]
    r["cuaderno"][0]["por"] = "gamma squeeze"
    assert "no lo mismo" in cu.que_es(s, "¿qué es el gamma squeeze?")[0]
    assert "Contango" in "\n".join(cu.contar(s, AHORA))


@pytest.mark.parametrize(("q", "tipo"), [("¿por qué bajó NVDA?", "por_que"), ("¿qué te preguntas?", "curiosidad"), ("¿qué aprendiste hoy?", "curiosidad"),
                                         ("¿qué es el gamma squeeze?", "que_es"), ("¿qué es la Fed?", "explicar"), ("¿qué has aprendido?", "todo"), ("¿por qué perdiste?", "libro")])
def test_entiende_la_pregunta(q, tipo):
    assert con.intencion(q) == tipo


def test_cuenta_el_movimiento_por_el_que_le_preguntan():
    s, c = mente.Saber(), _precios({"NVDA": 0.08})
    s.curiosidad = hc.averiguar(AHORA, [], c, {}, [], busca=0)
    assert "NVDA subió 8.0%" in cu.por_que(s, "NVDA", AHORA)[0]
    assert "ningún movimiento" in cu.por_que(s, "KO", AHORA)[0]
    assert "NVDA" in cu.pensamientos(s, AHORA)[0].texto
