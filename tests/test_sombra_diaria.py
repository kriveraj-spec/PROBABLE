"""Precios sintéticos, con fin de semana, cierre anticipado y Navidad."""

from copy import deepcopy

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal
import pytest

from probable import cuenta
from probable import sombra_diaria as sombra


def muestra():
    fechas = pd.bdate_range("2026-12-11", "2026-12-31").drop(pd.Timestamp("2026-12-25"))
    precios = np.array([1, 100, 102, 101, 99, 103, 105, 105, 105, 107, 97, 80, 86, 92], float)
    cierres = pd.DataFrame({"SPY": precios, "QQQ": 200 - precios}, index=fechas)
    diario = [
        {
            "fecha": str(f.date()),
            "activo": a,
            "h": h,
            "tamano": 0.6,
            "p_sube": 0.52,
            "resultado": {"r": -0.99},
        }
        for f in fechas
        for a in cierres
        for h in (1, 2, 5)
    ]
    return diario, cierres


def test_cada_serie_aprende_sin_solape_y_valora_todos_los_vencimientos():
    diario, cierres = muestra()
    original, c = deepcopy(diario), cierres.copy()
    filas = sombra.reproducir(diario, cierres)
    assert filas == sombra.reproducir(diario[::-1], cierres)
    assert diario == original
    pd.testing.assert_frame_equal(cierres, c)
    assert filas[0]["fecha"] == "2026-12-14"
    for activo in cierres:
        precios = cierres[activo].iloc[1:].to_numpy()
        for h in (1, 2, 5):
            serie = [p for p in filas if p["activo"] == activo and p["h"] == h]
            assert len(serie) == len(precios)
            for i, fila in enumerate(serie):
                pred = fila["prediccion"]
                if i < h:
                    assert pred is None and fila["tamano"] == 0.6
                else:
                    assert pred["contexto"] == np.sign(precios[i] - precios[i - h])
                    assert pred["n"] == i // h - 1
                    assert pred["referencia"] == 0.52 and pred["costo"] == 2 * cuenta.COSTO
                    assert fila["tamano"] == (0 if pred["dir"] == -1 else 0.6)
                if i + h < len(precios):
                    assert fila["retorno"] == pytest.approx(precios[i + h] / precios[i] - 1)
                    assert fila["aprende"] == (i >= h and i % h == 0)
                else:
                    assert fila["retorno"] is None and not fila["aprende"]


def test_cambiar_futuro_y_resultados_guardados_no_altera_decisiones():
    diario, cierres = muestra()
    base = sombra.reproducir(diario, cierres)
    for p in diario:
        p.pop("resultado")
    assert base == sombra.reproducir(diario, cierres)
    cierres.iloc[0] = np.nan  # Fuera de la muestra
    cierres.loc["2026-12-28":, "SPY"] *= 2
    otra = sombra.reproducir(diario, cierres)
    assert any(a["retorno"] != b["retorno"] for a, b in zip(base, otra, strict=True))
    for a, b in zip(base, otra, strict=True):
        if a["fecha"] < "2026-12-28" or a["activo"] == "QQQ":
            assert a["prediccion"] == b["prediccion"] and a["tamano"] == b["tamano"]


def test_aprende_al_vencer_aunque_no_haya_pronostico_ese_dia():
    diario, cierres = muestra()
    fechas = {"2026-12-16", "2026-12-17", "2026-12-21"}
    d = [p for p in diario if p["activo"] == "SPY" and p["h"] == 2 and p["fecha"] in fechas]
    filas = sombra.reproducir(d, cierres)
    assert [p["prediccion"]["n"] for p in filas] == [0, 0, 1]
    assert [p["aprende"] for p in filas] == [True, False, True]
    assert all(p["prediccion"]["dir"] == 0 and p["tamano"] == 0.6 for p in filas)


def test_alternancia_artificial_activa_el_veto_y_cambia_la_cuenta():
    dias = mcal.get_calendar("NYSE").valid_days("2026-12-14", "2027-06-30", tz=None)
    precios = np.where(np.arange(len(dias)) % 4 < 2, 100.0, 98.0)
    cierres = pd.DataFrame({"SPY": precios}, index=dias)
    diario = [
        {"fecha": str(d.date()), "activo": "SPY", "h": 2, "tamano": 0.6, "p_sube": 0.5}
        for d in dias
    ]
    filas = sombra.reproducir(diario, cierres)
    assert {p["prediccion"]["dir"] for p in filas[2:]} == {-1, 0, 1}
    for p in filas[2:]:
        assert p["tamano"] == (0 if p["prediccion"]["dir"] == -1 else 0.6)
    cuentas = sombra.comparar(cierres, filas, h=2)
    assert cuentas["sombra"]["exposicion_media"] < cuentas["base"]["exposicion_media"]
    assert cuentas["sombra"]["costos"] > cuentas["base"]["costos"]


def test_cuenta_ejecuta_al_cierre_siguiente_con_costes_y_sin_inventar_senales():
    fechas = pd.bdate_range("2026-12-14", periods=3)
    cierres = pd.DataFrame({"SPY": [100, 50, 100]}, index=fechas)
    fila = {"fecha": "2026-12-14", "activo": "SPY", "h": 2, "tamano_base": 0.5, "tamano": 0}
    comparacion = sombra.comparar(cierres, [fila], 2)
    costo = cuenta.CAPITAL * 0.5 * cuenta.COSTO
    assert comparacion["base"]["costos"] == pytest.approx(costo)
    assert comparacion["base"]["valor_final"] == pytest.approx(cuenta.CAPITAL * 1.5 - costo)
    assert comparacion["sombra"]["valor_final"] == cuenta.CAPITAL
    assert comparacion["sombra"]["exposicion_media"] == 0
    assert sombra.comparar(cierres, [fila], 5) == {}
    with pytest.raises(ValueError):
        sombra.comparar(cierres, [fila], 1)
    with pytest.raises(ValueError):
        sombra.comparar(cierres, [dict(fila, tamano=1)], 2)
    with pytest.raises(ValueError):
        sombra.comparar(cierres, [fila, fila], 2)


@pytest.mark.parametrize("error", ["duplicado", "precio", "hueco", "domingo", "orden"])
def test_panel_invalido_bloquea_aprendizaje_y_simulacion(error):
    diario, c = muestra()
    filas = sombra.reproducir(diario, c)
    if error == "duplicado":
        c = pd.concat([c, c.iloc[-1:]])
    elif error == "precio":
        c.loc["2026-12-18", "SPY"] = np.nan
    elif error == "hueco":
        c = c.drop(pd.Timestamp("2026-12-18"))
    elif error == "domingo":
        c.loc[pd.Timestamp("2026-12-20")] = 1
        c = c.sort_index()
    else:
        c = c.iloc[::-1]
    with pytest.raises(ValueError):
        sombra.reproducir(diario, c)
    with pytest.raises(ValueError):
        sombra.comparar(c, filas)


def test_rechaza_decisiones_duplicadas_o_imposibles():
    diario, c = muestra()
    assert sombra.reproducir([], c) == []
    with pytest.raises(ValueError):
        sombra.reproducir([diario[-1], diario[-1]], c)
    for campo, valor in [("tamano", -1), ("p_sube", np.nan), ("h", True), ("activo", "XYZ")]:
        with pytest.raises(ValueError):
            sombra.reproducir([{**diario[-1], campo: valor}], c)
