import numpy as np
import pandas as pd

from herramientas import labex3 as e3


def _precio(tendencia: float) -> pd.Series:
    f = pd.bdate_range("1926-07-01", "2015-12-31")
    rng = np.random.default_rng(3)
    lado = np.sign(np.sin(np.arange(len(f)) / 260))  # años buenos y malos seguidos
    return pd.Series(100 * np.cumprod(1 + rng.normal(2e-4, 0.009, len(f)) + tendencia * lado), index=f)


def test_pasa_con_tendencias_largas_y_no_con_ruido():
    con, sin = e3.estudio(_precio(1e-3)), e3.estudio(_precio(0.0))
    assert con["pasa"] and not sin["pasa"] and set(con["epocas"]) == set(e3.EPOCAS)
    assert "PASA" in e3.informe(con) and "nan" not in e3.informe(con)


def test_la_vara_es_la_misma_proporcion():
    d = e3.cuentas(_precio(0.0))
    for _, g in d.groupby("epoca"):
        assert np.allclose(g.fija, g.peso.mean() * g.mercado)
    assert d.peso.isin([0.5, 1.0]).all() and pd.DatetimeIndex(d.index).year.min() == 1928
