import numpy as np
import pandas as pd
import pytest

from herramientas import labr8 as r8


def _precios(semilla=0, planta=0.0):
    """Un precio al azar por producto; con `planta`, cada mes del calendario gana eso en el lado que dice el autor."""
    g = np.random.default_rng(semilla)
    meses = pd.period_range("1986-01", "2024-12", freq="M")
    r = {p: pd.Series(g.normal(0.002, 0.10, len(meses)), meses) for p in r8.SERIES}
    for m, (p, lado, _) in r8.CALENDARIO.items():
        r[p][r[p].index.month == m] += lado * planta
    return r


def test_leer_eia():
    t = ("<table><tr><td>Week Of</td><td>Mon</td></tr><tr><td class='B6'>&nbsp;&nbsp;1983 Apr- 4 to Apr- 8</td><td>29.44</td><td>29.71</td>"
         "<td>&nbsp;</td><td>30.17</td><td>1,030.38</td></tr></table>")
    s = r8.leer_eia(t)
    assert [d.day for d in s.index] == [4, 5, 7, 8] and s.iloc[-1] == 1030.38
    with pytest.raises(ValueError):
        r8.leer_eia("<html>sin tabla</html>")


def test_mensual_usa_el_mismo_contrato():
    f = pd.to_datetime(["2000-01-31", "2000-02-15", "2000-02-29", "2000-04-28", "2000-05-05"])
    r = r8.mensual(pd.Series([10.0, 50.0, 11.0, 9.0, 9.0], f), pd.Series([12.0, 50.0, 13.0, 9.0, 9.0], f))
    assert list(r.index.astype(str)) == ["2000-02"]  # marzo no tiene datos: abril no se inventa; mayo está a medias
    assert r.iloc[0] == pytest.approx(11 / 12 - 1)


def test_filtro_mira_la_penultima_sesion_del_mes_anterior():
    f = pd.bdate_range("2000-01-03", "2000-03-31")
    v = pd.Series(20.0, f)
    ene = f[f.month == 1]
    v[f >= ene[-2]] = 19.0  # baja en la penúltima sesión de enero
    v[f >= ene[-1]] = 25.0  # sube en la última: no debe contar
    assert r8.vix_previo(v)[pd.Period("2000-02", "M")] == pytest.approx(-1.0)


def test_azar_no_gana_y_lo_plantado_se_detecta():
    medias = [r8.operaciones(_precios(s)).x.mean() for s in range(8)]
    assert abs(np.mean(medias) + r8.COSTO) < 0.01
    res = {r8.G1: r8.historico(r8.operaciones(_precios(1, 0.05)), r8.TRAMOS)}
    assert r8.veredicto(res)[r8.G1]
