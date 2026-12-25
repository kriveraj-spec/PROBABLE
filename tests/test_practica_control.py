from datetime import date

import numpy as np
import pandas as pd
import pytest

from herramientas import practica as hp
from probable import practica as pr
from probable import practica_control as control


def fila(dia="2024-03-01", activo="SPY", p=0.7, y=1):
    return {
        "fecha": dia,
        "hora": "10:30",
        "activo": activo,
        "precio": 100.0,
        "ayer": 100.0,
        "x": [1] * len(pr.RASGOS),
        "p": [[p, p] for _ in pr.PLAZOS],
        "base_gana": dict.fromkeys(pr.PLAZOS, 1),
        "real": {"1 hora": [y, y]},
        "vencimiento": {"1 hora": dia},
    }


def test_referencia_no_aprende_hoy_ni_antes_de_vencer():
    r = fila(y=-1)
    r["real"]["5 días"] = [-1, -1]
    r["vencimiento"]["5 días"] = "2024-03-08"
    base = control.referencia([r], "2024-03-08")
    assert base["5 días"] == 1 and base["1 hora"] == -1
    assert control.referencia([r], "2024-03-11")["5 días"] == -1
    del r["vencimiento"]
    assert control.referencia([r], "2024-03-11")["1 hora"] == 1


def test_calibracion_un_dia_un_voto():
    filas = [fila(activo=a, p=0.8) for a in ("SPY", "QQQ", "DIA")]
    filas.append(fila("2024-03-04", p=0.9, y=-1))
    original = control.diagnostico(filas)
    n, brier, acierto, base = original["gana", "1 hora"]
    assert (n, acierto, base) == (2, 0.5, 0.5)
    assert brier == pytest.approx((0.04 + 0.81) / 2)
    filas.append(fila("2024-03-04", "QQQ") | {"real": {}})
    assert control.diagnostico(filas)["gana", "1 hora"][0] == 1
    vieja = fila()
    del vieja["base_gana"]
    assert control.diagnostico([vieja]) == {}


def test_empate_no_gana_por_apostar_a_la_baja():
    r = fila(p=0.5, y=-1)
    assert hp.marcador([r])["plazos"]["sube|1 hora"]["ok"] == 0
    assert control.diagnostico([r])["sube", "1 hora"] == (1, 0.25, 0.0, 0.0)


@pytest.mark.parametrize(
    "campo,valor",
    [("p", [[1.1, 0]] * 5), ("x", [np.nan] * len(pr.RASGOS)), ("real", {"1 hora": [0, 1]})],
)
def test_corrupcion(campo, valor):
    with pytest.raises(ValueError):
        control.validar([fila() | {campo: valor}])


def test_duplicado():
    with pytest.raises(ValueError):
        control.validar([fila(), fila()])


def test_no_usar_operaciones_viejas_futuras_o_invalidas():
    t = pd.Timestamp("2024-03-04 10:30", tz="America/New_York")
    trades = {str(i): {"p": 100, "t": t + pd.Timedelta(minutes=i)} for i in (-1, 0, 1, 2)}
    trades["mala"] = {"p": -1, "t": t}
    trades["sin_fecha"] = {"p": 1, "t": "invalida"}
    assert hp.precios_validos(trades, t, t + pd.Timedelta(minutes=1)) == {"0": 100, "1": 100}
    assert not hp.precios_validos(trades, t, t + pd.Timedelta(minutes=21))


def test_cierre_anticipado_y_ultima_vela_ausente():
    s = hp.h.sesiones(date(2024, 11, 27), date(2024, 11, 29))
    b = pd.DataFrame(
        [
            {"t": t, "symbol": "SPY", "o": 1.0, "c": i + 1.0, "h": 20.0, "l": 1.0, "v": 1.0}
            for inicio in s.market_open
            for i, t in enumerate(pd.date_range(inicio, periods=13, freq="30min"))
        ]
    )
    d = hp.datos(b, s, ("SPY",))
    np.testing.assert_array_equal(hp.cierres_exactos(d, s)[:, 0], [13, 7])
    d.ci[1, 6] = np.nan
    assert np.isnan(hp.cierres_exactos(d, s)[1, 0])


def escenario(dias=48):
    rng = np.random.default_rng(24012)
    activos = pr.ACCIONES[:15]
    fechas = [str(t.date()) for t in pd.bdate_range("2019-01-02", periods=dias)]
    forma = (dias, 13, len(activos))
    precios = 100 + rng.normal(size=forma)
    d = pr.Datos(
        fechas, activos, hp._grupo(activos), precios, precios, precios, precios, np.ones(forma)
    )
    x = rng.normal(size=(dias, 3, len(activos), len(pr.RASGOS)))
    filas = []
    for i in range(1, dias):
        for j, (b, hora) in enumerate(pr.MOMENTOS.items()):
            for k, activo in enumerate(activos):
                filas.append(
                    {
                        "fecha": fechas[i],
                        "hora": hora,
                        "activo": activo,
                        "precio": precios[i, b + 1, k],
                        "ayer": precios[i - 1, -1, k],
                        "real": {},
                        "x": x[i, j, k],
                    }
                )
    x[0] = np.nan
    return d, x, filas


def test_migracion_parcial_sin_doble_voto():
    d, _, filas = escenario(2)
    for r in filas[:15]:
        r["real"]["1 hora"] = [1, 1]
    nuevas = hp.calificar(filas, d, set(d.fechas))
    assert [h for h, _ in nuevas] == [1]
    assert all("1 hora" in r["real"] for r in filas)
    assert hp.calificar(filas, d, set(d.fechas)) == []


def test_48_sesiones_tres_turnos_y_cinco_plazos_igual_al_historico():
    d, x, filas = escenario()
    y = pr.verdad(d, pr.resultados(d))
    esperado, modelo = pr.practicar(x, y)
    m = pr.Maestro()
    for i, fecha in enumerate(d.fechas):
        presentes = [r for r in filas if r["fecha"] < fecha]
        terminadas = set(d.fechas[:i])
        for h, rs in hp.calificar(presentes, d, terminadas):
            m.aprender(
                h, np.array([r["x"] for r in rs]), np.array([r["real"][pr.PLAZOS[h]] for r in rs])
            )
        np.testing.assert_allclose(m.predecir(x[i]), esperado[i], atol=1e-12)
        assert not hp.calificar(presentes, d, terminadas)
    np.testing.assert_array_equal(m.sesiones, modelo.sesiones)
    np.testing.assert_allclose(m.A, modelo.A)
    np.testing.assert_allclose(m.b, modelo.b)
