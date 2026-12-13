import pandas as pd

from herramientas import lab27
from herramientas import vigilar_reportes as vr


def test_evento_en_vivo_madura():
    idx = pd.bdate_range("2026-12-09", periods=30)
    c = pd.DataFrame({"X": 100.0, "SPY": 100.0}, index=idx)
    c.loc[idx[3]:, "X"] = 95.0  # reacción de −5 % al reporte del día 2
    c.loc[idx[10]:, "X"] = 90.0
    d = vr.actualizar({"X": [str(idx[2].date())]}, c)
    assert d[0]["senal"] == -1 and "car" in d[0] and d[0]["neto"] > 0
    assert vr.activas(d) == {}
    corto = vr.actualizar({"X": [str(idx[2].date())]}, c.iloc[:10])
    assert "car" not in corto[0] and vr.activas(corto)["X"]["senal"] == -1
    assert lab27.DIAS == 20
