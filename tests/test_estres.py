import numpy as np
import pandas as pd

from herramientas import estres


def test_la_calibracion_no_mira_la_crisis():
    idx = pd.bdate_range("2015-01-01", "2020-12-31")
    rng = np.random.default_rng(2)
    cierre = pd.Series(100 * np.cumprod(1 + rng.normal(0, 0.01, len(idx))), index=idx)
    vix = pd.Series(18.0, index=idx)
    a = estres.diario_crisis(cierre, vix, "2020-02-03", "2020-03-31", False)
    otro = cierre.copy()
    otro.loc["2020-02-03":] *= np.linspace(1, 0.5, len(otro.loc["2020-02-03":]))
    b = estres.diario_crisis(otro, vix, "2020-02-03", "2020-03-31", False)
    assert a[0]["p05"] == b[0]["p05"] and a[0]["tamano"] == b[0]["tamano"]
    assert any("resultado" in p for p in a)
