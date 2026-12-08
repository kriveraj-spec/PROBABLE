from dataclasses import replace
from datetime import date

import pandas as pd
import pytest

from herramientas import vigilar_tom as vt
from probable.monitor import Observacion, Vigilancia

REF = pd.Series(0.0, index=vt.ACCIONES)
O = Observacion(date(2026, 12, 28), date(2027, 1, 6), 0.004, 8, 8)


def v():
    return Vigilancia("TOM", 0.0025, 0.02)


def precios(fin="2027-01-06"):
    return pd.DataFrame(100.0, index=pd.bdate_range("2026-12-09", fin), columns=vt.ACCIONES)


def test_sin_cambio_de_mes_y_mes_incompleto():
    assert vt.observaciones(precios("2026-12-23"), REF) == []
    assert vt.observaciones(precios("2027-01-05"), REF) == []
    (o,) = vt.observaciones(precios(), REF)
    assert (o.fecha_inicio, o.fecha_fin) == (O.fecha_inicio, O.fecha_fin)


def test_sesion_abierta_y_cierre_anticipado():
    x = precios()
    assert vt.cerradas(x, pd.Timestamp("2026-12-24T17:59Z")).index[-1].day == 23
    assert vt.cerradas(x, pd.Timestamp("2026-12-24T18:00Z")).index[-1].day == 24
    assert vt.cerradas(x, pd.Timestamp("2027-01-06T20:59Z")).index[-1].day == 5


def test_hueco_no_desplaza_ventana(tmp_path):
    x = precios()
    x.loc["2026-12-30", "SPY"] = float("nan")
    (o,) = vt.observaciones(x, REF)
    assert o.completos == 7 and o.fecha_inicio == O.fecha_inicio
    with pytest.raises(ValueError, match="incompleta"):
        vt.actualizar(v(), [o], tmp_path / "r")
    with pytest.raises(ValueError, match="sin datos"):
        vt.observaciones(x.drop(pd.Timestamp("2026-12-30")), REF)


def test_repeticion_descarga_vacia_y_revision(tmp_path):
    ruta = tmp_path / "r"
    vt.actualizar(v(), [O], ruta)
    antes = ruta.read_bytes()
    assert vt.actualizar(v(), [O], ruta) == []
    for datos in ([], [replace(O, x=-0.02)], [replace(O, completos=7)]):
        with pytest.raises(ValueError):
            vt.actualizar(v(), datos, ruta)
    assert ruta.read_bytes() == antes


def test_interrupcion_no_borra_el_anterior(tmp_path, monkeypatch):
    ruta = tmp_path / "r"
    vt.actualizar(v(), [O], ruta)
    antes = ruta.read_bytes()

    def falla(*args):
        raise OSError("interrupción")

    monkeypatch.setattr(type(ruta), "replace", falla)
    with pytest.raises(OSError):
        vt.actualizar(
            v(), [O, replace(O, fecha_inicio=date(2027, 1, 26), fecha_fin=date(2027, 2, 3))], ruta
        )
    assert ruta.read_bytes() == antes and list(tmp_path.iterdir()) == [ruta]


@pytest.mark.parametrize("valor", [float("nan"), float("inf"), -float("inf")])
def test_no_finito(valor):
    with pytest.raises(ValueError):
        v().agregar(replace(O, x=valor))
    with pytest.raises(ValueError):
        Vigilancia("H", 0.0025, valor)


def test_detencion_no_repite_alertas(tmp_path):
    ruta = tmp_path / "r"
    x = replace(O, x=0.7)
    y = replace(O, fecha_inicio=date(2027, 1, 26), fecha_fin=date(2027, 2, 3), x=-0.7)
    a = v()
    assert vt.actualizar(a, [x, y], ruta)
    assert a.observaciones == [x]
    assert vt.actualizar(v(), [x, y], ruta) == []
