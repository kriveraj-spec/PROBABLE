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
    a = pd.DataFrame(100.0, index=dias, columns=["MUB", *col])
    a.loc[salida, col[:8]] = 101.0
    r = fb.calificar(m, [], a)
    assert r["baratos_pb"] == pytest.approx(100 - 15)
    assert r["contra_grupo_pb"] == pytest.approx(100 - 20 - 15)
    a.loc[date(2027, 1, 20):, "F39"] = np.nan  # deja de cotizar: vale su último precio
    assert fb.calificar(m, [], a) == r
    assert fb.calificar(m, [], a.drop(columns="F39")) is None  # falta un fondo anotado: no se califica con los demás
    assert "pendiente" in fb.texto([m]) and "+65" in fb.texto([{**m, "resultado": r}])
    with pytest.raises(SystemExit):
        fb.anotar(p[col[:20]], v[col[:20]], senal, entrada, salida, datetime(2027, 1, 2, tzinfo=fb.NY))


def test_no_anota_si_el_cierre_llega_durante_la_descarga(monkeypatch, tmp_path):
    horas = iter([datetime(2027, 1, 4, 15, 58, tzinfo=fb.NY), datetime(2027, 1, 4, 16, 1, tzinfo=fb.NY)])

    class Reloj(datetime):
        @classmethod
        def now(cls, tz=None):
            return next(horas)
    monkeypatch.setattr(fb, "datetime", Reloj)
    monkeypatch.setattr(fb, "LIBRO", tmp_path / "libro.json")
    monkeypatch.setattr(fb, "archivo", lambda f: "")
    monkeypatch.setattr(fb, "fondos", lambda t: {})
    monkeypatch.setattr(fb, "tablas", lambda *x: (None, None, None))
    with pytest.raises(SystemExit):
        fb.main("datos")
    assert not (tmp_path / "libro.json").exists()
