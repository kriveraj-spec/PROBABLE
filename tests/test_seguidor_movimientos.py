import json
from datetime import UTC, date, datetime, timedelta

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
    monkeypatch.setattr(fp, "informes_oge", lambda quien: [{"doc": "F1", "enlace": "https://x/F1.pdf", "publicado": date(2026, 11, 19)}])
    monkeypatch.setattr(fp, "nombres", lambda: mv.Nombres([("INTC", "INTEL CORP"), ("KR", "KROGER CO")]))
    camara = fp.texto_pdf
    monkeypatch.setattr(fp, "texto_pdf", lambda url: OGE if url.endswith("F1.pdf") else camara(url))
    monkeypatch.setattr(sg, "N_CUENTAS", 1)
    monkeypatch.setattr(fp, "hyperliquid", lambda c=None: _posicion("BTC", 1) if c else {"leaderboardRows": [_cuenta("0xaaaa1111", 9), _cuenta("0xbbbb2222", 1)]})
    return diario


OGE = """1 INTEL CORP lourchaso 9/2412026 No $1 001 • $15 000
2 INTELCORP purchase 9/24/2026 No $15,001 - $50,000
3 KROGER CO purchase 9/24/2026 No $1 001 • $15 000
4 KROGER CO salo 9/10/2026 Yos $1 001 -$15 000
5 MIAMI DADE CNTY FL AVIATION REV 5.00 % Due Oct 1, 2031 lourchaso 9/7/2026 Yes $1 000 001 - $5 000 000"""


def _cuenta(x, gano):
    return {"ethAddress": x, "accountValue": "200000", "displayName": None, "windowPerformances": [["month", {"vlm": "5"}], ["allTime", {"pnl": str(gano)}]]}


def _posicion(moneda, signo, valor=100_000):
    return {"marginSummary": {"accountValue": "200000"}, "assetPositions": [{"position": {"coin": moneda, "szi": str(signo), "positionValue": str(valor)}}]}


def test_trump_se_junta_por_empresa_y_solo_sale_el_ultimo_informe(nube):
    x = {y["activo"]: y for y in sg.seguir(AHORA) if y["fuente"] == "presidente"}
    assert x.keys() == {"INTC", "KR"} and x["INTC"]["monto"] == 16_002 and x["INTC"]["que"] == "compra"
    assert x["KR"]["que"] == mv.AMBOS and x["KR"]["que"] not in sg.COMPRAS and not x["INTC"]["a_tiempo"]
    sg.publicar(sg.leer(), AHORA)
    r = json.loads(sg.RESUMEN.read_text())
    t = "\n".join(mv.contar(r, "¿Qué compró Donald Trump?", AHORA))
    assert "INTC, al menos US$16,002" in t and "gestores externos" in t and "Pelosi" not in t
    assert m.intencion("¿conviene copiar las operaciones de Trump?") == "movimientos" == m.intencion("¿qué compró Trump?")


def test_si_el_buscador_de_la_oge_llega_vacio_avisa(nube, monkeypatch):
    monkeypatch.setattr(fp, "informes_oge", lambda quien: [])
    assert not [y for y in sg.seguir(AHORA) if y["fuente"] == "presidente"]
    assert json.loads(sg.ESTADO.read_text())["fallas"] == ["Presidente Trump (OGE)"]


def test_cripto_guarda_la_foto_y_luego_anota_solo_lo_nuevo(nube, monkeypatch):
    assert not [y for y in sg.seguir(AHORA) if y["fuente"].startswith("cripto")]
    c = json.loads(sg.ESTADO.read_text())["cripto"]
    assert c["cripto"][0]["cuenta"] == "0xaaaa1111" and c["cripto_azar"][0]["cuenta"] == "0xbbbb2222"
    monkeypatch.setattr(fp, "hyperliquid", lambda c=None: _posicion("BTC", -1))  # la tabla ya no se vuelve a pedir
    x = [y for y in sg.seguir(AHORA + timedelta(days=1)) if y["fuente"].startswith("cripto")]
    assert [(y["fuente"], y["que"], y["activo"]) for y in x] == [("cripto", mv.BAJA, "BTC/USD"), ("cripto_azar", mv.BAJA, "BTC/USD")]
    sg.publicar(sg.leer(), AHORA)
    t = "\n".join(mv.contar(json.loads(sg.RESUMEN.read_text()), "¿qué hacen los traders de cripto?", AHORA))
    assert "0xaaaa…1111 apuesta a que baja BTC/USD" in t and "Buffett" not in t
    assert [y["fuente"] for y in json.loads(sg.RESUMEN.read_text())["recientes"]].count("cripto_azar") == 0


def test_cripto_se_califica_desde_el_dia_siguiente_y_segun_su_lado(monkeypatch):
    t = lambda d: int(datetime(2026, 12, d, tzinfo=UTC).timestamp() * 1000)
    monkeypatch.setattr(fp, "hyperliquid", lambda c: [{"t": t(d), "T": t(d + 1) - 1, "o": "100", "c": "90"} for d in (23, 24, 25)])
    d = [{"fuente": "cripto", "que": mv.BAJA, "activo": "BTC/USD", "visto": AHORA.isoformat(), "publicado": "2026-12-23"}]
    assert sg.calificar_cripto(d, datetime(2026, 12, 24, 12, tzinfo=UTC)) == 0  # el día 24 aún no cierra
    assert sg.calificar_cripto(d, datetime(2026, 12, 25, 12, tzinfo=UTC)) == 1 and d[0]["notas"] == {"1": 9.8}
    d.append(d[0] | {"fuente": "cripto_azar", "notas": {"1": -1.0}})
    assert "al azar: -1.00 %" in mv._marcador(sg.marcador(d))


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
    assert {y["fuente"] for y in sg.seguir(AHORA)} == {"13F", "congreso", "presidente"}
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
