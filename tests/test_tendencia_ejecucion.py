"""LAB-67 en sombra. Precios y registros sintéticos, sin descargar ni mandar órdenes."""

import json

import pandas as pd
import pytest

from herramientas import tendencia_vivo as tv
from tests.test_zona_ruido import _velas


def test_ventana_sip_no_pide_dias_reservados_durante_el_arranque():
    with pytest.raises(ValueError, match="vigilancia"):
        tv.intervalo_sip(pd.Timestamp("2026-12-08 22:00Z"))
    inicio, fin = tv.intervalo_sip(pd.Timestamp("2026-12-21 18:00Z"))
    assert inicio == pd.Timestamp("2026-12-09 05:00Z")
    assert fin == pd.Timestamp("2026-12-21 17:40Z")
    inicio, fin = tv.intervalo_sip(pd.Timestamp("2027-03-10 18:00Z"))
    assert fin - inicio == pd.Timedelta(days=40)


@pytest.fixture
def sesion(monkeypatch):
    b = _velas(17).assign(open=100.0, close=100.0, vwap=100.0)
    fecha = str(b.timestamp.iloc[-1].tz_convert(tv.intradia.ZONA).date())
    monkeypatch.setattr(tv, "INICIO", fecha)
    b.loc[b.index[-1], "close"] = 110.0
    return b, fecha


def decision(fecha, vela=1, tipo="entra", signo=-1, retraso="0s"):
    t = tv.hora_vela(fecha, vela) + pd.Timedelta(retraso)
    return {"clase": "decision", "activo": "SPY", "fecha": fecha, "vela": vela,
            "tipo": tipo, "dir": signo, "visto": t.isoformat(), "fuente": "IEX"}


def test_una_revision_sip_no_borra_ni_invierte_la_entrada_archivada(sesion):
    b, fecha = sesion
    diario = [decision(fecha)]
    sin = tv.calificar(b, diario)[0]
    assert sin["ops"] == 0 and sin["ops_real"] == 1
    assert sin["real_pb"] == round(1e4 * (-0.1 - tv.costo("SPY")), 2)
    b.loc[b.index[-25:-1], "close"] = 102.0
    opuesta = tv.calificar(b, diario)[0]
    assert opuesta["ideal_pb"] > 0
    assert opuesta["real_pb"] == sin["real_pb"]
    assert opuesta["vistas"] == 0
    assert diario == [decision(fecha)]


def test_apertura_disponible_para_entrada_y_salida_aunque_sip_no_las_vea(sesion):
    b, fecha = sesion
    b.loc[b.index[-23], "open"] = 102.0  # 10:15 NY
    b.loc[b.index[-20], "open"] = 108.0  # 11:00 NY
    entrada = decision(fecha, signo=1, retraso="1us")
    salida = decision(fecha, 3, "sale", 1, "15min 1s")
    nota = tv.calificar(b, [entrada, salida])[0]
    assert nota["ops_real"] == 1
    assert nota["real_pb"] == round(1e4 * (108 / 102 - 1 - tv.costo("SPY")), 2)


@pytest.mark.parametrize("defecto", ["temprana", "sin_zona", "signo", "repetida", "salida", "orden", "lote"])
def test_diario_ambiguo_no_genera_nota_real_ni_se_cuenta_como_cero(sesion, defecto):
    b, fecha = sesion
    entrada = decision(fecha)
    diario = {
        "temprana": [decision(fecha, retraso="-1s")],
        "sin_zona": [entrada | {"visto": fecha + "T10:00:00"}],
        "signo": [entrada | {"dir": True}],
        "repetida": [entrada, decision(fecha, signo=1)],
        "salida": [entrada, decision(fecha, 3, "sale", 1)],
        "orden": [decision(fecha, retraso="45min"), decision(fecha, 3, "sale")],
        "lote": [decision(fecha, retraso="31min"), decision(fecha, 3, "sale", retraso="2min")],
    }[defecto]
    nota = tv.calificar(b, diario)[0]
    assert nota["ideal_pb"] == 0 and nota["real_pb"] is None and nota["aviso_real"]
    reporte = tv.informe(diario + [nota], b, tv.hora_vela(fecha, 25))
    assert nota["aviso_real"] in reporte and "nan" not in reporte.lower()


def test_cierre_iex_no_se_califica_hasta_disponer_de_sip(sesion):
    b, fecha = sesion
    hoy = tv.hora_vela(fecha, 1).normalize()
    parcial = tv.combinar(b.iloc[:-1], b.iloc[-26:], hoy)
    assert tv.calificar(parcial, []) == []
    final = tv.combinar(b, b.iloc[-26:], hoy)
    assert tv.calificar(final, [])[0]["ideal_pb"] == 0


def test_vela_de_ejecucion_ambigua_queda_pendiente_y_cartera_exige_tres_activos(sesion):
    b, fecha = sesion
    doble = pd.concat([b, b.iloc[[-24]].assign(open=99.0)], ignore_index=True)
    assert tv.calificar(doble, [decision(fecha)]) == []
    notas = tv.calificar(b, [decision(fecha)])
    assert "Sin fechas comparables" in tv.informe(notas, b, tv.hora_vela(fecha, 25))


def test_no_reabre_fecha_calificada_ni_agrega_otra_accion_para_una_vela(sesion):
    b, fecha = sesion
    b.loc[b.index[-25], "close"] = 101.0
    ahora = tv.hora_vela(fecha, 25)
    assert tv.anotar(b, tv.calificar(b, []), ahora) == []
    previas = [decision(fecha), decision(fecha, 3, "sale")]
    b.loc[b.index[-25], "close"] = 100.0
    b.loc[b.index[-23], "close"] = 101.0
    assert not any(r["vela"] == 3 for r in tv.anotar(b, previas, ahora))


def test_sello_posterior_a_la_descarga_y_al_calculo(sesion, monkeypatch, tmp_path):
    b, fecha = sesion
    b.loc[b.index[-25], "close"] = 101.0
    b = b.iloc[:-24]
    inicio = tv.hora_vela(fecha, 1)
    fin = inicio + pd.Timedelta("15min 1us")
    reloj = [inicio]
    archivo = tmp_path / "prueba.jsonl"
    monkeypatch.setattr(tv, "ARCHIVO", archivo)
    monkeypatch.setattr(tv, "INFORME", tmp_path / "informe.md")
    monkeypatch.setattr(tv, "_ahora", lambda: reloj[0])
    monkeypatch.setattr(tv, "descargar", lambda _: b)
    original = tv.anotar

    def calcular(*args):
        nuevas = original(*args)
        reloj[0] = fin
        return nuevas

    monkeypatch.setattr(tv, "anotar", calcular)
    tv.main()
    tv.main()
    votos = [json.loads(l) for l in archivo.read_text(encoding="utf-8").splitlines()]
    assert len(votos) == 1 and pd.Timestamp(votos[0]["visto"]) == fin
