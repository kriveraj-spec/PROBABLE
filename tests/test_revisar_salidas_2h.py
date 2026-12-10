import numpy as np
import pandas as pd
import pytest

from herramientas.revisar_salidas_2h import PLAZOS, comparar, reconstruir
from probable.entradas_dos_horas import COSTO_POR_LADO


def test_precios_exactos_mismo_costo_y_espera_sin_compra():
    t = pd.date_range("2020-01-02 15:15", periods=9, freq="15min", tz="UTC")
    p = pd.Series(np.arange(100.0, 109.0), index=t)
    costo = (1 - COSTO_POR_LADO) / (1 + COSTO_POR_LADO)
    decisiones = pd.DataFrame(
        {
            "entrada": [t[0], t[-1]],
            "activo": ["SPY", "QQQ"],
            "accion": ["abrir_simulado", "esperar"],
            "neto": [1.08 * costo - 1, 0.0],
        },
        index=t[:2] - pd.Timedelta("15min"),
    )
    d = reconstruir(decisiones, {"SPY": p})
    assert len(d) == 1
    assert d.iloc[0, 0] == pytest.approx(1.01 * costo - 1)
    assert comparar(d).iloc[0].techo_retrospectivo == pytest.approx(d.iloc[0, -1])
    with pytest.raises(ValueError, match="apertura ausente"):
        reconstruir(decisiones, {"SPY": p.drop(t[3])})
    decisiones.iloc[0, decisiones.columns.get_loc("neto")] = 10.0
    with pytest.raises(ValueError, match="no reproduce"):
        reconstruir(decisiones, {"SPY": p})


def test_entrenamiento_con_compras_de_anios_vencidos():
    fechas = pd.to_datetime(["2018-01-05", "2019-01-07", "2019-01-08", "2021-01-11"], utc=True)
    p = pd.DataFrame(0.0, index=fechas, columns=PLAZOS)
    p[60] = [0.1, -1, -1, -1]
    p[30] = [0.1, 1, 1, 1]
    s = comparar(p)
    assert s.plazo_aprendido.tolist() == [120, 60, 60, 30]
    assert s.n_previo.tolist() == [0, 1, 1, 3]
    assert s.neto_aprendido.tolist() == [0, -1, -1, 1]
    assert comparar(p.iloc[:0]).empty
