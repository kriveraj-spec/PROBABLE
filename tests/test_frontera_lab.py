"""Regresión de la separación entre diseño y validación en LAB-1."""

import pandas as pd
import pytest

from herramientas.laboratorio import clasificar
from probable import laboratorio as lab


def test_cruce_real_del_motor():
    dias = pd.to_datetime(["2021-12-31", "2022-01-03", "2022-01-04"]).date
    d = pd.DataFrame({"z": [-3.0, 0, 0], "i_ini": range(3), "apertura": [100, 99, 101]}, index=dias)
    b = pd.DataFrame({"timestamp": pd.to_datetime([f"{s} 14:30" for s in dias], utc=True)})
    op = lab.operaciones(lab.catalogo()[0], b, d, "SPY")
    assert clasificar(op).tolist() == ["cruce"]


def test_periodos_y_fecha_local():
    op = pd.DataFrame(
        {
            "sesion": pd.to_datetime(["2021-12-30", "2021-12-31", "2022-01-03"]).date,
            "entrada_t": pd.to_datetime(
                ["2021-12-31 15:00Z", "2021-12-31 15:00Z", "2022-01-03 15:00Z"]
            ),
            "salida_t": pd.to_datetime(
                ["2022-01-01 00:10Z", "2022-01-03 15:00Z", "2022-01-03 16:00Z"]
            ),
        }
    )
    assert clasificar(op).tolist() == ["diseno", "cruce", "validacion"]
    op.loc[2, "salida_t"] = pd.Timestamp("2025-01-02 15:00Z")
    with pytest.raises(ValueError, match="prueba final"):
        clasificar(op)
    op.loc[2, "salida_t"] = pd.NaT
    with pytest.raises(ValueError, match="cronología"):
        clasificar(op)
