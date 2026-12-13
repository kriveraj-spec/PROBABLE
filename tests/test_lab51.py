import numpy as np
import pandas as pd

from herramientas import lab51


def test_mide_la_subida_previa_y_el_anuncio_sin_tocar_el_futuro():
    idx = pd.bdate_range("2023-01-02", periods=60)
    spy = pd.Series(100.0, index=idx)
    a = np.full(60, 100.0)
    a[25:30] = [101, 102, 103, 104, 105]  # sube los 5 días previos al cierre t0−1 (día 29)
    a[30:] = 105 * 1.02  # anuncio el día 30: +2 % en t0
    c = pd.Series(a, index=idx)
    e = lab51.eventos("X", [str(idx[30].date())], c, spy)
    assert round(e.previa_bruta.iloc[0], 4) == round(np.log(105 / 100), 4)
    assert round(e.anuncio_bruto.iloc[0], 4) == round(np.log(1.02), 4)
    assert e.previa.iloc[0] < e.previa_bruta.iloc[0]  # descuenta el exceso normal del año


def test_prueba_bootstrap_por_trimestre():
    rng = np.random.default_rng(0)
    e = pd.DataFrame({"fecha": pd.date_range("2022-01-01", periods=400, freq="2D"), "previa": rng.normal(0.01, 0.02, 400)})
    assert lab51.prueba(e, "previa")["p"] < 0.01
