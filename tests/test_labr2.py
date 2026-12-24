import numpy as np
import pandas as pd

from herramientas import labr2 as r2
from herramientas.labfd1 import juzgar
from herramientas.labr1 import por_dia
from probable import minutos as mn
from tests.test_labr1 import _panel


def _dia():
    """9:30–10:00 entre 100 y 102; a las 10:05 barre 100, salta dejando un hueco y vuelve a tocarlo."""
    c = np.full(390, 101.0)
    h, lo = c + 0.2, c - 0.2
    h[5], lo[8] = 102, 100
    lo[35], c[35] = 99.5, 99.9  # barrido
    h[36], lo[36], c[36] = 101.1, 99.9, 101.0
    h[37], lo[37], c[37] = 101.9, 101.0, 101.8
    h[38], lo[38], c[38] = 101.9, 101.5, 101.8  # hueco: 101,5 sobre el máximo 101,1 de dos velas antes
    h[39:], lo[39:], c[39:] = 101.9, 101.6, 101.7
    lo[41] = 101.4  # vuelve al borde
    return h, lo, c


def test_bala_de_plata_a_mano_y_en_espejo():
    h, lo, c = _dia()
    s, j, entra, stop, meta = r2.bala(h, lo, c, 105, 90)
    assert (s, j, entra, stop, meta) == (1, 41, 101.5, 99.5, 102)
    e = r2.bala(200 - lo, 200 - h, 200 - c, 110, 95)
    assert e[0] == -1 and e[1] == 41 and np.allclose(e[2:], (98.5, 100.5, 98))
    h2, lo2, c2 = h.copy(), lo.copy(), c.copy()
    for v in (h2, lo2, c2):
        v[42:] *= 1.5  # el futuro no cambia la entrada
    assert r2.bala(h2, lo2, c2, 105, 90) == (s, j, entra, stop, meta)


def test_recorrer_stop_primero():
    h, lo, c = np.full(390, 101.0), np.full(390, 100.0), np.full(390, 100.5)
    assert r2.recorrer(h, lo, c, 40, 100.5, 99, 102, 1) == 100.5
    h[50], lo[50] = 103, 98
    assert r2.recorrer(h, lo, c, 40, 100.5, 99, 102, 1) == 99
    assert r2.recorrer(h, lo, c, 50, 100.5, 97, 102, 1) == 100.5  # en la vela de entrada el objetivo no cuenta


def test_smash_day():
    n = 14
    o, h, lo, c = (np.full(n, x) for x in (100.0, 101.0, 99.0, 100.0))
    c[10], lo[10] = 98, 97.5  # cierra bajo los 8 mínimos previos
    h[11] = 102
    pos, precio = r2.s2_smash(o, h, lo, c)
    assert pos.tolist() == [0] * 11 + [1] * 3 and precio[11] == 101


def test_lunes_entra_el_martes_y_sale_en_la_apertura():
    ses = [d.date() for d in pd.bdate_range("2019-01-01", periods=260)]
    c = pd.DataFrame({"AAPL": np.linspace(100, 130, 260)}, index=ses)
    o = c.copy()
    lunes = next(i for i in range(230, 260) if ses[i].weekday() == 0)
    o.iloc[lunes] = c.iloc[lunes] * 1.02
    noche, dia = r2.s3_lunes(o, c)
    assert np.flatnonzero(dia.AAPL).tolist() == [lunes + 1] and np.flatnonzero(noche.AAPL).tolist() == [lunes + 2]


def test_azar_no_gana():
    p = _panel(3, ("AAPL", "MSFT", "SPY"))
    rng = np.random.default_rng(1)
    n = 2300
    camino = 100 * np.exp(np.cumsum(rng.normal(0, 4e-4, n * 390 * 4))).reshape(n, 390, 4)
    q = mn.Panel("QQQ", np.array([d.date() for d in pd.bdate_range("2016-01-04", periods=n)]), camino[:, :, 0], camino.max(2),
                 camino.min(2), camino[:, :, -1], np.ones((n, 390)))
    s1 = r2.s1_bala(q, rng)
    (smash, a), (lunes, b) = r2.medir_smash(p), r2.medir_lunes(p)
    assert len(s1) > 100 and a > 50 and b > 10
    res, pasa = juzgar({"S1": (por_dia(s1), True), "S2": (smash, True), "S3": (lunes, True)})
    assert not any(pasa.values()) and all(abs(v["juicio"]["x"]) < 40 for v in res.values())
    assert abs(1e4 * (s1.x + s1.costo).mean()) < 6
    txt = r2.informe(res, pasa, {"S1": 1, "S2": 1, "S3": 1}, s1, [])
    assert " nan" not in txt and "+nan" not in txt and txt.count("no pasa") == 3
