import numpy as np
import pandas as pd
import pytest

from herramientas import labqc1 as lab


def mundo(semilla, extra=0.0):
    """Cuatro regiones con un factor común; `extra`: ventaja mensual real de cada grupo, antes de costos."""
    rng = np.random.default_rng(semilla)
    i = pd.period_range("1963-07", "2024-12", freq="M")
    comun = rng.normal(0.006, 0.035, len(i))
    out = {}
    for k in lab.REGIONES:
        m = comun + rng.normal(0, 0.025, len(i))
        out[k] = pd.DataFrame({"mercado": m} | {g: m + extra + lab.GRUPOS[g][3] + rng.normal(0, 0.02, len(i)) for g in lab.GRUPOS}, i)
    return out


def test_lee_la_primera_tabla_y_sella_2025():
    t = "Texto\n  Average Value Weighted Returns -- Monthly\n,A,B\n202411, 1.00, -99.99\n202412, 2.00, 3.00\n202501, 9.00, 9.00\n\n Equal\n,A,B\n202412, 7, 7\n"
    d = lab.leer(t)
    assert [str(x) for x in d.index] == ["2024-11", "2024-12"]
    assert d["A"].tolist() == [0.01, 0.02] and np.isnan(d["B"].iloc[0])


def test_mezcla_y_caida_a_mano():
    d = pd.DataFrame({g: [0.01] for g in lab.GRUPOS})
    assert lab.mezcla(d).iloc[0] == pytest.approx(0.01 - (3 * 0.0002 + 0.0008) / 4)
    assert lab.caida(np.array([0.1, -0.5, 0.2])) == pytest.approx(-0.5)


def test_por_azar_no_y_con_ventaja_si():
    rng = np.random.default_rng(5)
    assert 0.03 <= np.mean([lab.azar(rng.normal(0, 0.01, 372), rng, 400) < 0.05 for _ in range(600)]) <= 0.08
    r = lab.estudio(mundo(90, 0.002))
    assert r["pasa"] and "**Veredicto: PASA.**" in lab.informe(r)


def test_faltan_meses_no_corre():
    m = mundo(1)
    m["Japón"] = m["Japón"].iloc[:-3]
    with pytest.raises(ValueError, match="faltan meses"):
        lab.estudio(m)
