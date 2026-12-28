"""LAB-MM9: lista de fondos, ventanas, exceso contra MUB y veredicto, con datos inventados."""

from datetime import date

import numpy as np
import pandas as pd
import pytest

from herramientas import labmm9 as mm
from probable.adaptador_comparador import calendario_nyse

SES = calendario_nyse(date(2007, 9, 10), date(2024, 12, 31))


def test_solo_fondos_cerrados_municipales():
    filas = [("NEA", "Nuveen AMT-Free Quality Munici", "NYSE"), ("DTF", "DTF Tax-Free Income 2028 Term", "NYSE"),
             ("MUB", "iShares National Muni Bond ETF", "ARCA"), ("AAPL", "Apple Inc. Common Stock", "NNM"),
             ("XYZ", "Algo Municipal ETF Trust", "NYSE"), ("NEAPR", "Nuveen Municipal Preferred", "NYSE")]
    texto = "symbolCode,issueName,marketClassCode\n" + "\n".join(",".join(f) for f in filas)
    assert list(mm.fondos(texto)) == ["DTF", "NEA"]


def test_ventanas_de_enero_sin_tocar_2025():
    v = mm.ventanas(SES, 1)
    assert len(v) == 17
    assert v[-1] == (date(2023, 12, 28), date(2024, 1, 5), date(2024, 1, 31))
    assert all(max(x) < mm.CORTE for m in range(1, 13) for x in mm.ventanas(SES, m))


def test_exceso_cuenta_al_que_desaparece_y_exige_la_referencia():
    dias = [date(2024, 1, 2), date(2024, 1, 3), date(2024, 1, 4)]
    p = pd.DataFrame({"MUB": [100, 100, 101.0], "A": [10, 11, 12.0], "B": [10, 9, np.nan], "C": [np.nan, 5, 50.0]}, index=dias)
    x, n, cortados = mm.exceso(p, dias[0], dias[2])
    assert x == pytest.approx((0.2 - 0.1) / 2 - 0.01)
    assert (n, cortados) == (2, 1)
    p.loc[dias[2], "MUB"] = np.nan
    with pytest.raises(ValueError):
        mm.exceso(p, dias[0], dias[2])


def mercado(enero: float, siempre: float = 0.0) -> pd.DataFrame:
    """40 fondos que suben `enero` al día en las primeras sesiones de enero y `siempre` en las de cualquier mes."""
    azar = np.random.default_rng(3)
    s = pd.Series(SES)
    primeras = s.groupby([d.year * 100 + d.month for d in SES]).cumcount() < 4
    extra = np.where(primeras, siempre, 0) + np.where(primeras & s.map(lambda d: d.month == 1), enero, 0)
    r = azar.normal(0, 0.001, (len(SES), 40)) + extra[:, None]
    p = pd.DataFrame(100 * np.cumprod(1 + r, axis=0), index=SES, columns=[f"F{i}" for i in range(40)])
    return p.assign(MUB=100.0)


def veredicto(p: pd.DataFrame) -> dict[str, bool]:
    otros = [mm.eventos(p, SES, m, mm.COSTO) for m in range(2, 13)]
    media = {h: 1e4 * float(np.mean([o[h].neto.mean() for o in otros])) for h in (mm.P1, mm.P2)}
    return mm.juzgar(mm.eventos(p, SES, 1, mm.COSTO), media)[1]


def test_veredicto():
    assert all(veredicto(mercado(0.005)).values())
    assert not any(veredicto(mercado(0.0)).values())
    assert not any(veredicto(mercado(-0.0005, siempre=0.005)).values())  # otros meses rinden más: no es enero
