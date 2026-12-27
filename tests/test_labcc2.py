import numpy as np
import pandas as pd

from herramientas import labcc2 as lab


def mundo(semilla, extra=0.0, paises=14):
    """Países con un factor común; `extra`: subida mensual añadida los seis meses siguientes a cada compra."""
    rng = np.random.default_rng(semilla)
    f = pd.date_range("1955-01-01", "1995-12-01", freq="MS")
    comun = rng.normal(0.004, 0.03, len(f))
    out = {}
    for k in list(lab.PAISES)[:paises]:
        r = comun + rng.normal(0, 0.035, len(f))
        p = [100.0]
        for i in range(1, len(f)):
            if extra and i > 13 and lab.senal(pd.Series(p[-16:]))[-1]:
                r[i + 1:i + 7] += extra
            p.append(p[-1] * (1 + r[i]))
        out[k] = pd.Series(p, f)
    return out


def test_senal_y_compra_a_mano():
    p = pd.Series([10.0, *np.linspace(9.2, 9, 15)] + [9.5, 9.6, 9.7, 9.8, 9.9, 10, 10.1, 10.2, 10.3, 10.4])
    s = np.flatnonzero(lab.senal(p))
    assert s.tolist() == [16]
    assert np.isclose(lab.futuro(p)[16], p[23] / p[17] - 1)


def test_solo_entran_paises_completos():
    m = mundo(0, paises=3)
    m["GB"] = m["GB"].iloc[100:]
    m["FR"] = m["FR"].drop(m["FR"].index[200])
    assert list(lab.completos(m)) == ["DE"]


def test_por_azar_no_y_con_efecto_si():
    assert sum(lab.estudio(lab.completos(mundo(s)))["pasa"] for s in range(10)) <= 1
    r = lab.estudio(lab.completos(mundo(50, 0.012)))
    assert r["pasa"] and "**Veredicto: PASA.**" in lab.informe(r)
