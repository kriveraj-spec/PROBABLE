from datetime import date

import numpy as np
import pandas as pd
import pytest

from herramientas import gotobi_vivo as gv


def _velas(p, gana=0.10):
    """Un precio plano que sube `gana` yenes antes de las 09:55 solo en días de pago."""
    pagos = set(gv.gotobi(gv.dias_del_mes(p), str(p.end_time.date())))
    dias = gv.dias_del_mes(p)
    i = pd.DatetimeIndex([d + pd.Timedelta(minutes=m) for d in dias for m in (180, 595)])
    x = [100.0 + (gana if m == 595 and d in pagos else 0) for d in dias for m in (180, 595)]
    return pd.DataFrame({"abre": x, "alto": x}, index=i)


def test_antes_de_febrero_no_pide_nada():
    def nadie(*a):
        raise AssertionError("no debía bajar nada")
    e = gv.seguir({}, date(2027, 1, 31), nadie)
    assert e["meses"] == {} and "enero de 2027" in gv.informe({})


def test_anota_un_mes_y_no_repite_en_el_dia():
    pedidos = []

    def traer(anio, carpeta, mes):
        pedidos.append((anio, mes))
        return _velas(pd.Period(year=anio, month=mes or 12, freq="M"))
    e = gv.seguir({}, date(2027, 2, 3), traer)
    gv.seguir(e, date(2027, 2, 3), traer)
    gv.seguir(e, date(2027, 2, 4), traer)
    assert pedidos == [(2027, 1)]
    ops = gv.operaciones(e["meses"])
    assert {str(f) for f in ops.fecha} == {"2027-01-05", "2027-01-08", "2027-01-15", "2027-01-20", "2027-01-29"}  # el 10 y el 30 pasan al viernes; el 25 es lunes y no cuenta
    assert ops.x.mean() == pytest.approx((0.10 - gv.COSTOS[2]) / 100.1, rel=1e-3)
    assert "van 1 de 24" in gv.informe(e["meses"])


def test_el_dia_1_sale_del_archivo_del_mes_anterior():
    def traer(anio, carpeta, mes):
        v = pd.concat([_velas(pd.Period(year=anio, month=m, freq="M")) for m in (3, 4)])
        nueva_york = v.index.tz_localize("Asia/Tokyo").tz_convert("America/New_York")
        return v[nueva_york.month == mes]
    e = {"meses": {"2027-01": [], "2027-02": [], "2027-03": []}}
    gv.seguir(e, date(2027, 5, 3), traer)
    assert e["meses"]["2027-04"][0]["fecha"] == "2027-04-01"


def test_si_no_esta_publicado_avisa_y_sigue_pendiente():
    def falla(*a):
        raise ValueError("la página no trae el formulario")
    e = gv.seguir({}, date(2027, 2, 1), falla)
    assert not e["meses"] and "2027-01" in e["aviso"]
    corta = _velas(pd.Period("2027-01", "M")).iloc[:-2]  # falta solo el último día
    assert not gv.seguir({}, date(2027, 2, 1), lambda *a: corta)["meses"]


def test_veredicto_solo_a_los_24_meses():
    assert "no se juzga" in gv.veredicto({"x": 9, "p": 0.0}, 23)
    assert "descarta" in gv.veredicto({"x": -1, "p": 0.9}, 24)
    assert "propone" in gv.veredicto({"x": 5, "p": 0.01}, 24)
    assert "No demostrado" in gv.veredicto({"x": 5, "p": 0.2}, 24)
    assert len(gv.pendientes({}, date(2030, 1, 1))) == 24
    assert np.isfinite(gv.COSTOS[2])
