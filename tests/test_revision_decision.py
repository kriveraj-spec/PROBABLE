"""Revisión en sombra y contrafactuales con registros fabricados, sin red ni precios externos."""

import json
import sys

import numpy as np
import pandas as pd
import pytest

from herramientas import autoaprendiz_vivo as av
from herramientas import cerebro_vivo as cv
from herramientas import eventos_vivo, integral, lab59, lab60
from probable import cerebro_integrado as cb
from probable import errores
from probable import revision_decision as rd
from tests.test_autoaprendiz import barras

T = pd.Timestamp("2026-12-17 10:00", tz="America/New_York")
AHORA = T + pd.Timedelta(minutes=35)
RANGO = {"activo": "SPY", "inicio": T.isoformat(), "p05": -0.01, "p95": 0.01}


def voto(**cambios):
    return {"activo": "SPY", "autor": cb.VERSION2, "inicio": T.isoformat(), "hecho_en": AHORA.isoformat(),
            "dir": 1, "plazo": "2 h", "p_sube_2h": 0.6, "explora": False, "porque": "simulado",
            "alternativas": {k: {"neto_pb": 2.0, "limite": 0.1} for k in cb.PLAZOS}} | cambios


def panel():
    fila = dict.fromkeys(cb.RASGOS, 0.0)
    fila.update(activo="SPY", inicio=T, decision=T + pd.Timedelta(minutes=15), sigma=0.01,
                fecha=pd.Timestamp("2026-12-17"), spy_ap=0.002, r=0.01, noticias=0.0)
    for k in cb.PLAZOS:
        fila[f"R_{k}"] = 0.01
        fila[f"fin_{k}"] = fila["decision"] + pd.Timedelta(hours=2 if k == "2 h" else 6)
    return pd.DataFrame([fila])


def test_memoria_pondera_cada_sesion_igual_y_no_mira_hoy():
    v = pd.DataFrame({"fecha": pd.to_datetime(["2026-12-14", "2026-12-14", "2026-12-15", "2026-12-17",
                                              "2026-12-18", "2026-12-16", "2026-12-16", "2026-12-16"]),
                      "p_sube_2h": 1.0, "R2": [0.1, 0.1, 0.0, 0.1, 0.1, np.nan, 0.1, 0.1],
                      "dir": 0, "activo": ["SPY"] * 7 + ["QQQ"], "autor": [cb.VERSION2] * 6 + [cb.VERSION, cb.VERSION2]})
    assert rd.memoria(v, "SPY", "2026-12-17") == {
        "sesiones": 2, "evaluadas": 3, "brier": 0.5, "contra_neutral": -0.25}


def test_una_opinion_por_autor_sin_futuros_exploracion_ni_otro_activo():
    antes = voto(autor=cb.VERSION, dir=-1, explora=True)
    op = voto(autor=av.AUTOR, dir=-1)
    pares = [op, op | {"dir": 1}, voto(autor=av.CHARTISTA, hecho_en=(AHORA + pd.Timedelta(seconds=1)).isoformat()),
             voto(autor=av.EXPLORADOR, activo="QQQ"), voto(autor=av.EXPLORADOR2, hecho_en=T.isoformat())]
    v = voto()
    rev = rd.revisar(v, antes, pares, RANGO, 0.0, 1.0, {})
    assert rev["opiniones_2h"] == {av.AUTOR: -1}
    assert rev["dir"] == 0 and "discrepan" in rev["frenos"][0]
    assert v == voto()
    assert rd.revisar(v, antes, [], RANGO, 0, 1, {})["dir"] == 1


def test_frenos_no_generan_entradas_ni_extrapolan_a_otro_plazo():
    def mirar(v, riesgo=RANGO, noticias=0.0, memoria=None):
        return rd.revisar(v, None, [], riesgo, noticias, 1.0, memoria or {})["dir"]
    mala = {"contra_neutral": -0.001}
    assert mirar(voto(), memoria=mala) == 0
    assert mirar(voto(), None) == 0
    assert mirar(voto(), RANGO | {"inicio": AHORA.isoformat()}) == 0
    assert mirar(voto(), RANGO | {"p95": -0.01}) == 0
    assert mirar(voto(p_sube_2h=0.3)) == 0
    assert mirar(voto(dir=0, plazo="esperar")) == 0
    largo = voto(plazo="a 5 días")
    assert mirar(largo, None, memoria=mala) == 1
    assert mirar(largo, noticias=-1) == 0
    assert mirar(largo, noticias=np.nan) == 0
    largo["alternativas"]["a 5 días"]["neto_pb"] = 0
    assert mirar(largo) == 0


def test_balance_incluye_ganancias_perdidas_y_frenos_como_cero():
    v = pd.DataFrame({"dir": [1, 1, 1, 1, 0], "R": [-0.01, 0.02, 0.0, np.nan, 0.2], "costo": 0.001,
                      "revision": [{"version": rd.VERSION, "dir": d} for d in (0, 0, 1, 0, 0)]})
    b = rd.balance(v)
    assert b["comparables"] == 3 and b["frenadas"] == 2
    assert b["ganancias_omitidas"] == b["perdidas_evitadas"] == 1
    assert b["original_pb"] == pytest.approx(70 / 3)
    assert b["revisado_pb"] == pytest.approx(-10 / 3)
    assert errores.diagnosticar(v.assign(r=v.R))["n"] == 3


def test_vencimiento_deduplicacion_y_sellos_sin_zona():
    v = [voto(hecho_en="2026-12-17T15:35:00"), voto(hecho_en=T.isoformat()), voto(), voto(dir=-1)]
    x = panel()
    sin = cv.calificar(v, x, AHORA)
    assert sin.dir.tolist() == [1] and sin.R.isna().all() and sin.R2.isna().all()
    al_fin = cv.calificar(v, x, x["fin_2 h"].iloc[0])
    assert al_fin.R.tolist() == [0.01] and al_fin["R_a 5 días"].isna().all()
    assert cv.hasta(x, T).empty
    cambiado = x.copy()
    cambiado["R_2 h"] *= -1
    pd.testing.assert_frame_equal(cv.hasta(x, AHORA), cv.hasta(cambiado, AHORA))


def test_senales_archivadas_no_rescatan_futuros_ni_descartan_planos():
    a = {"2 h": {"senal": -0.5}, "a 5 días": {"senal": 1}}
    v = pd.DataFrame({"dir": [0, 0, 1, 0], "alternativas": [a, a, a, None], "costo": 0.001,
                      "fecha": ["2026-12-14", "2026-12-14", "2026-12-15", "2026-12-15"]})
    for k in cb.PLAZOS:
        v[f"R_{k}"] = np.nan
    v["R_2 h"] = [-0.01, 0, 0.01, 0.5]
    assert rd.senales_vencidas(v) == {
        "2 h": {"n": 3, "esperas": 2, "sesiones": 2, "neto_pb": pytest.approx(-35)}}


def test_emision_usa_el_reloj_al_guardar(tmp_path, monkeypatch):
    fin = T + pd.Timedelta(minutes=45)
    sellos = iter([fin, fin + pd.Timedelta(seconds=1), AHORA - pd.Timedelta(seconds=1)])
    monkeypatch.setattr(av, "_ahora", lambda: next(sellos))
    destino = tmp_path / "votos.jsonl"
    assert av.anotar([voto()] * 3, destino) == [voto(hecho_en=fin.isoformat())]
    assert av._leer(destino) == [voto(hecho_en=fin.isoformat())]


def test_laboratorios_comparan_la_misma_fila_y_todos_los_pronosticos():
    x = pd.DataFrame({"fecha": pd.Timestamp("2024-08-02"), "activo": "SPY",
                      "neto": [0.5, 0, -1], "R_2 h": [0.0, 0.1, np.nan]}, index=[2, 7, 8])
    y = x.loc[[8, 7]].assign(neto=[-1, -0.2])
    assert lab59.diferencia_pareada(x, y).tolist() == pytest.approx([0.1])
    with pytest.raises(ValueError):
        lab59.diferencia_pareada(x, y.assign(activo="QQQ"))
    base, delta = lab60.brier_por_sesion(x, x.assign(p_sube_2h=[0.1, 0.9, 0.9], dir=0))
    assert base == 0.5 and delta.tolist() == pytest.approx([0.24])


def test_rango_invertido_costo_invalido_o_ventana_excluida_no_entran(monkeypatch):
    t = pd.DataFrame({"p95": [-0.02, 0.01, 0.01, 0.01], "p05": -0.01, "valido": [True, True, False, True],
                      "costo": [0.001, -0.01, 0.001, 0.001], "fecha": "2026-12-17", "r": 0.0})
    monkeypatch.setattr(integral, "ventaja", lambda *_: pd.Series(0.02, index=t.index))
    res = integral.decidir(t, t, pd.Series(0.0, index=t.index))
    assert res.dir.tolist() == [0, 0, 0, 1]


@pytest.mark.parametrize("con_jurado", [True, False])
def test_ciclo_completo_sin_red_y_sin_duplicados(tmp_path, monkeypatch, con_jurado):
    pesos3 = tmp_path / "jurado.json"
    monkeypatch.setitem(cv.VERSIONES, cb.VERSION3, pesos3)
    if con_jurado:
        c3 = cb.Cerebro(version=cb.VERSION3, semilla=123)
        pesos3.write_text(json.dumps(c3.a_dict() | {"hasta": "2024-12-31"}), encoding="utf-8")
        assert cv.inicial(cb.VERSION3)[0].semilla == 123
    b = barras(7)
    dias = pd.bdate_range(end=T.date(), periods=7)
    b["timestamp"] = [d.tz_localize(T.tz) + pd.Timedelta(hours=9, minutes=30 + i * 15)
                      for d in dias for i in range(26)]
    b = b.loc[b.timestamp <= T]
    monkeypatch.setattr(cv.intradia_vivo, "descargar", lambda: b)
    monkeypatch.setattr(eventos_vivo, "seccion", lambda *_: "Eventos de prueba")
    monkeypatch.setattr(eventos_vivo, "DECISIONES", tmp_path / "eventos.jsonl")
    monkeypatch.setattr(av.calendario, "proximas", set)
    monkeypatch.setattr(cv, "_ahora", lambda: AHORA)
    monkeypatch.setattr(av, "_ahora", lambda: AHORA)
    monkeypatch.setattr(cv.intradia_vivo, "DIARIO", tmp_path / "diario.jsonl")
    for campo in ("VOTOS", "DECISIONES", "RESUMEN", "RASGOS_NOTICIAS"):
        monkeypatch.setattr(cv, campo, tmp_path / campo)
    monkeypatch.setattr(sys, "argv", ["cerebro_vivo", "--registrar"])
    cv.main()
    cv.main()
    votos = av._leer(cv.DECISIONES)
    esperados = [cb.VERSION, cb.VERSION2] + ([cb.VERSION3] if con_jurado else [])
    assert [v["autor"] for v in votos] == esperados
    assert set(votos[1]["alternativas"]) == set(cb.PLAZOS)
    assert all(v["revision"]["version"] == rd.VERSION for v in votos[1:])
    resumen = cv.RESUMEN.read_text(encoding="utf-8")
    assert "Revisión en sombra" in resumen
    assert "Eventos de prueba" in resumen
    if con_jurado:
        assert "Tendencia comparada a dos horas" in resumen
        assert votos[2]["contraste_2h"]["sesiones"] == 0
        assert votos[2]["contraste_2h"]["dir"] == 0
    assert ("Jurado de rasgos" if con_jurado else "Pendiente de calibración") in resumen
    c, origen = cv.inicial(cb.VERSION2)
    x = panel()
    fin = x["fin_2 h"].iloc[0]
    texto = cv.informe(cv.calificar(votos, x, fin), c, origen, fin)
    assert "Brier medio por sesión" in texto
