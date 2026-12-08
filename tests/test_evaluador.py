"""Pruebas temporales y aritméticas con memorias locales sintéticas."""

import sqlite3
from contextlib import closing

import pandas as pd
import pytest

from probable.evaluador import evaluar, informe
from probable.memoria_lab import _TABLA

FIN = "2022-01-01T05:00Z"


def crear(p, filas):
    with closing(sqlite3.connect(p)) as db, db:
        db.execute(_TABLA)
        db.executemany("INSERT INTO memoria_v1 VALUES (?,?,?,?,?,?,?,?,?)", filas)


def op(i, r=0.01, grupo="alcista", salida=None, activo="SPY", est="a", v="v1"):
    dia = pd.Timestamp("2021-03-01", tz="America/New_York") + pd.DateOffset(days=i)
    fin = dia + pd.Timedelta(hours=16) if salida is None else pd.Timestamp(salida)
    return (
        v,
        activo,
        est,
        str(dia.date()),
        (dia + pd.Timedelta(hours=10)).value,
        fin.value,
        r,
        grupo,
        "mayor",
    )


def test_pendientes_y_cambio_de_hora(tmp_path):
    p = tmp_path / "e.db"
    crear(
        p, [op(11, salida="2021-03-15T04:00Z"), op(12, salida="2021-03-15T03:59Z"), op(14), op(15)]
    )
    d = evaluar(p, "v1", FIN)
    assert d.n_previo.tolist() == [0, 0, 1, 3]
    assert d.p_base.tolist() == pytest.approx([0.5, 0.5, 2 / 3, 4 / 5])


def test_corte_estricto_y_sin_resultados(tmp_path):
    p = tmp_path / "e.db"
    crear(p, [op(0)])
    d = evaluar(p, "v1", "2021-03-01T21:00Z")
    assert d.empty and informe(d).empty
    assert len(evaluar(p, "v1", "2021-03-01T21:00:00.001Z")) == 1
    with pytest.raises(ValueError):
        evaluar(p, "v1", "2021-03-08")


def test_no_mezcla_version_activo_estrategia(tmp_path):
    p = tmp_path / "e.db"
    crear(p, [op(0), op(1, activo="QQQ"), op(2, est="b"), op(3, v="v2")])
    d = evaluar(p, "v1", FIN)
    assert d.n_previo.tolist() == [0, 0, 0]
    assert len(informe(d)) == 3


def test_suavizado_y_muestra(tmp_path):
    p = tmp_path / "e.db"
    crear(p, [op(i) for i in range(10)] + [op(10, -0.01, "bajista"), op(11, 0)])
    d = evaluar(p, "v1", FIN)
    assert d.estado.iloc[:11].eq("muestra_insuficiente").all()
    ultimo = d.iloc[-1]
    assert ultimo.estado == "experimental" and ultimo.n_contexto == 10
    assert ultimo.p_base == pytest.approx(11 / 13)
    assert ultimo.p_modelo == pytest.approx((10 + 10 * 11 / 13) / 20)
    assert ultimo.positivo == 0
    t = informe(d).iloc[0]
    assert t.operaciones == 12 and t.con_contexto == 1
    assert t.mejora == pytest.approx((ultimo.p_base**2 - ultimo.p_modelo**2) / 12)
    assert t.mejora < 0


def test_sin_historia_no_activa_contexto(tmp_path):
    p = tmp_path / "e.db"
    crear(p, [op(i, grupo="sin_historia") for i in range(15)])
    d = evaluar(p, "v1", FIN)
    assert d.estado.eq("sin_historia").all()
    assert (d.p_base == d.p_modelo).all()


def test_cambiar_presente_y_futuro_no_reescribe_pronostico(tmp_path):
    a, b = tmp_path / "a.db", tmp_path / "b.db"
    pasado = [op(i) for i in range(12)]
    crear(a, pasado + [op(12), op(13)])
    crear(b, list(reversed(pasado + [op(12, -0.08), op(13, -0.5)])))
    x, y = evaluar(a, "v1", FIN), evaluar(b, "v1", FIN)
    pd.testing.assert_frame_equal(x.iloc[:13, :-1], y.iloc[:13, :-1])
    assert x.p_modelo.iloc[13] != y.p_modelo.iloc[13]


def test_brier_exacto_y_lectura_sin_escritura(tmp_path):
    p = tmp_path / "e.db"
    crear(p, [op(0), op(1, -0.04)])
    antes = p.read_bytes()
    t = informe(evaluar(p, "v1", FIN)).iloc[0]
    assert p.read_bytes() == antes
    assert t.brier_base == t.brier_modelo == pytest.approx((0.25 + 4 / 9) / 2)
    assert t.mejora == 0


def test_barrera_validacion_incluso_con_base_externa(tmp_path):
    p = tmp_path / "e.db"
    crear(p, [op(0, salida="2022-01-01T05:00Z"), op(1)])
    assert len(evaluar(p, "v1", "2026-01-01T00:00Z")) == 1
