from datetime import date

import numpy as np
import pandas as pd
import pytest

from herramientas import labmm5 as mm
from probable.adaptador_comparador import calendario_nyse


def datos(extra=0.0, desde="1926-07-01", hasta="2024-12-31", semilla=5):
    ses = calendario_nyse(date.fromisoformat(desde), date.fromisoformat(hasta))
    rng = np.random.default_rng(semilla)
    c = pd.Series(rng.normal(3e-4, 0.01, len(ses)), ses)
    r = 1.2 * c + rng.normal(0, 0.005, len(ses))
    dia = np.array([d.weekday() for d in ses])
    return r + extra * (dia == 4) - extra * (dia == 0), c


def test_semana_suma_viernes_y_resta_lunes():
    r, c = datos(0.002)
    e = mm.semanas(r, c, 0.0)
    assert {f.weekday() for f in e.fecha} == {0}
    assert 1e4 * e.neto.mean() == pytest.approx(40, abs=6)
    assert e.ultimo.mean() > 0 > e.lunes.mean()
    f = mm.semanas(r, c, 0.001)
    assert np.allclose(e.neto - f.neto, 0.001)


def test_solo_semanas_con_viernes_y_lunes():
    r, c = datos(desde="2015-01-01", hasta="2016-12-30")
    sin_lunes = [d for d in r.index if d != date(2016, 5, 23)]
    sin_viernes = [d for d in r.index if d != date(2016, 3, 18)]
    todas = set(mm.semanas(r, c, 0.0).fecha)
    assert todas - set(mm.semanas(r[sin_lunes], c[sin_lunes], 0.0).fecha) == {date(2016, 5, 23)}
    assert todas - set(mm.semanas(r[sin_viernes], c[sin_viernes], 0.0).fecha) == {date(2016, 3, 21)}


def test_beta_no_mira_el_dia_que_se_opera():
    r, c = datos(desde="2015-01-01", hasta="2016-12-30")
    e = mm.semanas(r, c, 0.0).set_index("fecha")
    c2 = c.copy()
    c2[date(2016, 6, 3)] += 0.05
    f = mm.semanas(r, c2, 0.0).set_index("fecha")
    d = date(2016, 6, 6)
    beta = -(f.ultimo[d] - e.ultimo[d]) / 0.05
    assert beta == pytest.approx(1.2, abs=0.1) and f.lunes[d] == pytest.approx(e.lunes[d])


def test_juicio_y_lectura():
    si, no = datos(0.003), datos(-0.001)
    res, pasa = mm.juzgar({h: mm.semanas(*si, k[2]) for h, k in mm.PRUEBAS.items()})
    assert all(pasa.values()) and mm.lectura(res, pasa).startswith("sirve")
    res, pasa = mm.juzgar({h: mm.semanas(*no, k[2]) for h, k in mm.PRUEBAS.items()})
    assert not any(pasa.values()) and mm.lectura(res, pasa) == "no"
    pasa[mm.P3] = True
    assert mm.lectura(res, pasa) == "existió, pero no paga hoy"


def test_dato_faltante_no_pasa():
    r, c = datos(0.003)
    r[date(2020, 6, 5)] = np.nan
    res, pasa = mm.juzgar({h: mm.semanas(r, c, k[2]) for h, k in mm.PRUEBAS.items()})
    assert not pasa[mm.P1] and pasa[mm.P3] and mm.lectura(res, pasa) == "faltan datos"


def test_filas_ausentes_no_pasan():
    r, c = datos(0.003)
    quedan = [d for d in r.index if d.year != 2018]
    res, pasa = mm.juzgar({h: mm.semanas(r[quedan], c[quedan], k[2]) for h, k in mm.PRUEBAS.items()})
    assert not pasa[mm.P1] and len(res[mm.P1]["ausentes"]) > 40 and not res[mm.P3]["ausentes"]
    assert mm.lectura(res, pasa) == "faltan datos"


def test_nada_desde_2025():
    assert max(b for _, t, _ in mm.PRUEBAS.values() for _, b in t) == date(2025, 1, 1)


def test_titulo_rotulado_mensual_solo_con_fechas_diarias():
    tabla = "a\n  Average Value Weighted Returns -- Monthly\n,A\n{}, 1.0\n"
    assert mm.titulo_real(tabla.format("19630701")) == "Average Value Weighted Returns -- Monthly"
    with pytest.raises(ValueError, match="no es diaria"):
        mm.titulo_real(tabla.format("196307"))
    with pytest.raises(ValueError, match="título no reconocido"):
        mm.titulo_real("Average Equal Weighted Returns -- Daily")
