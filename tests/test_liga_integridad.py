"""Contratos de LAB-42 con velas y votos sintéticos, sin red ni diarios de cuentas."""

from copy import deepcopy

import pandas as pd
import pytest

from herramientas import liga_direccion as liga

INICIO = "2026-12-17T10:00:00-05:00"  # decisión de las 10:15 NY
AUTO = "autoaprendiz-v1"


def _vela(**cambios):
    return {"activo": "SPY", "inicio": INICIO, "p05": -0.02, "p95": 0.02,
            "cierre": 100.0, "costo": 0.0002, "resultado": {"r": 0.01}} | cambios


def _voto(**cambios):
    return {"autor": AUTO, "activo": "SPY", "inicio": INICIO, "dir": 1, "p": 0.8,
            "hecho_en": "2026-12-17T15:45:00Z"} | cambios


def _auto(votos, diario=None):
    res = liga.autoaprendiz([_vela()] if diario is None else diario, votos)
    return next((r for autor, r in res.items() if autor.startswith(AUTO + " ")), {"apuestas": 0})


def test_un_solo_registro_determina_direccion_y_brier():
    votos = [_voto(), _voto(inicio="2026-12-17T15:00Z", dir=-1, p=0.1),
             _voto(hecho_en="2026-12-17T15:45:00.001Z", dir=-1, p=0.02)]
    copia = deepcopy(votos)
    r = _auto(votos)
    assert r["apuestas"] == r["tardias"] == 1
    assert r["acierto_%"] == 100
    assert r["brier"] == pytest.approx(0.04)
    assert votos == copia


def test_llegar_tarde_no_puede_aportar_una_probabilidad_ausente():
    voto = _voto()
    voto.pop("p")
    r = _auto([voto, _voto(hecho_en="2026-12-17T15:45:01Z")])
    assert r["apuestas"] == 1 and "brier" not in r


def test_externo_puede_anticiparse_y_no_corregir_una_abstencion():
    inicio = "2026-12-17T10:45:00-05:00"
    t = liga.tabla([_vela(inicio=inicio)])
    temprano = _voto(autor="claude", inicio=inicio, hecho_en="2026-12-17T10:40:00-05:00")
    assert liga.externas(t, [temprano], "claude")[0].iloc[0] == 1
    paso = temprano | {"dir": 0}
    assert liga.externas(t, [paso, temprano], "claude")[0].iloc[0] == 0
    assert liga.externas(t, [temprano | {"autor": "codex"}], "codex")[0].iloc[0] == 0


@pytest.mark.parametrize("cambio", [
    {"hecho_en": "2026-12-17T15:14:59Z"}, {"hecho_en": "2026-12-17T10:30"},
    {"hecho_en": "NaT"}, {"hecho_en": None}, {"inicio": "incorrecto"},
    {"dir": True}, {"dir": 2}, {"p": True}, {"p": -0.1}, {"p": float("nan")},
    {"p": float("inf")}, {"p": 1.01}, {"p": "0.8"}, {"franja": 5},
])
def test_automatico_no_puede_adelantarse_ni_usar_datos_invalidos(cambio):
    r = _auto([_voto(**cambio)])
    assert r["apuestas"] == 0 and "brier" not in r


@pytest.mark.parametrize("cambio", [
    {"excluido": "incompleto"}, {"sintetica": True}, {"fecha": "2026-12-16"},
    {"bloqueado_desde": "2026-12-17T11:00:00-05:00"}, {"cierre": 0},
    {"costo": -1}, {"costo": float("inf")}, {"resultado": {"r": float("inf")}},
    {"resultado": {"r": -1}}, {"resultado": {"r": True}}, {"resultado": {"r": "n/a"}},
    {"resultado": None, "resultado_original": {"r": 0.4}},
])
def test_etiqueta_invalida_no_puntua_ni_alimenta_el_brier(cambio):
    r = _auto([_voto()], [_vela(**cambio)])
    assert r["apuestas"] == 0 and "brier" not in r


def test_duplicar_una_vela_no_duplica_la_evidencia_ni_rompe_otros_activos():
    d = [_vela(), _vela(inicio="2026-12-17T15:00:00Z"), _vela(activo="GLD")]
    res = _auto([_voto(), _voto(activo="GLD")], d)
    assert res["apuestas"] == 1 and res["brier"] == pytest.approx(0.04)


def test_calendario_fecha_reducida_y_rejilla_exacta():
    horas = ["2026-12-24T10:45:00-05:00", "2026-12-24T11:45:00-05:00",
             "2026-12-25T09:45:00-05:00", "2026-12-17T09:45:01-05:00",
             "2026-12-17T09:45", "2026-12-19T09:45:00-05:00"]
    t = liga.tabla([_vela(inicio=h) for h in horas])
    assert liga.calificar(t, liga.deriva(t))["apuestas"] == 1


def test_retorno_cero_conserva_costos_y_la_misma_etiqueta_para_brier():
    r = _auto([_voto()], [_vela(resultado={"r": 0.0})])
    assert r["neto_pb"] == pytest.approx(-2)
    assert r["brier"] == pytest.approx(0.64)


def test_candidato_exige_dos_medias_diarias_positivas_aun_con_p_pequena(monkeypatch):
    monkeypatch.setattr(liga, "bootstrap", lambda x, semilla: {"p": 0.001})
    # Un día con muchas apuestas oculta 39 sesiones adversas en la media por voto.
    dias = [0] * 400 + list(range(1, 40))
    t = pd.DataFrame({"fecha": dias, "r": [-0.01 if i == 0 else 0.002 for i in dias],
                      "costo": 0.0002, "valido": True})
    d = pd.Series(-1.0, index=t.index)
    r = liga.calificar(t, d)
    assert r["neto_pb"] > 0 and r["sobre_deriva_pb"] > 0 and not r["candidato"]
    t["r"] = -0.0001
    assert not liga.calificar(t, d)["candidato"]  # supera la deriva sin cubrir los costos
    t["r"] = 0.01
    assert not liga.calificar(t, -d)["candidato"]  # cubre costos, empata a la deriva
    t["r"] = -0.01
    assert liga.calificar(t, d)["candidato"]
