import numpy as np

from probable import lineas


def _serie(n=300, semilla=1):
    rng = np.random.default_rng(semilla)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.004, n)))
    o = np.r_[c[0], c[:-1]]
    h = np.maximum(o, c) * (1 + rng.uniform(0, 0.002, n))
    lo = np.minimum(o, c) * (1 - rng.uniform(0, 0.002, n))
    return o, h, lo, c


def test_linea_bajista_rota_da_compra_con_objetivo_medido():
    # Dos máximos que bajan (110 → 105), caída a 95 y ruptura de la línea
    c = np.array([100, 104, 108, 110, 108, 104, 100, 98, 99, 101, 103, 105, 103, 100, 97, 95, 96, 97, 99, 102, 104,
                  106], float)
    h, lo, o = c + 0.5, c - 0.5, np.r_[c[0], c[:-1]]
    ops = [x for x in lineas.senales(o, h, lo, c, desde=5) if x.figura == "linea_tendencia"]
    assert ops and ops[0].dir == 1
    assert ops[0].objetivo > c[ops[0].k] and ops[0].stop < c[ops[0].k]


def test_sin_mirar_adelante():
    o, h, lo, c = _serie()
    base = [(x.k, x.figura, x.dir) for x in lineas.senales(o, h, lo, c) if x.k <= 200]
    o2, h2, lo2, c2 = (a.copy() for a in (o, h, lo, c))
    for a in (o2, h2, lo2, c2):
        a[201:] *= 1.07
    otra = [(x.k, x.figura, x.dir) for x in lineas.senales(o2, h2, lo2, c2) if x.k <= 200]
    assert base == otra


def test_ejecutar_stop_antes_que_objetivo_en_la_misma_vela():
    o = np.array([100, 100, 100.0])
    h = np.array([100, 103, 100.0])
    lo = np.array([100, 97, 100.0])
    c = np.array([100, 100, 100.0])
    g, motivo = lineas.ejecutar(o, h, lo, c, 0, 1, 102, 98, 2)
    assert motivo == "stop" and np.isclose(g, -0.02)


def test_ejecutar_objetivo():
    o = np.array([100, 100, 101.0])
    h = np.array([100, 101, 103.0])
    lo = np.array([100, 99.5, 100.5])
    c = np.array([100, 100.5, 102.0])
    g, motivo = lineas.ejecutar(o, h, lo, c, 0, 1, 102, 98, 2)
    assert motivo == "objetivo" and np.isclose(g, 0.02)
