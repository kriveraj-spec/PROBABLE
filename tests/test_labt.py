from datetime import date

import pandas as pd

from herramientas import labt2, mano_caliente
from herramientas import liga_direccion as L


def _p(inicio: str, r: float, activo="SPY") -> dict:
    return {"inicio": inicio, "activo": activo, "p05": -0.01, "p95": 0.01, "costo": 0.0001, "resultado": {"r": r}}


def _tabla(n_dias: int) -> pd.DataFrame:
    fechas = pd.bdate_range("2027-01-04", periods=n_dias)
    d = [_p(f"{f.date()} {h}:45:00-05:00", 0.002 if (k + j) % 2 else -0.002)
         for k, f in enumerate(fechas) for j, h in enumerate(("09", "10", "11", "12", "13"))]
    return L.tabla(d)


def test_mano_caliente_copia_solo_con_registro_previo_y_claro():
    t = _tabla(30)
    perfecto = pd.Series(t.r.apply(lambda r: 1.0 if r > 0 else -1.0).to_numpy(), index=t.index)  # acierta todo
    otros = {"siempre sube (deriva)": pd.Series(1.0, index=t.index), "moneda (control)": perfecto,
             "clarividente": perfecto}
    v, copio = mano_caliente.votos(t, otros)
    fechas = sorted(t.fecha.unique())
    # Las primeras 10 sesiones no tiene historia: pasa. Después copia al clarividente, nunca a la moneda.
    assert (v[t.fecha.isin(fechas[:10])] == 0).all()
    assert set(copio.values()) == {"clarividente"}
    assert fechas[10] in copio


def test_mano_caliente_pasa_si_nadie_gana():
    t = _tabla(30)
    otros = {"siempre sube (deriva)": pd.Series(1.0, index=t.index)}  # neto negativo (r medio 0 − costo)
    v, copio = mano_caliente.votos(t, otros)
    assert (v == 0).all() and not copio


def test_liga_incluye_mano_caliente():
    fechas = pd.bdate_range("2026-12-14", periods=3)
    d = [_p(f"{f.date()} 09:45:00-05:00", 0.001) for f in fechas]
    assert "mano-caliente-v1 (LAB-T1)" in L.liga(d, [])


def test_labt2_semanas_usa_solo_liquidez_publicada():
    liq = pd.DataFrame({"walcl": [100.0, 110.0, 105.0], "neta": [50.0, 40.0, 45.0]},
                       index=[date(2020, 1, 1), date(2020, 1, 8), date(2020, 1, 15)])
    dias = pd.bdate_range("2020-01-02", "2020-01-31")
    cierre = pd.Series(range(100, 100 + len(dias)), index=[d.date() for d in dias], dtype=float)
    s = labt2.semanas(cierre, liq)
    # Miércoles 8-ene → entra el viernes 10 (cierre 106) y sale el viernes 17 (cierre 111).
    assert s.index[0] == date(2020, 1, 10)
    assert abs(s.r.iloc[0] - (111 / 106 - 1)) < 1e-12
    assert bool(s.walcl_sube.iloc[0]) and not bool(s.neta_sube.iloc[0])


def test_labt2_unidades():
    assert labt2.a_millones(pd.Series([2500.0])).iloc[0] == 2_500_000
    assert labt2.a_millones(pd.Series([7_000_000.0])).iloc[0] == 7_000_000
