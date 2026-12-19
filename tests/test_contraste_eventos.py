"""Eventos y barras ficticios para contrastar la fuerza archivada en su horizonte nativo."""

from copy import deepcopy
from statistics import fmean

import pandas as pd
import pytest

from herramientas import contraste_eventos as ce
from probable import intradia


def ny(dia, hora):
    return pd.Timestamp(f"2026-12-{dia} {hora}", tz=intradia.ZONA)


CORTE = ny(24, "13:00")


def fed(fuerza=0.5):
    return {"tipo": "fed", "activo": "SPY", "activos": list(ce.INDICES), "dir": 1,
            "entrada": "2026-12-15", "salida": "2026-12-16", "hecho_en": ny(15, "13:50").isoformat(),
            "limite": ny(15, "14:00").isoformat(), "fuerza_control": 1.0, "fuerza": fuerza}


def subasta(dia=17, fuerza=0.25):
    return {"tipo": "subasta", "activo": "TLT", "activos": ["TLT"], "dir": -1,
            "entrada": f"2026-12-{dia}", "salida": f"2026-12-{dia + 7}",
            "hecho_en": ny(dia, "15:00").isoformat(), "limite": ny(dia, "16:00").tz_convert("UTC").isoformat(),
            "fuerza_control": 1.0, "fuerza": fuerza}


def barra(activo, dia, apertura, precio):
    return {"symbol": activo, "timestamp": ny(dia, apertura).tz_convert("UTC"), "close": precio}


def barras():
    filas = []
    for i, a in enumerate(ce.INDICES):
        filas += [barra(a, 15, "13:45", 100), barra(a, 16, "13:30", 101 + i),
                  barra(a, 15, "14:00", 17), barra(a, 16, "13:45", 19)]
    return pd.DataFrame(filas + [barra("TLT", 10, "15:45", 100), barra("TLT", 17, "15:45", 99),
                                 barra("TLT", 24, "12:45", 100), barra("TLT", 24, "15:45", 500)])


def test_fed_cesta_equiponderada_y_ventanas_exactas_sin_mutaciones():
    r, b = [fed()], barras()
    copia, original = deepcopy(r), b.copy()
    x = ce.evaluar(r, b, ny(16, "13:45"))
    esperado = 250 - 1e4 * fmean(intradia.costo_ida_vuelta(a) for a in ce.INDICES)
    assert x["fed"]["control_pb"] == pytest.approx(esperado)
    assert x["fed"]["filtro_pb"] == pytest.approx(esperado / 2)
    assert x["total"]["diferencia_igual_exposicion_pb"] == pytest.approx(0)
    assert x["subasta"]["pares"] == 0
    assert r == copia
    pd.testing.assert_frame_equal(b, original)


def test_subasta_corta_hasta_media_sesion_y_diferencia_a_igual_exposicion():
    r = [subasta(10, 0.75), subasta(17, 0.25)]
    x = ce.evaluar(r, barras(), CORTE)
    costo = intradia.costo_ida_vuelta("TLT")
    uno, dos = 1e4 * (0.01 - costo), 1e4 * (1 - 100 / 99 - costo)
    control = (uno + dos) / 2
    filtro = (0.75 * uno + 0.25 * dos) / 2
    s = x["subasta"]
    assert s["pares"] == 2
    assert s["control_pb"] == pytest.approx(control)
    assert s["filtro_pb"] == pytest.approx(filtro)
    assert s["diferencia_igual_exposicion_pb"] == pytest.approx(filtro / 0.5 - control)
    assert x["total"] == s


def test_fuerza_ausente_no_es_esperar_ni_sesga_los_pares():
    r = [fed(None), subasta(10, 0)]
    x = ce.evaluar(r, barras(), CORTE)
    assert x["total"]["vencidos_con_precios"] == 2
    assert x["total"]["pares"] == 1
    assert x["fed"]["todos_pb"] is not None and x["fed"]["control_pb"] is None
    assert x["total"]["control_pb"] == x["subasta"]["todos_pb"]
    assert x["total"]["filtro_pb"] == 0
    assert x["total"]["diferencia_igual_exposicion_pb"] is None
    texto = ce.informe(r, barras(), CORTE)
    assert "Sin fuerza estimada en 1" in texto and "igual exposición" in texto


@pytest.mark.parametrize("fallo", ["ausente", "duplicada", "sintetica", "cero", "sin_zona", "infinito"])
def test_una_sola_barra_ambigua_invalida_el_evento_completo(fallo):
    b = barras()
    if fallo == "ausente":
        b = b.drop(0)
    elif fallo == "duplicada":
        b = pd.concat([b, b.iloc[[0]]], ignore_index=True)
    elif fallo == "sintetica":
        b["sintetica"] = False
        b.loc[0, "sintetica"] = True
    elif fallo == "sin_zona":
        b["timestamp"] = b.timestamp.dt.tz_localize(None)
    else:
        b["close"] = b.close.astype(float)
        b.loc[0, "close"] = 0 if fallo == "cero" else float("inf")
    x = ce.evaluar([fed()], b, CORTE)
    assert x["sin_precios"] == 1 and x["total"]["todos_pb"] is None


@pytest.mark.parametrize("cambio", [
    {"hecho_en": "2026-12-15T14:00:01-05:00"}, {"hecho_en": "2026-12-15T13:50:00"},
    {"hecho_en": "2026-12-14T13:50:00-05:00"}, {"hecho_en": "inválido"},
    {"limite": "2026-12-15T15:00:00-05:00"}, {"dir": True}, {"dir": -1}, {"fuerza": True},
    {"fuerza": -0.1}, {"fuerza": 1.1}, {"fuerza": float("nan")}, {"fuerza_control": 0.5},
    {"activos": ["SPY", "QQQ"]}, {"salida": "2026-12-17"}, {"simulado": True},
])
def test_descarta_sellos_ambiguos_y_eventos_incompatibles(cambio):
    x = ce.evaluar([fed() | cambio], barras(), CORTE)
    assert x["descartados"] == 1 and x["total"]["pares"] == 0


def test_descarta_duplicados_y_no_rescata_vencimientos_futuros():
    x = ce.evaluar([fed(), fed(1), subasta()], barras(), CORTE - pd.Timedelta(seconds=1))
    assert x["descartados"] == 2 and x["pendientes"] == 1
    assert x["total"]["pares"] == 0 and x["sin_precios"] == 0
    assert ce.evaluar([fed()], barras(), ny(15, "12:00"))["descartados"] == 1
    assert ce.evaluar([subasta() | {"salida": "2026-12-23"}], barras(), CORTE)["descartados"] == 1
    assert "Aún no hay" in ce.informe([], pd.DataFrame(), CORTE)
    with pytest.raises(ValueError):
        ce.evaluar([], pd.DataFrame(), CORTE.tz_localize(None))
