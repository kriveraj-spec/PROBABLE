"""Controles de causalidad, comparación y ejecución de la lectura de tendencia."""

from copy import deepcopy

import numpy as np
import pandas as pd
import pytest

from herramientas import contraste_cerebro as cc
from probable import cerebro_integrado as cb
from probable import intradia
from probable import tendencia_comparada as tc

INICIO = pd.Timestamp("2026-12-21 10:00", tz=intradia.ZONA)
CIERRE = INICIO + intradia.VELA
SELLO = CIERRE + pd.Timedelta(minutes=20)
FIN = CIERRE + intradia.HORIZONTE
ALZA = dict.fromkeys(tc.RASGOS, 1.0)
CEREBROS = {"v1": 0.75, "v2": 0.51, "v3": 0.50}


def voto(autor=cb.VERSION3, **cambios):
    return {"autor": autor, "dir": 0, "plazo": "esperar", "activo": "SPY", "inicio": INICIO.isoformat(),
            "hecho_en": SELLO.isoformat(), "p_sube_2h": 0.6, "costo": 0.0002,
            "revision": {"opiniones_2h": {}, "noticias": 0.0, "riesgo_2h_disponible": True}} | cambios


def registrar(v=None, pares=None, historia=None):
    v = voto() if v is None else v
    pares = [voto(cb.VERSION), voto(cb.VERSION2)] if pares is None else pares
    x = pd.DataFrame([ALZA | {"inicio": INICIO, "activo": "SPY", "close": 100.0}])
    cc.agregar([v], pares, x, historia or [], 2)
    return v


def barras():
    # El precio subió antes de conocerse la predicción y bajó después.
    return pd.DataFrame({"symbol": "SPY", "timestamp": pd.date_range(CIERRE, periods=8, freq="15min"),
                         "open": [100.0, 101.0, 110.0, 108.0, 107.0, 105.0, 103.0, 102.0],
                         "close": 101.0})


def test_historia_no_usa_el_dia_actual_otra_serie_o_futuro_y_respeta_espera():
    originales = [voto(cb.VERSION), voto(cb.VERSION2)]
    copia = deepcopy(originales)
    otras = [{"activo": "QQQ", "fecha": "2026-12-18"}, {"activo": "SPY", "fecha": "2026-12-22"},
             {"activo": "SPY", "fecha": "2026-12-21"}]
    v = registrar(pares=originales, historia=otras)
    q = v.pop("contraste_2h")
    assert originales == copia and v == voto()
    assert q["sesiones"] == q["dir"] == 0 and q["regimen"] == 1
    assert q["p"] == pytest.approx(0.525)
    assert sum(q["pesos"][k] for k in CEREBROS) == pytest.approx(q["pesos"]["base"])


@pytest.mark.parametrize("cambio", [{"activo": "QQQ"}, {"p_sube_2h": True}, {"p_sube_2h": np.inf},
                                     {"hecho_en": "2026-12-21 10:17"}, {"hecho_en": INICIO.isoformat()},
                                     {"hecho_en": (SELLO + pd.Timedelta(seconds=1)).isoformat()}])
def test_no_rellena_un_par_ausente_tardio_o_invalido(cambio):
    q = registrar(pares=[voto(cb.VERSION, **cambio), voto(cb.VERSION2)])["contraste_2h"]
    assert q["dir"] == 0 and "p" not in q


def test_descarta_duplicados_y_resultados_futuros():
    v = registrar()
    b = barras()
    assert not cc.vencidas([v], b, FIN - pd.Timedelta(seconds=1))
    assert not cc.vencidas([v, v], b, FIN)
    assert not cc.vencidas([v], b.drop(3), FIN)
    assert not cc.vencidas([v], pd.concat([b, b.iloc[:1]]), FIN)
    pares = [voto(cb.VERSION), voto(cb.VERSION), voto(cb.VERSION2)]
    assert "p" not in registrar(pares=pares)["contraste_2h"]


def test_retorno_ejecutable_arranca_despues_del_sello_con_precio_original_archivado():
    v = registrar()
    b = barras()
    h = cc.vencidas([v], b, FIN)
    assert h[0]["r"] == pytest.approx(0.01)
    assert h[0]["ejecutable"] == pytest.approx(101 / 110 - 1)
    v["hecho_en"] = (CIERRE + 2 * intradia.VELA).isoformat()
    assert cc.vencidas([v], b, FIN)[0]["ejecutable"] == pytest.approx(101 / 108 - 1)
    assert "vencida" in cc.informe([v], h, FIN)
    assert "Brier por sesión" in cc.informe([v], h, FIN)


def test_peso_por_sesion_y_retorno_plano_cuesta():
    inicial = tc.predecir(ALZA, CEREBROS, [], 0.001, True, [])
    x = inicial | {"r": 0.1, "fecha": "2026-10-01", "ejecutable": 0.0, "costo": 0.001, "dir": 1}
    y = x | {"r": 0.0, "fecha": "2026-10-02", "dir": 0}
    a = tc.predecir(ALZA, CEREBROS, [x, y], 0.001, True, [])
    b = tc.predecir(ALZA, CEREBROS, [x] * 8 + [y], 0.001, True, [])
    assert a["base"] == b["base"] == 0.5
    assert a["p"] == pytest.approx(b["p"])
    r = tc.resumen([x, y])
    assert r["neto_pb"]["integrada"] == pytest.approx(-5)
    assert r["neto_pb"]["doble"] == pytest.approx(-10)
    assert r["perdidas_evitadas"] == 1 and r["entradas"] == 1


def test_el_volumen_o_la_tendencia_diaria_pueden_invalidar_una_ruptura():
    assert tc.regimen(ALZA) == 1
    assert tc.regimen(dict.fromkeys(tc.RASGOS, -1)) == -1
    for k in tc.RASGOS:
        assert tc.regimen(ALZA | {k: -1}) == 0
        assert tc.regimen(ALZA | {k: np.nan}) == 0


def test_rango_noticias_y_pares_frenan_sin_alterar_probabilidad():
    v = voto()
    v["revision"].update(noticias=-2.0, opiniones_2h={"chartista": -1}, riesgo_2h_disponible=False)
    q = registrar(v)["contraste_2h"]
    assert q["p"] == registrar()["contraste_2h"]["p"]
    assert q["dir"] == 0
    assert all(any(m in s for s in q["frenos"]) for m in ("Noticias", "discrepan", "rango"))


def test_calibracion_a_misma_banda_pondera_dias_no_filas_y_acepta_extremos():
    filas = [{"fecha": "2026-12-10", "p": 1.0, "r": 0.1}] * 8
    filas.extend([{"fecha": "2026-12-11", "p": 0.6, "r": 0.0},
                  {"fecha": "2026-12-11", "p": 0.0, "r": -0.1}])
    lin = cc.calibracion(filas)
    assert "| ≥60 % | 2 | 9 | 80.0% | 50.0% |" in lin
    assert "| <40 % | 1 | 1 | 0.0% | 0.0% |" in lin
