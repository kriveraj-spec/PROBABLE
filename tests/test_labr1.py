from datetime import date

import numpy as np
import pandas as pd

from herramientas import labr1
from herramientas.labfd1 import juzgar


def _panel(semilla=0, activos=("SPY", "QQQ", "AAPL"), n=2340):
    rng = np.random.default_rng(semilla)
    ses = [d.date() for d in pd.bdate_range("2016-01-04", periods=n)]
    camino = np.exp(np.cumsum(rng.normal(0, 0.002, (n * 24, len(activos))), axis=0)).reshape(n, 24, -1) * 100
    marco = {k: pd.DataFrame(v, index=ses, columns=list(activos)) for k, v in (
        ("open", camino[:, 0]), ("high", camino.max(1)), ("low", camino.min(1)), ("close", camino[:, -1]))}
    return marco


def _tres(o, h, lo, c, dias=(date(2023, 1, 5), date(2023, 1, 6), date(2023, 1, 9))):
    return {k: pd.DataFrame({"SPY": v}, index=list(dias), dtype=float) for k, v in
            (("open", o), ("high", h), ("low", lo), ("close", c))}


def test_reglas_a_mano():
    p = _tres([10, 10, 10], [12, 12, 11], [9, 8, 9.5], [11, 9.5, 9.6])
    assert labr1.r3_barrido(p).SPY.tolist() == [0, 1, 0]  # rompió el mínimo 9 y volvió; el lunes no rompió nada
    assert np.isclose(labr1.ibs(p).SPY.iloc[2], 0.1 / 1.5)
    assert labr1.r1_ibs(p).SPY.tolist() == [0, 0, 1]
    sube = _tres([10, 10, 10], [12, 12, 12], [9, 8, 9], [11, 9.5, 9.8])
    baja = _tres([10, 10, 10], [12, 12, 12], [9, 8, 9], [11, 9.5, 9.2])
    assert labr1.r2_martes(sube).SPY.tolist() == [0, 0, 0] and labr1.r2_martes(baja).SPY.tolist() == [0, 0, 1]


def test_oops_entra_en_el_minimo_de_ayer():
    p = _tres([10, 8, 13], [12, 11, 14], [9, 7, 12.5], [11, 9.9, 12.6])
    s, g = labr1.r4_oops(p)
    assert s.SPY.tolist() == [0, 1, 0]  # abrió en 8 bajo el mínimo 9 y volvió; el lunes abrió arriba y no volvió a 11
    assert np.isclose(g.SPY.iloc[1], 9.9 / 9 - 1)


def test_ninguna_senal_mira_el_futuro():
    p = _panel()
    q = {k: v.copy() for k, v in p.items()}
    for v in q.values():
        v.iloc[1001:] *= 3.0
    for regla in (labr1.r1_ibs, labr1.r2_martes, labr1.r3_barrido, lambda x: labr1.r4_oops(x)[0]):
        assert regla(p).iloc[:1001].equals(regla(q).iloc[:1001])


def test_azar_no_gana_y_un_efecto_plantado_si():
    p = _panel()
    azar = {h: (labr1.por_dia(y), True) for h, y in labr1.pruebas(p).items()}
    res, pasa = juzgar(azar)
    assert not any(pasa.values()) and all(abs(v["juicio"]["x"]) < 25 for v in res.values())
    # Tras cada cierre pegado al mínimo, todo lo que sigue sube 1 %: R1 tiene que verlo.
    salto = (1 + 0.01 * labr1.r1_ibs(p).shift(1, fill_value=0)).cumprod().reindex(columns=p["close"].columns, fill_value=1.0)
    q = {k: v * salto for k, v in p.items()}
    res, pasa = juzgar({h: (labr1.por_dia(y), True) for h, y in labr1.pruebas(q).items()})
    assert pasa["R1 cierre en el mínimo (IBS)"] and res["R1 cierre en el mínimo (IBS)"]["juicio"]["x"] > 60


def test_informe_se_escribe():
    p = _panel()
    ops = labr1.pruebas(p)
    res, pasa = juzgar({h: (labr1.por_dia(y), True) for h, y in ops.items()})
    txt = labr1.informe(ops, res, pasa, labr1.tarde(p), ["prueba"])
    assert txt.count("| R") == 16 and "nan" not in txt
