import numpy as np
import pandas as pd
import pytest

from herramientas import labcc1 as lab


def serie(semilla, ini="1926-07-01", rebote=0.0):
    """Paseo al azar con rachas de volatilidad; `rebote`: ganancia diaria extra en los 60 días tras caer 10 %."""
    rng = np.random.default_rng(semilla)
    f = pd.bdate_range(ini, "2024-12-31")
    n = len(f)
    v = np.zeros(n)
    for i in range(1, n):
        v[i] = 0.985 * v[i - 1] + rng.normal(0, 0.09)
    r = 0.0003 + 0.008 * np.exp(v) * rng.normal(size=n)
    if rebote:
        lp, fin = np.zeros(n), -1
        for i in range(1, n):
            if i > 250 and i > fin and lp[i - 1] <= lp[i - 250:i].max() + np.log(0.9):
                fin = i + 61
            r[i] += rebote * (i <= fin)
            lp[i] = lp[i - 1] + np.log1p(r[i])
    return pd.DataFrame({"exceso": r, "rf": 0.0001}, f)


def mundo(semilla, rebote=0.0):
    return {k: serie(10 * semilla + i, "1926-07-01" if i == 0 else "1990-07-02", rebote) for i, k in enumerate(lab.MERCADOS)}


@pytest.fixture(scope="module")
def us():
    return serie(1)


def test_cambiar_el_futuro_no_cambia_los_momentos(us):
    otro = us.copy()
    otro.loc["1980-06-02":, "exceso"] = otro.loc["1980-06-02":, "exceso"] * 3 + 0.002
    a, b = lab.momentos(us), lab.momentos(otro)
    assert a.loc[:"1980-05-30"].equals(b.loc[:"1980-05-30"]) and a.loc[:"1980-05-30"].any().all()


def test_reglas_a_mano():
    f = pd.bdate_range("2000-01-03", periods=1600)
    r = pd.Series(np.tile([0.001, -0.0009], 800), f)
    r.iloc[1300:1310] = -0.012  # cae cerca de 11 %
    m = lab.momentos(pd.DataFrame({"exceso": r, "rf": 0.0}))
    k = np.flatnonzero(m["cae 10 %"])
    p = (1 + r).cumprod()
    assert len(k) == 1 and p.iloc[k[0]] <= 0.9 * p.iloc[:k[0] + 1].max() < p.iloc[k[0] - 1]
    assert not m["cae 20 %"].any()
    assert all(x.month == 10 for x in f[m["noviembre"]]) and all(f[i + 1].month == 11 for i in np.flatnonzero(m["noviembre"]))


def test_compra_al_cierre_siguiente(us):
    y = lab.futuro(us, 20)
    m, b = (1 + us.exceso + us.rf).cumprod(), (1 + us.rf).cumprod()
    assert np.isclose(y[500], m.iloc[521] / m.iloc[501] - b.iloc[521] / b.iloc[501]) and np.isnan(y[-21:]).all()


def test_por_azar_pasa_poco():
    pasan = [bool(lab.estudio(mundo(s))["pasan"]) for s in range(8)]
    assert sum(pasan) <= 1


def test_encuentra_un_rebote_de_verdad():
    r = lab.estudio(mundo(3, 0.0015))
    assert "cae 10 %" in r["pasan"] and "PASA" in lab.informe(r)
    assert r["fichas"]["cae 10 %"]["3 meses"]["sube_%"] > r["fichas"]["un día cualquiera"]["3 meses"]["sube_%"]


def test_esperar_a_mano():
    f = pd.bdate_range("1927-06-01", periods=700)
    d = pd.DataFrame({"exceso": 0.0, "rf": 0.0}, f)
    i = f.get_loc("1928-03-01")
    d.iloc[i, 0] = -0.5  # la bolsa se parte a la mitad y ese día avisa
    s = np.zeros(700, bool)
    s[i] = True
    e = lab.esperar(d, s)
    assert e["sale_mejor_%"] > 0 and e["media_%"] == pytest.approx(e["sale_mejor_%"])


def test_lee_el_archivo():
    t = "nota\n,Mkt-RF,SMB,HML,RF\n19260701,    0.10,   -0.25,   -0.27,    0.01\n19260702, -99.99, 0, 0, 0.01\n\nCopyright\n"
    d = lab.leer(t)
    assert len(d) == 1 and d.exceso.iloc[0] == pytest.approx(0.001) and d.rf.iloc[0] == pytest.approx(0.0001)
