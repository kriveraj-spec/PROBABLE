from datetime import date

import pandas as pd
import pytest

from herramientas.impulso import FIN_DEMO, ficticias, leer
from probable.impulso import DESDE, PASO, calendario, informe, simular
from probable.laboratorio import costo_lado


@pytest.fixture(scope="module")
def base():
    return ficticias()


def ejecutar(b):
    return simular(b, "SPY", DESDE, FIN_DEMO)


def test_catalogo_y_reloj(base):
    d = ejecutar(base)
    assert d.estrategia.nunique() == 36
    assert d[d.estrategia.str.startswith("L2")].estrategia.nunique() == 16
    assert not d.duplicated(["sesion", "estrategia"]).any()
    assert (d.entrada_t - d.decision_t == PASO).all()
    assert set(d.decision_t.dt.tz_convert("America/New_York").dt.strftime("%H:%M")) == {"11:45"}
    assert set((d.salida_t - d.entrada_t) / PASO) == {4, 8}
    assert (d.loc[~d.operar, "r"] == 0).all()
    assert (d.loc[d.operar, "r_doble"] < d.loc[d.operar, "r"]).all()
    assert (d.groupby("sesion").size() == 36).all()


def control(base):
    b = base.copy()
    b[["open", "high", "low", "close"]] = [100.0, 101.0, 99.0, 100.0]
    b["volume"] = 100
    return b


def test_mecha_y_cierre(base):
    b = control(base)
    b.loc[20 * 26 + 8, ["open", "high", "low", "close", "volume"]] = [
        100.0,
        103.0,
        100.0,
        101.0,
        150,
    ]
    b.loc[21 * 26 + 8, ["open", "high", "low", "close", "volume"]] = [
        100.0,
        103.0,
        100.0,
        102.0,
        150,
    ]
    b.loc[22 * 26 + 8, ["open", "high", "low", "close", "volume"]] = [
        100.0,
        103.0,
        100.0,
        102.0,
        149,
    ]
    d = ejecutar(b)
    t = d.pivot(index="sesion", columns="estrategia", values="operar")
    assert t["L3_cierre_8_1h"].iloc[:3].tolist() == [False, True, True]
    assert t["L3_ambos_4_2h"].iloc[:3].tolist() == [False, True, False]
    assert t["L3_recuperacion_4_2h"].sum() == 0
    assert d.iloc[0].vol_rel == 1.5


def test_tendencia_fuerte_y_costos(base):
    b = control(base)
    for i in range(9):
        b.loc[20 * 26 + i, ["open", "high", "low", "close"]] = [100 + i, 101 + i, 99 + i, 101 + i]
    b.loc[20 * 26 + 10, "open"] = 110.0
    b.loc[20 * 26 + 14, "open"] = 111.0
    d = ejecutar(b)
    fila = d[d.estrategia == "L2_persistencia_8_1h"].iloc[0]
    c = costo_lado("SPY")
    assert fila.operar
    assert fila.r == pytest.approx(111 * (1 - c) / (110 * (1 + c)) - 1)
    assert not d[d.estrategia == "L2_persistencia_8_vol_1h"].operar.any()


def test_sin_futuro_y_orden(base):
    b = base.copy()
    corte = calendario(DESDE, FIN_DEMO)[50] + 9 * PASO
    b.loc[b.timestamp >= corte, ["open", "high", "low", "close"]] *= 1.8
    b.loc[b.timestamp > corte + 4 * PASO, "open"] *= 1.01
    # Cambiar solo barras de ejecución sin invalidar el resto de la formación.
    b.loc[b.timestamp > corte + 8 * PASO, "open"] = (
        base.loc[b.timestamp > corte + 8 * PASO, "open"] * 1.8
    )
    a = ejecutar(base)
    z = ejecutar(b.sample(frac=1, random_state=9))
    cols = ["operar", "vol_rel", "decision_t", "estrategia"]
    pd.testing.assert_frame_equal(
        a.loc[a.decision_t <= corte, cols], z.loc[z.decision_t <= corte, cols]
    )
    assert (
        a.loc[a.decision_t == corte, "referencia"] != z.loc[z.decision_t == corte, "referencia"]
    ).any()


@pytest.mark.parametrize(
    "error", ["hueco", "duplicada", "zona", "precio", "volumen", "simbolo", "fecha"]
)
def test_datos_invalidos(base, error):
    b = base.copy()
    if error == "hueco":
        b = b.drop(10)
    elif error == "duplicada":
        b = pd.concat([b, b.iloc[:1]])
    elif error == "zona":
        b["timestamp"] = b.timestamp.dt.tz_localize(None)
    elif error == "precio":
        b.loc[8, "high"] = 0
    elif error == "volumen":
        b.loc[8, "volume"] = 0
    elif error == "simbolo":
        b["symbol"] = "QQQ"
    else:
        b.loc[0, "timestamp"] = pd.Timestamp("2022-01-03T15:00Z")
    with pytest.raises((ValueError, TypeError)):
        ejecutar(b)


def test_control_igual_frecuencia_y_sin_senales(base):
    d = ejecutar(control(base))
    tabla = informe(d)
    assert tabla.operaciones.sum() == 0
    assert (tabla.estado == "sin operaciones").all()
    assert (tabla.neto_diario == 0).all()
    f = pd.DataFrame(
        {
            "activo": ["SPY"] * 3,
            "estrategia": ["ejemplo"] * 3,
            "operar": [True, False, False],
            "r": [0.06, 0, 0],
            "r_doble": [0.05, 0, 0],
            "referencia": [0.06, -0.03, 0],
        }
    )
    t = informe(f).iloc[0]
    assert t.neto_diario == pytest.approx(0.02)
    assert t.control == pytest.approx(0.01 / 3)
    assert t.sin_mejor_dia == 0


def test_limites_y_archivo(tmp_path, base):
    with pytest.raises(ValueError):
        calendario(DESDE, date(2022, 1, 3))
    b = base.iloc[:3].copy()
    b.loc[0, "timestamp"] = pd.Timestamp("2022-01-03T15:00Z")
    b.loc[1, "timestamp"] = pd.Timestamp("2025-01-02T15:00Z")
    b.to_parquet(tmp_path / "spy_15m_sip_20160101_20250101.parquet", index=False)
    assert leer(tmp_path, "SPY").timestamp.tolist() == [b.timestamp.iloc[2]]


def test_sesion_corta_excluida():
    assert calendario(date(2016, 11, 25), date(2016, 11, 25)).empty


def test_escenarios_opuestos_y_recuperacion(base):
    b = control(base)
    for i in range(20, len(b) // 26, 2):
        b.loc[i * 26 + 8, ["open", "high", "low", "close"]] = [99.0, 104.0, 98.0, 103.0]
        b.loc[i * 26 + 14, "open"] = 101.0
    positivo = ejecutar(b)
    b.loc[b.open == 101.0, "open"] = 99.0
    negativo = ejecutar(b)
    assert positivo.operar.equals(negativo.operar)
    regla = "L3_recuperacion_8_1h"
    x = positivo[positivo.estrategia == regla]
    y = negativo[negativo.estrategia == regla]
    assert x.operar.sum() == 116
    assert informe(x).iloc[0].exceso > 0.002
    assert informe(y).iloc[0].exceso < -0.002
    b.loc[b.index % 26 == 14, "open"] = 99.0
    comun = ejecutar(b)
    assert informe(comun[comun.estrategia == regla]).iloc[0].exceso == pytest.approx(0)


def test_revision_claude_sesion_incompleta_se_omite_sin_inventar_precios():
    from probable import impulso

    dias = impulso.calendario(impulso.DESDE, date(2016, 3, 31))
    tiempos = pd.DatetimeIndex([d + i * impulso.PASO for d in dias for i in range(26)])
    barras = pd.DataFrame({"timestamp": tiempos, "open": 100.0, "high": 100.2, "low": 99.8,
                           "close": 100.1, "volume": 1000})
    hueco = dias[30] + 4 * impulso.PASO
    barras = barras[barras.timestamp != hueco]
    with pytest.raises(ValueError, match="falta barra"):
        impulso.simular(barras, "SPY", impulso.DESDE, date(2016, 3, 31))
    detalle = impulso.simular(barras, "SPY", impulso.DESDE, date(2016, 3, 31),
                              omitir_incompletas=True)
    assert impulso.preparar.omitidas == [dias[30].tz_convert("America/New_York").date()]
    assert dias[30].tz_convert("America/New_York").date() not in set(detalle["sesion"])
