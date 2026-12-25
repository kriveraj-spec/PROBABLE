import numpy as np
import pandas as pd

from herramientas import labcx1 as lab


def _datos(n=900, semilla=1):
    g = np.random.default_rng(semilla)
    i = pd.bdate_range("1970-01-01", periods=n)
    return pd.DataFrame({"accion": g.normal(0, 0.01, n), "efectivo": 1e-4, "bono": g.normal(0, 0.005, n),
                         "oro": g.normal(0, 0.02, n)}, index=i)


def test_la_alarma_no_mira_el_dia_anterior_ni_el_futuro():
    d = _datos()
    e = d.copy()
    e.iloc[499:, [0, 2, 3]] = 0.5
    for oro in (False, True):
        a, b = lab.alarma(d, oro), lab.alarma(e, oro)
        assert a.any()
        assert np.array_equal(a[:501], b[:501])  # el día 500 solo usa retornos hasta el 498


def test_giros_iguales_a_la_fuerza_bruta():
    d = _datos()
    x = (np.log1p(d.efectivo) - np.log1p(d.accion)).to_numpy()
    f = lab.alarma(d, False)
    g = lab.giros(f, x)
    assert np.allclose(g[[0, 1, 77]], [x[np.roll(f, k)].sum() for k in (0, 1, 77)])
    assert np.isclose(lab.episodios(f, x).sum(), x[f].sum())


def test_sin_las_cinco_mejores_no_queda_ventaja_de_dias_ya_quitados():
    d = _datos()
    f = np.zeros(len(d), bool)
    for i in range(5):
        f[100 * i + 50:100 * i + 60] = True
    d["accion"] += 0.002  # con acciones que suben, comparar contra los días quitados inventaba ventaja
    assert lab.leer(d, f)["mejor_que_azar_sin_5_salidas_pct"] == 0


def test_bono_sube_cuando_baja_el_rendimiento_y_paga_cupon():
    i = pd.bdate_range("1970-01-01", periods=3)
    z = pd.Series(0.0, index=i)
    b = lab.armar(z, z, pd.Series([0.05, 0.05, 0.04], index=i), z).bono
    assert np.isclose(b.iloc[1], 0.05 / 252)
    assert 0.07 < b.iloc[2] < 0.09


def test_encuentra_una_senal_plantada_y_no_aprueba_ruido():
    g = np.random.default_rng(4)
    n = 16100
    i = pd.bdate_range("1963-01-01", periods=n)
    base = pd.DataFrame({"accion": g.normal(3e-4, 0.01, n), "efectivo": 1e-4, "bono": g.normal(0, 0.005, n),
                         "oro": g.normal(0, 0.02, n)}, index=i)
    assert lab.estudio(base)["H1"]["veredicto"] == "no_pasa"
    # Sembrar día a día: la caída plantada cambia las alarmas siguientes, así que se fija el calendario y se castiga.
    d = base.copy()
    d.loc[lab.alarma(base, False), "accion"] -= 0.01
    f = lab.alarma(base, False)
    assert lab.leer(d.loc["1963":"2014"], f[: len(d.loc["1963":"2014"])])["p"] < 0.001
