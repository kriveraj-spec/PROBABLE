"""Seguimiento mensual de fondos baratos: cuándo anota, qué anota y cómo califica, con datos inventados."""

from datetime import date, datetime

import numpy as np
import pandas as pd
import pytest

from herramientas import fondos_baratos as fb
from probable.adaptador_comparador import calendario_nyse

SES = calendario_nyse(date(2025, 9, 1), date(2027, 4, 30))


def test_solo_anota_entre_el_fin_de_mes_y_el_cierre_de_entrada():
    esperado = (date(2026, 12, 31), date(2027, 1, 4), date(2027, 2, 1))
    assert fb.mes_nuevo(SES, datetime(2026, 12, 31, 20, tzinfo=fb.NY)) is None
    assert fb.mes_nuevo(SES, datetime(2027, 1, 2, 10, tzinfo=fb.NY)) == esperado
    assert fb.mes_nuevo(SES, datetime(2027, 1, 4, 15, 59, tzinfo=fb.NY)) == esperado
    assert fb.mes_nuevo(SES, datetime(2027, 1, 4, 16, 0, tzinfo=fb.NY)) is None
    assert fb.mes_nuevo(SES, datetime(2026, 12, 1, 10, tzinfo=fb.NY)) is None  # antes de empezar el seguimiento


def test_anota_los_mas_baratos_y_califica():
    azar = np.random.default_rng(4)
    dias = [d for d in SES if d <= date(2027, 2, 1)]
    col = [f"F{i}" for i in range(40)]
    v = pd.DataFrame(10.0, index=dias, columns=col)
    p = v * (1 + azar.normal(0, 0.01, v.shape))
    senal, entrada, salida = date(2026, 12, 31), date(2027, 1, 4), date(2027, 2, 1)
    p.loc[senal, col[:8]] = 9.0
    m = fb.anotar(p, v, senal, entrada, salida, datetime(2027, 1, 2, tzinfo=fb.NY))
    assert set(m["baratos"]) == set(col[:8]) and m["baratos"]["F0"] == -10.0
    a = pd.DataFrame(100.0, index=dias, columns=col)
    a.loc[salida, col[:8]] = 101.0
    r = fb.calificar(m, [], a, pd.Series(50.0, index=dias))
    assert r["baratos_pb"] == pytest.approx(100 - 15)
    assert r["contra_grupo_pb"] == pytest.approx(100 - 20 - 15)
    assert "pendiente" in fb.texto([m]) and "+65" in fb.texto([{**m, "resultado": r}])
    with pytest.raises(SystemExit):
        fb.anotar(p[col[:20]], v[col[:20]], senal, entrada, salida, datetime(2027, 1, 2, tzinfo=fb.NY))
