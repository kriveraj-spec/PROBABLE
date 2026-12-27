import json
from datetime import UTC, date, datetime

import pandas as pd
import pytest

from herramientas import fuentes_publicas as fp
from herramientas import movimientos as sg
from probable import mente as m
from probable import movimientos as mv
from tests.test_movimientos import _13f

AHORA = datetime(2026, 12, 23, 8, 0, tzinfo=UTC)
FOTO1 = _13f([("APPLE INC", "037833100", 50, 50, False), ("COCA COLA CO", "191216100", 50, 50, False)], "06-30-2026")
FOTO2 = _13f([("APPLE INC", "037833100", 80, 80, False), ("MICROSOFT CORP", "594918104", 20, 10, False)], "09-30-2026")


@pytest.fixture
def nube(monkeypatch, tmp_path):
    for n in ("DIARIO", "ESTADO", "RESUMEN", "INFORME"):
        monkeypatch.setattr(sg, n, tmp_path / getattr(sg, n).name)
    fila = lambda forma, nombre, dia, archivo: (forma, nombre, "1", dia, f"edgar/data/1/{archivo}")
    textos = {"a1.txt": FOTO1, "a2.txt": FOTO2, "d1.txt": "CUSIP No. 191216100"}
    diario = {date(2026, 12, 21): [fila("SC 13D", "Starboard Value LP", date(2026, 12, 21), "d1.txt"),
                                   fila("SC 13D", "COCA COLA CO", date(2026, 12, 21), "d1.txt")]}
    monkeypatch.setattr(fp, "indice_diario", lambda d: diario.get(d, []))
    monkeypatch.setattr(fp, "indice_trimestral", lambda a, q: [
        fila("13F-HR", "BERKSHIRE HATHAWAY INC", date(2026, 8, 14), "a1.txt"),
        fila("13F-HR", "BERKSHIRE HATHAWAY INC", date(2026, 11, 14), "a2.txt")])
    monkeypatch.setattr(fp, "documento", lambda url, limite=None: textos[url.rsplit("/", 1)[1]])
    monkeypatch.setattr(fp, "camara", lambda a: [{"quien": "Hon. Nancy Pelosi", "distrito": "CA11", "doc": "20030001",
                                                  "publicado": date(2026, 12, 20)}] if a == 2026 else [])
    monkeypatch.setattr(fp, "texto_pdf", lambda url: "NVIDIA (NVDA) [ST] P 11/20/2026 12/01/2026 $1,000,001 - $5,000,000")
    monkeypatch.setattr(fp, "codigos", lambda a, b: fp.Codigos([
        ("20261101", "037833100", "AAPL"), ("20261101", "594918104", "MSFT"), ("20261101", "191216100", "KO")]))
    return diario


def test_anota_lo_nuevo_una_vez_y_distingue_lo_que_vio_tarde(nube):
    x = {(y["quien"], y["activo"], y["que"]): y for y in sg.seguir(AHORA)}
    assert ("Warren Buffett", "MSFT", "compra nueva") in x and ("Warren Buffett", "KO", "vende todo") in x
    assert not x["Warren Buffett", "MSFT", "compra nueva"]["a_tiempo"]  # se publicó en noviembre
    assert x["Starboard (Jeff Smith)", "KO", "entra con más de 5 %"]["a_tiempo"]
    assert x["Hon. Nancy Pelosi", "NVDA", "compra"]["monto"] == 1_000_001
    assert sg.seguir(AHORA) == []
    assert json.loads(sg.ESTADO.read_text())["sec_hasta"] == "2026-12-21"


def test_si_una_fuente_falla_guarda_las_demas_y_la_reintenta(nube, monkeypatch):
    def roto(filas, cod):
        raise ValueError("caída")
    monkeypatch.setattr(sg, "activistas", roto)
    assert {y["fuente"] for y in sg.seguir(AHORA)} == {"13F", "congreso"}
    est = json.loads(sg.ESTADO.read_text())
    assert est["fallas"] == ["activistas (13D)"] and "sec_hasta" not in est


def test_califica_solo_lo_visto_a_tiempo_y_desde_la_sesion_siguiente():
    fechas = [d.date() for d in pd.bdate_range("2026-12-21", periods=10)]
    c = pd.DataFrame({"SPY": [100.0] * 10, "NVDA": [10.0] * 3 + [11.0] * 7}, index=fechas)
    o = c.copy()
    base = {"fuente": "congreso", "que": "compra", "activo": "NVDA", "visto": AHORA.isoformat(), "publicado": "2026-12-20"}
    d = [base | {"a_tiempo": True}, base | {"a_tiempo": False}, base | {"a_tiempo": True, "que": "vende"}]
    o.iloc[3] = [100.0, 10.0]  # entra el 24, la sesión posterior a verlo
    assert sg.calificar(d, o, c, fechas[6]) == 0  # la quinta sesión aún no termina
    assert sg.calificar(d, o, c, fechas[7]) == 1
    assert d[0]["notas"] == {"5": pytest.approx(9.7)} and "notas" not in d[1] and "notas" not in d[2]


def test_la_mente_cuenta_por_persona_activo_y_fuente(nube):
    sg.seguir(AHORA)
    sg.publicar(sg.leer(), AHORA)
    s = m.Saber()
    s.movimientos = json.loads(sg.RESUMEN.read_text())
    s.piezas = []
    assert "MSFT" in m.responder(s, "¿qué compró Buffett?", AHORA)["respuesta"]
    r = m.responder(s, "¿qué compraron los congresistas?", AHORA)["respuesta"]
    assert "NVDA" in r and "MSFT" not in r and mv.AVISO in r
    assert "No tengo un movimiento publicado reciente de Michael Burry" in m.responder(s, "¿y qué hizo Burry?", AHORA)["respuesta"]
    assert "Warren Buffett" in sg.INFORME.read_text() and "None" not in sg.INFORME.read_text()


def test_sin_lector_lo_dice_y_no_roba_otras_preguntas():
    assert "Todavía no puedo ver" in m.responder(m.Saber(), "¿qué hacen los activistas?", AHORA)["respuesta"]
    assert m.intencion("¿quién compra en SPY ahora?") == "footprint"
    assert m.intencion("¿qué harías con NVDA?") != "movimientos"


def test_no_confunde_un_cambio_de_codigo_ni_muestra_declaraciones_de_hace_anios():
    c = [{"empresa": "TEVA PHARMACEUTICAL", "que": "vende todo"}, {"empresa": "TEVA PHARM", "que": "compra nueva"},
         {"empresa": "AMERICAN AIRLINES", "que": "vende todo"}, {"empresa": "AMERICAN EXPRESS", "que": "compra nueva"}]
    assert sg.sin_renombres(c) == c[2:]
    assert sg.vieja({"publicado": "2026-12-22", "operado": "2019-08-23"})
    assert not sg.vieja({"publicado": "2026-12-22", "operado": "2026-11-27"}) and not sg.vieja({"publicado": "2026-12-22"})


def test_dice_que_la_cartera_no_cambio():
    r = {"recientes": [{"quien": "X", "fuente": "13D"}], "generado": "2026-12-23T08:00:00+00:00",
         "carteras": {"Warren Buffett": {"cierre": "2026-09-30", "publicado": "2026-11-14", "cambios": 0}}}
    from datetime import UTC, datetime

    from probable import movimientos as mv
    assert "no trae cambios grandes" in mv.contar(r, "¿qué compró Buffett?", datetime(2026, 12, 23, 9, tzinfo=UTC))[0]


def test_un_13f_que_fallo_se_reintenta_aunque_nadie_mas_presente(nube, monkeypatch):
    bien = sg.carteras

    def a_medias(filas, conocidas, cod, estado):
        conocidas.add("a2.txt")
        raise ValueError("caída")
    monkeypatch.setattr(sg, "carteras", a_medias)
    assert "13F" not in {y["fuente"] for y in sg.seguir(AHORA)}
    monkeypatch.setattr(sg, "carteras", bien)
    assert {y["fuente"] for y in sg.seguir(AHORA)} == {"13F"}
    assert not json.loads(sg.ESTADO.read_text())["pendiente_13f"]


def test_una_cartera_nueva_sin_cambios_reemplaza_a_la_anterior(nube):
    sg.seguir(AHORA)
    est = json.loads(sg.ESTADO.read_text())
    est["carteras"]["Warren Buffett"] = {"publicado": "2027-02-14", "cierre": "2026-12-31", "cambios": 0}
    sg.ESTADO.write_text(json.dumps(est))
    sg.publicar(sg.leer(), AHORA)
    r = json.loads(sg.RESUMEN.read_text())
    assert not [x for x in r["recientes"] if x["fuente"] == "13F"]
    assert "no trae cambios grandes" in mv.contar(r, "¿qué compró Buffett?", AHORA)[0]


def test_un_acceso_negado_no_parece_un_documento_vacio(monkeypatch):
    class R:
        status_code, content = 403, b""

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def raise_for_status(self):
            raise fp.requests.HTTPError("403")
    monkeypatch.setattr(fp.requests, "get", lambda *a, **k: R())
    monkeypatch.setattr(fp.time, "sleep", lambda s: None)
    assert fp.texto("https://x/indice") == ""
    for f in (fp.documento, fp.texto_pdf):
        with pytest.raises(fp.requests.HTTPError):
            f("https://x/doc")
