"""La liga aprende solo de filas publicadas, con velas y apuestas sintéticas."""

import json

import numpy as np
import pandas as pd
import pytest

from herramientas import intradia_vivo
from herramientas import liga_direccion as liga
from probable import intradia
from probable import sombra_intradia as s

LUNES = "2026-12-14"
MARTES = "2026-12-15"


def _hora(hora, dia=LUNES):
    return pd.Timestamp(f"{dia} {hora}", tz=intradia.ZONA)


def _dia(dia=LUNES, activo="SPY"):
    apertura = _hora("09:30", dia)
    return [{"activo": activo, "fecha": dia, "inicio": (apertura + j * intradia.VELA).isoformat(),
             "cierre": 100 + 0.01 * j, "p05": -0.02, "p95": 0.02} for j in range(26)]


def _apuestas(d):
    return [s.proponer(d, [], _hora(f"{h}:25"))[0] for h in range(10, 15)]


def test_compatible_con_liga_y_sin_precios_ni_futuro():
    d = _dia()
    ahora = _hora("10:25").tz_convert("UTC")
    filas = s.proponer(d[:2], [], ahora)
    assert len(filas) == 1
    assert s.FRANJAS == liga.FRANJAS and s.TOLERANCIA == liga.TOLERANCIA and s.ENTRADA == liga.ENTRADA
    assert liga.externas(liga.tabla(d), filas, "codex")[1] == 0
    assert "cierre" not in json.dumps(filas)
    pred = filas[0]["prediccion"]
    assert filas[0]["franja"] == 1 and filas[0]["nota"] == pred["motivo"][:200]
    assert pred["contexto"] == 1 and pred["referencia"] == 0.5
    assert pred["costo"] == intradia.costo_ida_vuelta("SPY")
    d[1]["resultado"] = {"r": -0.95}
    d[2]["cierre"] = 1
    assert s.proponer(d + [d[2]], [], ahora) == filas
    assert s.proponer(d, json.loads(json.dumps(filas)), ahora) == []


def test_diario_generado_por_el_ciclo_incluye_la_apertura_y_la_vigencia():
    velas = _dia("2026-12-11") + _dia()
    barras = pd.DataFrame([{"symbol": p["activo"], "timestamp": p["inicio"], "close": p["cierre"]}
                           for p in velas])
    vix = pd.Series(20.0, index=pd.to_datetime(["2026-12-11", LUNES]))
    cal = {"SPY": {"z": np.linspace(-2, 2, 100), "perfil": pd.Series([0] + [1 / 25] * 25),
                   "escala": intradia_vivo.ESCALA_SESION}}
    diario = intradia_vivo.actualizar([], barras, vix, cal)
    assert len(diario) == 18 and pd.Timestamp(diario[0]["inicio"]) == _hora("09:30")
    apuestas = _apuestas(diario)
    res = s.calificar(diario, apuestas, _hora("10:00", MARTES))
    assert [p["fuente"] for p in res] == ["cierres"] * 3 + ["diario"] * 2
    diario[17]["resultado"]["brier_caida"] = 0.123
    assert s.calificar(diario, apuestas[-1:], _hora("10:00", MARTES)) == []
    diario[1]["bloqueado_desde"] = _hora("10:15").isoformat()
    assert s.proponer(diario, [], _hora("10:25")) == apuestas[:1]
    assert s.calificar(diario, apuestas[:1], _hora("10:00", MARTES)) == []


@pytest.mark.parametrize("hora, dia, permite", [
    ("09:59:59", LUNES, False), ("10:00", LUNES, True), ("10:30", LUNES, True),
    ("10:30:01", LUNES, False), ("10:00", "2026-12-11", False),
    ("10:00", "2026-12-19", False), ("10:00", "2026-12-25", False),
    ("11:00", "2026-12-24", True), ("12:00", "2026-12-24", False),
    ("14:05", "2027-03-15", True),
])
def test_calendario_nyse(hora, dia, permite):
    assert bool(s.proponer(_dia(dia), [], _hora(hora, dia).tz_convert("UTC"))) == permite


def test_zonas_y_duplicados_se_rechazan():
    d = _dia()
    x = _apuestas(d)[0]
    with pytest.raises(ValueError, match="zona"):
        s.proponer(d, [], pd.Timestamp(f"{LUNES} 10:00"))
    with pytest.raises(ValueError, match="zona"):
        s.proponer([dict(d[0], inicio=f"{LUNES} 09:30")], [], _hora("10:00"))
    with pytest.raises(ValueError, match="duplicada"):
        s.proponer(d + [dict(d[1], inicio="2026-12-14T14:45:00Z")], [], _hora("10:00"))
    with pytest.raises(ValueError, match="duplicada"):
        s.calificar(d, [x, x], _hora("16:00"))


@pytest.mark.parametrize("defecto", [
    {"p05": None}, {"p95": -0.03}, {"cierre": 0}, {"cierre": float("nan")},
    {"costo": -1}, {"excluido": "error"}, {"sintetica": True}, {"fecha": MARTES},
])
def test_sin_contexto_valido_no_emite(defecto):
    d = _dia()
    d[1].update(defecto)
    assert s.proponer(d + _dia(activo="BTC/USD"), [], _hora("10:00")) == []


def test_sin_solapes_sin_mezclar_activos_ni_aprender_el_mismo_dia():
    d = _dia()
    apuestas = _apuestas(d)
    d[1]["resultado"] = {"r": -0.9}
    assert s.calificar(d, apuestas, _hora("11:59:59")) == []
    assert s.calificar(d, apuestas, _hora("12:00"))[0]["retorno"] == d[9]["cierre"] / d[1]["cierre"] - 1
    assert s.proponer(d, apuestas[:3], _hora("13:00"))[0]["prediccion"]["n"] == 0
    hoy = s.calificar(d, apuestas, _hora("16:00"))
    assert len(hoy) == 5 and not any(x["aprende"] for x in hoy)
    assert all(x["fuente"] == "cierres" and x["prediccion"]["dir"] == 0 for x in hoy)
    ahora = _hora("10:00", MARTES)
    assert [x["aprende"] for x in s.calificar(d, apuestas, ahora)] == [True, False, True, False, True]
    barras = d + _dia(MARTES) + _dia(MARTES, "GLD")
    propuestas = s.proponer(barras[::-1], json.loads(json.dumps(apuestas[::-1])), ahora)
    assert {p["activo"]: p["prediccion"]["n"] for p in propuestas} == {"SPY": 3, "GLD": 0}


def test_no_aprende_de_huecos_exclusiones_otras_versiones_o_fuera_de_plazo():
    d = _dia()
    x = _apuestas(d)[0]
    corte = _hora("10:00", MARTES)
    for cambio in ({"autor": "otro"}, {"prediccion": dict(x["prediccion"], version="otra")},
                   {"hecho_en": _hora("09:59").isoformat()}, {"hecho_en": _hora("10:31").isoformat()}):
        assert s.calificar(d, [dict(x, **cambio)], corte) == []
    assert s.calificar(d[:5] + d[6:], [x], corte) == []
    d[5]["excluido"] = "dato incompleto"
    assert s.calificar(d, [x], corte) == []


def test_diario_solo_al_dia_siguiente_sin_ocultar_series_parciales():
    d = _dia()
    apuestas = _apuestas(d)[-2:]
    corte = _hora("10:00", MARTES)
    for k in (13, 17):
        d[k]["resultado"] = {"r": 0.01, "dentro": True, "cayo": False, "brier_caida": 0.01}
    assert s.calificar(d[:18], apuestas, _hora("16:00")) == []
    res = s.calificar(d[:18], apuestas, corte)
    assert [(x["fuente"], x["aprende"]) for x in res] == [("diario", False), ("diario", True)]
    assert s.calificar(d[:19], apuestas, corte) == []
    assert s.calificar(d[:16] + d[17:18], apuestas, corte) == []
    d[13]["resultado_original"] = d[13].pop("resultado")
    d[17]["resultado"]["r"] = float("inf")
    assert s.calificar(d[:18], apuestas, corte) == []
