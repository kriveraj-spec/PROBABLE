"""La app: junta la mente sin inventar, agrupa velas sin mirar fuera de horario y solo atiende a este equipo."""

import json
import threading
import urllib.error
import urllib.request
from datetime import UTC, datetime

import pandas as pd
import pytest

from herramientas import app
from probable import interfaz, mente

AHORA = datetime(2027, 1, 7, 19, 0, tzinfo=UTC)


def _saber():
    s = mente.Saber()
    s.ojos = {"cierre_vela": "2027-01-07T18:45:00+00:00", "miradas": {"SPY": {"precio": 740.0, "dia": 0.01, "tendencia": {"hoy": "sube"}}}}
    s.graficos = {"TLT": {"fecha": "2027-01-06", "cierre": 84.0, "senales": {"macd": -1}}}
    s.rangos = {"SPY": {1: {"fecha": "2027-01-06", "cierre": 700.0, "p05": -0.01, "p95": 0.02, "h": 1}}}
    s.lectura = {"SPY": {"fecha": "2027-01-06", "plazos": {}, "plan": {"fecha": "2027-01-06", "lado": 1, "entrada": 700.0, "stop": 690.0, "objetivos": [710.0, 720.0],
                                                         "chances": {"objetivo": 0.4, "stop": 0.5, "ninguno": 0.1}, "base": 0.5}}}
    return s


class MercadoFalso:
    def velas(self, a, plazo, ahora):
        return [["2027-01-06", 1.0, 2.0, 0.5, 1.5, 10]]

    def precio(self, a):
        raise RuntimeError("clave secreta 123")


def test_la_ficha_dice_lo_medido_y_deja_vacio_lo_que_falta():
    d = {x["a"]: x for x in interfaz.estado(_saber(), AHORA)["activos"]}
    spy, tlt = d["SPY"], d["TLT"]
    assert spy["accion"] == "ESPERAR" and spy["rangos"][0]["lo"] == pytest.approx(693) and spy["rangos"][0]["hi"] == pytest.approx(714)
    assert spy["plan"]["gana"] == pytest.approx(0.4 / 0.9)
    assert [(g["grupo"], [(i["n"], i["lado"]) for i in g["lista"]]) for g in tlt["indicadores"]] == [("Tendencia", [("MACD", -1)])]
    assert spy["indicadores"] == []
    assert tlt["plan"] is None and tlt["rangos"] == [] and tlt["dia"] is None


def test_las_velas_cortas_se_agrupan_desde_la_apertura_y_sin_horario_extendido():
    t = pd.to_datetime(["2027-01-06T14:15Z", "2027-01-06T14:30Z", "2027-01-06T14:45Z", "2027-01-06T15:30Z", "2027-01-06T21:00Z"], utc=True)
    b = pd.DataFrame({"timestamp": t, "open": [9, 1, 2, 3, 9], "high": [9, 4, 5, 6, 9], "low": [9, 0.5, 1, 2, 9], "close": [9, 2, 3, 4, 9], "volume": [9, 1, 2, 3, 9]})
    v = interfaz.velas(b, 60)
    assert [x[1:] for x in v] == [[1, 5, 0.5, 3, 3], [3, 6, 2, 4, 3]]
    assert v[0][0] == int(t[1].timestamp())


@pytest.fixture
def url():
    s = app.atender(app.Central(MercadoFalso(), _saber), 0)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{s.server_address[1]}"
    s.shutdown()
    s.server_close()


def _pedir(u, **cabeceras):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=cabeceras), timeout=20) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


def test_el_servidor_da_la_pagina_los_datos_y_nada_mas(url):
    assert "PROBABLE" in _pedir(url + "/")[1]
    d = json.loads(_pedir(url + "/datos.json")[1])
    assert d["vivo"] and d["mercado"]
    assert json.loads(_pedir(url + "/velas/SPY.json?plazo=1H")[1])[0][4] == 1.5
    assert _pedir(url + "/velas/NOEXISTE.json")[0] == 404
    assert _pedir(url + "/..%2f.env")[0] == 404 and _pedir(url + "/../.env")[0] == 404
    assert _pedir(url + "/datos.json", Host="malo.example")[0] == 403
    codigo, cuerpo = _pedir(url + "/precio?a=SPY")
    assert codigo == 502 and "secreta" not in cuerpo


def test_la_foto_fija_lleva_velas_y_se_marca_como_foto(tmp_path):
    assert app.exportar(tmp_path, app.Central(MercadoFalso(), _saber)) == 2
    assert json.loads((tmp_path / "datos.json").read_text(encoding="utf-8"))["vivo"] is False
    assert (tmp_path / "velas" / "SPY.json").exists() and (tmp_path / "index.html").exists()


def test_cada_indicador_diario_tiene_un_lugar_en_pantalla():
    assert sorted(k for g in interfaz.INDICADORES.values() for k in g) == sorted(interfaz.ESTRATEGIAS)


def test_en_media_sesion_no_hay_velas_despues_del_cierre():
    t = pd.date_range("2026-12-24 14:30", "2026-12-24 20:45", freq="15min", tz="UTC")  # cerró a las 13:00 de Nueva York
    d = pd.DataFrame({"timestamp": t, "open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0, "volume": 1})
    assert [len(interfaz.velas(d, m)) for m in (15, 60, 240)] == [14, 4, 1]


def test_noticias_solo_del_activo_y_de_la_semana():
    s = mente.Saber(titulares=[{"titular": x, "publicado": f, "simbolos": [a]} for x, f, a in
                               [("vieja", "2026-12-01T10:00:00Z", "SPY"), ("ajena", "2026-12-24T10:00:00Z", "TLT"), ("suya", "2026-12-24T10:00:00Z", "SPY")]])
    assert [n["titulo"] for n in interfaz.noticias(s, "SPY", datetime(2026, 12, 27, tzinfo=UTC))] == ["suya"]


def test_lo_que_pasa_afuera_entra_como_contexto():
    ahora = datetime(2027, 1, 6, 15, tzinfo=UTC)
    n = {"publicado": "2027-01-06T12:00:00+00:00", "activos": ["SPY"], "fuente": "SEC"}
    s = _saber()
    s.mundo = {"cuando": ahora.isoformat(), "novedades": [n | {"titulo": "resultados", "clases": ["resultados"]}, n | {"titulo": "papeleo", "clases": ["interno"]}],
               "expectativas": [{"activo": "SPY", "sesion": "2027-01-06", "registrada": "x", "vara": 0.26, "prob": 0.72, "manda": "resultados"}]}
    spy = next(x for x in interfaz.estado(s, ahora)["activos"] if x["a"] == "SPY")
    assert [x["titulo"] for x in spy["noticias"]] == ["resultados"]
    assert "72 % de que se mueva fuerte" in spy["espera"]


def test_los_grandes_salen_solo_en_su_activo():
    s = _saber()
    s.movimientos = {"recientes": [{"fuente": "13F", "quien": "Fondo X", "que": "compra nueva", "activo": "SPY", "publicado": "2026-11-14"}]}
    s.cot = {"semanas": 26, "lectura": {"SPY": {"posicion": "2027-01-05", "publicado": "2027-01-08", "indice": 85.0, "lado": 1}},
             "historia": {"pasa": False, "diseño": 0.1, "juicio": -0.1}}
    x = {x["a"]: x for x in interfaz.estado(s, AHORA)["activos"]}
    assert len(x["SPY"]["grandes"]) == 1 and "85 de 100" in x["SPY"]["cot"]
    assert x["TLT"]["grandes"] == [] and x["TLT"]["cot"] == ""


def test_la_ficha_lleva_los_dibujos_y_lo_que_fallo():
    s = _saber()
    s.dibujos = {"marcador": {}, "previsiones": [
        {"activo": "SPY", "plazo": "dia", "sesion": "2027-01-06", "desde": "x", "vence": "y", "sube": 0.52, "normal_pct": 0.8, "porque": ["el volumen: más movimiento"],
         "dibujos": [{"n": 1, "nombre": "sube tarde", "p": 0.2, "camino_pct": [0.1, 0.2]}]}],
        "ultimas_notas": [{"activo": "SPY", "plazo": "dia", "sesion": "2027-01-05", "k": 25, "parecido": 0.4, "quieto": 0.6, "acerto": False, "dijo": "sube", "salio": "baja",
                           "causa": "rumbo", "dijo_pct": [0.1], "real_pct": [-0.1]}]}
    d = {x["a"]: x for x in interfaz.estado(s, AHORA)["activos"]}
    assert d["SPY"]["futuro"]["plazos"]["dia"]["dibujos"][0]["nombre"] == "sube tarde"
    assert d["SPY"]["futuro"]["notas"][0]["causa"] == "fue al revés" and d["TLT"]["futuro"] is None
    r = mente.responder(s, "¿cómo seguirá el gráfico de SPY?", AHORA)
    assert r["tipo"] == "dibujos" and "sube tarde 20 %" in r["respuesta"]


def test_la_lectura_paso_a_paso_llega_con_sus_notas():
    s = _saber()
    s.analisis = {"activos": {"SPY": {"sesion": "2027-01-06", "conclusion": {"lado": 0, "texto": "esperar"}}}, "marcador": {"conclusion": {"n": 9, "acierto": 0.5, "base": 0.6}},
                  "notas": [{"activo": "TLT", "sesion": f"2026-12-0{i}", "pasos": {}, "fallo": None, "paso": ""} for i in range(1, 6)]}
    e = interfaz.estado(s, AHORA)
    x = {x["a"]: x["analisis"] for x in e["activos"]}
    assert x["SPY"]["conclusion"]["texto"] == "esperar" and x["SPY"]["notas"] == []
    assert [n["sesion"] for n in x["TLT"]["notas"]] == ["2026-12-05", "2026-12-04", "2026-12-03"] and "conclusion" not in x["TLT"]
    assert e["lectura"]["conclusion"]["n"] == 9
