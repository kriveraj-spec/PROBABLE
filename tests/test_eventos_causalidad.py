"""Sesiones, sellos y controles de LAB-62 con fuentes sintéticas aisladas."""

import json
from datetime import date, datetime

import numpy as np
import pandas as pd
import pytest

from herramientas import eventos_vivo as ev
from probable import cerebro_eventos as ce
from probable import monitor


def ny(t):
    return pd.Timestamp(t, tz="America/New_York").to_pydatetime()


@pytest.fixture(autouse=True)
def aislar(tmp_path, monkeypatch):
    def prohibir(*args, **kwargs):
        pytest.fail("Sin proveedor de mercado en las pruebas")

    monkeypatch.setattr(ev, "_descargar", prohibir)
    monkeypatch.setattr(ev, "SUBASTAS", tmp_path / "subastas.jsonl")
    monkeypatch.setattr(ev, "DECISIONES", tmp_path / "decisiones.jsonl")
    monkeypatch.setattr(ev, "ESTADO", tmp_path / "pesos.json")
    monkeypatch.setattr(ev.calendario, "proximas", list)


def test_sin_historia_no_pide_reserva_ni_interpreta_hora_local_ambigua():
    assert ev.cierres_diarios(ahora=ny(str(monitor.INICIO_VIGILANCIA) + " 15:30")) == {}
    with pytest.raises(ValueError, match="zona"):
        ev.cierres_diarios(ahora=datetime(2026, 12, 21, 14))


def test_corte_en_solicitud_y_en_respuesta_sin_duplicados_ni_vela_de_hoy(monkeypatch):
    def respuesta(simbolos, inicio, fin):
        assert inicio == ny("2026-12-09 00:00")
        assert fin == ny("2026-12-16 23:59:59")
        return pd.DataFrame({
            "symbol": ["TLT"] * 10 + ["QQQ"],
            "timestamp": [ny(f"2026-12-{d:02} 00:00") for d in (8, 9, 10, 10, 11, 12, 14, 15, 16, 17, 16)],
            "close": [44.0, 100, 101, 102, 103, 104, np.inf, -1, 105, 999, 106],
        })

    monkeypatch.setattr(ev, "_descargar", respuesta)
    cierres = ev.cierres_diarios(ahora=ny("2026-12-17 13:15"))
    assert set(cierres) == {"TLT"}
    assert cierres["TLT"].dropna().to_dict() == {
        date(2026, 12, 9): 100, date(2026, 12, 11): 103, date(2026, 12, 16): 105}
    assert cierres["TLT"].pct_change(fill_method=None).dropna().empty


def test_solo_subastas_ya_vistas_y_con_zona_en_el_sello():
    corte = ny("2026-12-17 13:00")
    a = {"fecha": "2026-12-24", "visto_en": "2026-12-17T18:00:00Z"}
    f = {"fecha": "2026-12-28", "visto_en": "2026-12-17T18:00:01Z"}
    r = [a, f, a, f | {"visto_en": "2026-12-16 12:00"}, {"fecha": "2026-12-29"}, None]
    assert ev.subastas_vistas(r, corte) == [date(2026, 12, 24)]
    assert ev.subastas_vistas(r, ny("2026-12-17 13:01")) == [date(2026, 12, 24), date(2026, 12, 28)]


def propuesta(tipo, entrada, salida):
    return pd.DataFrame([{"tipo": tipo, "activo": "SPY" if tipo == "fed" else "TLT",
                          "dir": 1 if tipo == "fed" else -1, "entrada": entrada, "salida": salida,
                          "dias": 1 if tipo == "fed" else 5, "r": np.nan}])


@pytest.mark.parametrize(("tipo", "dia", "fin", "hora", "acepta"), [
    ("fed", 17, 18, "14:00:00", True),
    ("fed", 17, 18, "14:00:01", False),
    ("subasta", 17, 24, "16:00:00", True),
    ("subasta", 17, 24, "16:00:01", False),
    ("fed", 23, 24, "13:15:00", False),  # el anuncio no cabe en el día corto
    ("fed", 24, 28, "12:00:00", False),
    ("subasta", 24, 31, "13:00:00", True),
    ("subasta", 24, 31, "13:00:01", False),
    ("subasta", 25, 31, "10:00:00", False),
])
def test_control_separado_sin_inventar_fuerza_y_limite_oficial(tipo, dia, fin, hora, acepta):
    ahora = ny(f"2026-12-{dia} {hora}")
    hoy = ahora.date()
    d = ev.decidir(propuesta(tipo, hoy, date(2026, 12, fin)), {}, ce.Meta())
    assert d.fuerza.isna().all() and d.fuerza_control.eq(1.0).all()
    assert "Sin estimar" in ev.informe(d, hoy)
    assert ev.anotar(pd.concat([d, d]), hoy, ahora) == int(acepta)
    if acepta:
        assert ev.anotar(d, hoy, ahora) == 0
        v = json.loads(ev.DECISIONES.read_text(encoding="utf-8"))
        assert v["fuerza"] is None and v["fuerza_control"] == 1.0
        assert v["activos"] == (list(ev.INDICES) if tipo == "fed" else ["TLT"])
    else:
        assert not ev.DECISIONES.exists()


def test_revalida_el_reloj_tras_descargar_y_no_anticipa_subasta(monkeypatch):
    monkeypatch.setattr(ev.calendario, "proximas", lambda: [date(2026, 12, 18)])
    ev.SUBASTAS.write_text('{"fecha":"2026-12-24","visto_en":"2026-12-17T14:00:00-05:00"}\n', encoding="utf-8")
    tiempos = iter([ny("2026-12-17 13:59:59"), ny("2026-12-17 14:00:01")])
    monkeypatch.setattr(ev, "_ahora", lambda: next(tiempos))
    informe = ev.seccion(registrar=True)
    assert "víspera de la Fed" in informe and "| subasta del Tesoro |" not in informe
    assert not ev.DECISIONES.exists()


def test_sin_pesos_se_conserva_el_control_y_no_se_inventa_un_cincuenta_por_ciento(monkeypatch):
    monkeypatch.setattr(ev.calendario, "proximas", lambda: [date(2027, 3, 17)])
    texto = ev.seccion(True, ny("2027-03-16 12:00"))
    assert "Sin calibración" in texto
    v = json.loads(ev.DECISIONES.read_text(encoding="utf-8"))
    assert v["fuerza"] is None and v["fuerza_control"] == 1.0


def test_datos_suficientes_no_incluyen_el_dia_de_la_entrada(monkeypatch):
    ev.ESTADO.write_text(json.dumps(ce.Meta().a_dict()), encoding="utf-8")
    monkeypatch.setattr(ev.calendario, "proximas", lambda: [date(2027, 5, 19)])
    ses = ev.sesiones(monitor.INICIO_VIGILANCIA, date(2027, 5, 19))
    precios = 100 * np.exp(np.cumsum(np.random.default_rng(62).normal(0, 0.01, len(ses))))
    df = pd.DataFrame({"symbol": "SPY", "timestamp": [ny(str(d)) for d in ses], "close": precios})
    monkeypatch.setattr(ev, "_descargar", lambda *_: df)
    hora = ny("2027-05-18 13:55")
    d = ev.cierres_diarios(ahora=hora)
    assert d["SPY"].index.max() == date(2027, 5, 17)
    ev.seccion(True, hora)
    v = json.loads(ev.DECISIONES.read_text(encoding="utf-8"))
    assert v["fuerza"] == 0.5 and v["fuerza_control"] == 1.0
