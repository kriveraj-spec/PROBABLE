"""Contratos y liquidaciones sintéticos. No se consulta la red ni precios locales."""

from datetime import date

import pandas as pd
import pytest

from investigacion.flujos01 import vx


@pytest.fixture
def sesiones(tmp_path, monkeypatch):
    monkeypatch.setattr(vx, "CACHE", tmp_path)
    # Martin Luther King Day el lunes 18, T-5 resulta el martes 12.
    return pd.to_datetime(
        [
            "2016-01-11",
            "2016-01-12",
            "2016-01-13",
            "2016-01-14",
            "2016-01-15",
            "2016-01-19",
            "2016-01-20",
        ]
    )


def _contratos(c1="18", extra=""):
    (vx.CACHE / "VX_2016-01-20.csv").write_text(
        "Trade Date,Futures,Settle,Close\n"
        "2016-01-11,F (Jan 2016),99,5\n"
        "2016-01-12,F (Jan 2016),20,5\n"
        f"2016-01-19,F (Jan 2016),{c1},5\n"
        "2016-01-20,F (Jan 2016),98,5\n" + extra,
        encoding="utf-8",
    )
    (vx.CACHE / "VX_2016-02-17.csv").write_text(
        "Trade Date,Futures,Settle,Close\n"
        "2016-01-12,G (Feb 2016),22,5\n"
        "2016-01-19,G (Feb 2016),23,5\n"
        "2016-01-20,G (Feb 2016),3,5\n",
        encoding="utf-8",
    )


def test_calendario_con_festivos():
    dias = vx.VENCIMIENTOS
    assert len(set(dias)) == len(dias) == 108
    assert [(d.year, d.month) for d in dias] == [
        (a, m) for a in range(2016, 2025) for m in range(1, 13)
    ]
    assert [d.isoformat() for d in dias if d.weekday() != 2] == [
        "2019-03-19",
        "2022-03-15",
        "2024-06-18",
    ]
    assert dias[-1].isoformat() == "2024-12-18"


def test_liquidaciones_t5_a_t1_y_cuatro_ejecuciones(sesiones):
    _contratos()
    df = vx.vx(sesiones)
    assert df.shape == (107, 2)
    assert df.index.tz is None and df.index[-1] == pd.Timestamp("2024-11-20")
    assert df.iloc[0].bruto == pytest.approx(3000 / 42000 * 10000)
    assert df.iloc[0].coste == pytest.approx(210 / 42000 * 10000)
    assert df.iloc[1:].isna().all().all()


@pytest.mark.parametrize("precio", ["0", "-1", "inf", "", "NaN"])
def test_precio_invalido_sin_relleno(sesiones, precio):
    _contratos(c1=precio)
    assert vx.vx(sesiones).bruto.isna().all()


def test_precio_ambiguo_o_contrato_ausente(sesiones):
    _contratos(extra="2016-01-19,F (Jan 2016),19,5\n")
    assert vx.vx(sesiones).bruto.isna().all()
    _contratos()
    (vx.CACHE / "VX_2016-02-17.csv").unlink()
    assert vx.vx(sesiones).bruto.isna().all()


def test_sesiones_ambiguas(sesiones):
    with pytest.raises(ValueError):
        vx.vx(sesiones[::-1])
    with pytest.raises(ValueError):
        vx.vx(sesiones.append(sesiones[-1:]))


def test_descarga_limitada_a_108_mensuales(monkeypatch):
    def sin_red(*args, **kwargs):
        pytest.fail("No se debe consultar ninguna URL")

    monkeypatch.setattr(vx.urllib.request, "urlopen", sin_red)
    for d in (date(2016, 1, 13), date(2025, 1, 22)):
        with pytest.raises(ValueError, match="fuera"):
            vx._descargar(d)
