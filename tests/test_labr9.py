import io
import zipfile

import numpy as np
import pandas as pd
import pytest

from herramientas import labr9 as r9
from herramientas import labr9b as r9b


def _vela(abre, alto=None):
    return pd.DataFrame({"abre": abre, "alto": alto if alto is not None else abre}, index=range(r9.FIJACION, r9.FIJACION + len(abre)))


def _tabla(semilla=0, planta=0.0):
    g, h = np.random.default_rng(semilla), r9.habiles()
    es = h.isin(r9.gotobi(h))
    n = len(h)
    return pd.DataFrame({"fecha": h.date, "dia": h.day_of_week, "gotobi": es, "stop": False, "g1": (g.normal(0, 8, n) + planta * es) / 1e4,
                         "g2": g.normal(0, 25, n) / 1e4, "costo": 1.2e-4})


def _zip(*lineas):
    f = io.BytesIO()
    with zipfile.ZipFile(f, "w") as z:
        z.writestr("DAT.csv", "\n".join(lineas))
    return f.getvalue()


def test_leer_pasa_a_hora_de_tokio():
    d = r9.leer(_zip("20140619 205500;102.00;102.05;101.90;102.01;0", "20140619 205600;102.01;102.01;102.01;102.01;0"))
    assert str(d.index[0]) == "2014-06-20 09:55:00" and d.alto.iloc[0] == 102.05  # verano: trece horas
    assert str(r9.leer(_zip("20140109 195500;102.00;102.05;101.90;102.01;0")).index[0]) == "2014-01-10 09:55:00"  # invierno: catorce
    with pytest.raises(ValueError):
        r9.leer(_zip("20140619 205500;1.2;1.3;1.1;1.2;0"))


def test_bajar_envia_el_formulario_de_la_pagina(monkeypatch, tmp_path):
    pedidos = []
    campos = ("tk", "date", "datemonth", "platform", "timeframe", "fxpair")
    pagina = "".join(f'<input type="hidden" name="{k}" id="{k}" value="v{k}" />' for k in campos).encode()

    def abrir(p, timeout):
        pedidos.append(p)
        return io.BytesIO(pagina if isinstance(p, str) else _zip("20140619 205500;102.00;102.05;101.90;102.01;0"))
    monkeypatch.setattr(r9.urllib.request, "urlopen", abrir)
    monkeypatch.setattr(r9.time, "sleep", lambda s: None)
    assert len(r9.bajar(2014, tmp_path)) == 1 and b"tk=vtk" in pedidos[1].data
    r9.bajar(2014, tmp_path)
    assert len(pedidos) == 2  # la segunda vez usa lo guardado


def test_gotobi_se_adelanta_al_habil_anterior():
    g = set(r9.gotobi(r9.habiles()).strftime("%Y-%m-%d"))
    assert {"2014-06-20", "2014-06-13", "2014-12-30"} <= g  # el 15 fue domingo
    assert "2014-06-16" not in g


def test_vender_y_su_stop():
    p = np.full(40, 100.0)
    p[35:] = 99.9  # 10:30
    assert r9.vender(_vela(p)) == (pytest.approx(0.1), False)
    alto = p.copy()
    alto[15] = 100.12
    assert r9.vender(_vela(p, alto)) == (pytest.approx(-0.12), True)
    salto = p.copy()
    salto[15] = 100.30  # abrió más allá del stop: se paga peor
    assert r9.vender(_vela(salto))[0] == pytest.approx(-0.30)
    alto[15], alto[35] = 100.0, 101.0  # lo que pasa después de cerrar no cuenta
    assert not r9.vender(_vela(p, alto))[1]
    assert np.isnan(r9.vender(_vela(p[:20]))[0])
    assert r9.vender(_vela(p).drop([r9.FIJACION, r9.CIERRE])) == (pytest.approx(0.1), False)  # falta un minuto: vale el siguiente


def test_tabla_en_hora_de_tokio():
    i = pd.date_range("2014-06-20 03:00", "2014-06-20 10:40", freq="min")
    v = pd.DataFrame({"abre": 100.0, "alto": 100.0}, index=i)
    v.loc["2014-06-20 09:55":] = 101.0
    t = r9.tabla(pd.DatetimeIndex(["2014-06-19", "2014-06-20"]), v)
    assert np.isnan(t.g1[0]) and t.gotobi[1] and t.g1[1] == 0
    assert t.g2[1] == pytest.approx(1 / 101) and t.costo[1] == pytest.approx(0.012 / 101)


def test_azar_no_gana_y_lo_plantado_se_detecta():
    medias = [r9.operaciones(_tabla(s), "g1").x.mean() for s in range(10)]
    assert abs(1e4 * np.mean(medias) + 1.2) < 0.3
    for planta, pasa in ((0.0, False), (3.2, True)):
        res = {r9.G1: r9.historico(r9.operaciones(_tabla(1, planta), "g1"), r9.TRAMOS)}
        assert r9.veredicto(res)[r9.G1] is pasa


def test_ataque_repite_g2_y_encuentra_lo_plantado():
    h = r9.habiles()
    pagos = r9.gotobi(h)
    i = pd.DatetimeIndex([d + pd.Timedelta(minutes=m) for d in h for m in sorted({*r9b.ENTRADAS, *r9b.SALIDAS, 185, 630})])
    g = np.random.default_rng(3)
    v = pd.DataFrame({"abre": 100 + g.normal(0, 0.02, len(i))}, index=i)
    v.loc[i.normalize().isin(pagos) & (i.hour * 60 + i.minute >= 570), "abre"] += 0.10  # 10 pb solo en días de pago, a última hora
    v["alto"] = v.abre
    p = r9b.precios(h, v, [180, 595])
    uno, otro = r9b.operar(p, pagos, pagos), r9.operaciones(r9.tabla(h, v), "g2")
    assert len(uno) == len(otro) and np.allclose(uno.x, otro.x)
    res, anio, _ = r9b.atacar(h, v)
    assert all(r9b.aguanta(res, anio).values())
    v.loc[~i.normalize().isin(pagos) & (i.hour * 60 + i.minute >= 570), ["abre", "alto"]] += 0.10  # si pasa todos los días, no hay nada especial
    res, anio, _ = r9b.atacar(h, v)
    assert not r9b.aguanta(res, anio)["costo doble: gana en las dos mitades, y neto"]
