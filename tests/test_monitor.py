from datetime import date, timedelta

import numpy as np
import pytest

from probable.monitor import Observacion, Vigilancia, meses_esperados


def _obs(k, x, completos=8):
    ini = date(2026, 12, 20) + timedelta(days=31 * k)
    return Observacion(ini, ini + timedelta(days=10), x, completos, 8)


def test_rechaza_bloque_sellado_duplicados_y_solapes():
    v = Vigilancia("H", 0.0025, 0.02)
    with pytest.raises(ValueError):
        v.agregar(Observacion(date(2025, 6, 1), date(2025, 6, 10), 0.0, 8, 8))
    v.agregar(_obs(0, 0.001))
    with pytest.raises(ValueError):
        v.agregar(_obs(0, 0.001))


def test_datos_incompletos_no_cuentan():
    v = Vigilancia("H", 0.0025, 0.02)
    alertas = v.agregar(_obs(0, 0.05, completos=7))
    assert v.observaciones == [] and "calidad" in alertas[0]


def test_decide_a_favor_y_en_contra_con_datos_sinteticos():
    rng = np.random.default_rng(0)
    a_favor = Vigilancia("H", 0.01, 0.02)
    for k, x in enumerate(rng.normal(0.01, 0.02, 200)):
        a_favor.agregar(_obs(k, float(x)))
    assert a_favor.estado().startswith("evidencia a favor")
    en_contra = Vigilancia("H", 0.01, 0.02)
    for k, x in enumerate(rng.normal(0.0, 0.02, 200)):
        en_contra.agregar(_obs(k, float(x)))
    assert en_contra.estado().startswith("evidencia en contra")


def test_tasa_de_falsas_alertas_a_favor_acotada():
    rng = np.random.default_rng(1)
    falsas = 0
    for _ in range(300):
        v = Vigilancia("H", 0.01, 0.02)
        for k in range(400):
            v.agregar(_obs(k, float(rng.normal(0.0, 0.02))))
            if not v.estado().startswith("sin decisión"):
                break
        falsas += v.estado().startswith("evidencia a favor")
    assert falsas / 300 <= 0.07


def test_guardar_y_cargar(tmp_path):
    v = Vigilancia("H", 0.0025, 0.02)
    v.agregar(_obs(0, 0.003))
    v.guardar(tmp_path / "v.jsonl")
    w = Vigilancia("H", 0.0025, 0.02)
    w.cargar(tmp_path / "v.jsonl")
    assert w.resumen() == v.resumen()


def test_meses_esperados_crece_cuando_el_efecto_es_pequeno():
    assert meses_esperados(0.0025, 0.02) > meses_esperados(0.005, 0.02) > 0


def test_vigilar_tom_construye_ventanas_solo_desde_la_vigilancia():
    import pandas as pd

    from herramientas import vigilar_tom as vt
    dias = pd.bdate_range("2026-12-09", "2027-03-31")
    rng = np.random.default_rng(2)
    cierres = pd.DataFrame(100 * np.cumprod(1 + rng.normal(0, 0.01, (len(dias), 8)), axis=0),
                           index=dias, columns=vt.ACCIONES)
    ref = pd.Series(0.001, index=vt.ACCIONES)
    obs = vt.observaciones(cierres, ref)
    assert len(obs) == 3  # cambios de mes de dic→ene, ene→feb y feb→mar
    assert all(o.fecha_inicio >= date(2026, 12, 9) and o.completos == 8 for o in obs)
    assert all((o.fecha_fin - o.fecha_inicio).days >= 6 for o in obs)
