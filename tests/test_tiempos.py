from datetime import date

import numpy as np
import pandas as pd

from herramientas import labtt1, labtt2
from probable import mercados as mk
from probable import tiempos as tt


def velas(n=9000, semilla=0):
    g = np.random.default_rng(semilla)
    c = 100 * np.exp(np.cumsum(g.normal(0, 0.004, n)))
    dias = pd.bdate_range("2018-01-01", periods=n // 13 + 1, tz="UTC")
    t = (dias.repeat(13) + pd.to_timedelta(np.tile(np.arange(13) * 30 + 870, len(dias)), unit="m"))[:n]
    o = np.r_[100, c[:-1]]
    return pd.DataFrame({"timestamp": t, "open": o, "high": np.maximum(o, c), "low": np.minimum(o, c), "close": c})


def test_cerradas_cuenta_como_acabo_cada_operacion_y_no_mira_el_futuro():
    v = velas()
    x = tt.cerradas("SPY", "EE. UU.", v, 1e-4)
    assert set(x.final) == set(tt.FINALES)
    assert (x.velas <= [mk.VENCE * mk.PLAZOS[p] for p in x.plazo]).all() and (x.velas >= 1).all()
    c = v.close.to_numpy()
    for f in x.loc[x.final == "objetivo"].head(20).itertuples():
        assert c[f.t0 + f.velas] >= mk.niveles(c[f.t0 + 1], f.normal)[0]  # en bolsa se compra al cierre siguiente
    corto = tt.cerradas("SPY", "EE. UU.", v.iloc[:6000], 1e-4)
    a = x.loc[x.t0 + x.velas < 5900].reset_index(drop=True)
    pd.testing.assert_frame_equal(a, corto.loc[corto.t0 + corto.velas < 5900].reset_index(drop=True))


def test_aprender_estima_con_la_clase_mas_parecida_que_haya():
    dias = pd.bdate_range("2018-01-01", periods=200).date
    base = {"lectura": "ruptura", "plazo": "corta", "animo": 1, "fecha": dias, "bruto": 0.2, "velas": 4}
    a = pd.DataFrame({**base, "grupo": "bonos", "final": ["objetivo", "freno"] * 100})
    b = pd.DataFrame({**base, "grupo": "coins", "final": "freno"}).iloc[:50]  # pocas: no tiene clase propia
    t = tt.aprender(pd.concat([a, b]))
    assert tt.estimar(t, "ruptura", "corta", 1, "bonos")["p"]["objetivo"] == 0.5
    assert tt.estimar(t, "ruptura", "corta", 1, "coins")["p"]["objetivo"] == 0.4
    assert tt.estimar(t, "rebote", "corta", 1, "bonos") is None
    e = tt.estimar(t, "ruptura", "corta", 1, "bonos")
    assert abs(tt.ganancia_esperada(e, 0.01, 0.0005) - 0.001) < 1e-9
    assert tt.contar(e, False) == ("De cada 100 iguales, 50 llegaron a su objetivo, 50 tocaron su freno y 0 salieron antes por el gráfico o "
                                   "el plazo. Las que llegaron tardaron la mitad de las veces 2 horas o menos.")


def test_anunciar_solo_usa_lo_ya_cerrado():
    x = tt.cerradas("SPY", "EE. UU.", velas(), 1e-4)
    a = labtt1.anunciar(x, date(2019, 6, 1))
    otro = x.copy()
    otro.loc[otro.sale >= date(2020, 1, 1), ["final", "bruto", "velas"]] = ["freno", -9.0, 1]
    b = labtt1.anunciar(otro, date(2019, 6, 1))
    k = [c for c in a if c.startswith(("p_", "b_")) or c in ("mitad", "espera")]
    antes = (a.fecha < date(2020, 4, 1)).to_numpy()
    assert antes.any() and (~antes).any()
    pd.testing.assert_frame_equal(a.loc[antes, k], b.loc[antes, k])
    assert not a.loc[~antes, k].equals(b.loc[~antes, k])


def test_dos_tiempos_solo_adelanta_la_salida():
    v = velas()
    x = tt.cerradas("SPY", "EE. UU.", v, 1e-4)
    y = labtt2.salidas(x.assign(mitad_objetivo=5.0), {"SPY": v})
    assert (y.velas_ideal == np.minimum(y.velas, 5)).all()
    assert set(y.velas_dos[y.velas > 10]) == {5, 10}  # se corta al revisar o al acabar el segundo tiempo
    igual = y.velas <= 5
    assert np.allclose(y.neto_ideal[igual], y.neto[igual]) and np.allclose(y.neto_dos[igual], y.neto[igual])
    c = v.close.to_numpy()
    f = y.loc[y.velas_dos == 10].iloc[0]
    assert c[int(f.t0) + 5] > c[int(f.t0) + 1]  # iba ganando cuando se revisó
