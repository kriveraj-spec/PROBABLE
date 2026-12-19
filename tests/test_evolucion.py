import json

import numpy as np
import pandas as pd

from probable import evolucion as ev
from probable import tendencia_movil as tm
from tests.test_tendencia_movil import _barras


def _datos(cambio_futuro: float = 1.0, n: int = 1900):
    rng = np.random.default_rng(0)
    c = {a: 100 * np.exp(np.cumsum(rng.normal(0.0003, 0.012, n))) for a in ("SPY", "AAA", "BBB", "CCC")}
    if cambio_futuro != 1.0:
        c = {a: np.r_[v[:1500], v[1500:] * cambio_futuro] for a, v in c.items()}
    b = _barras(c)
    b["timestamp"] = b.timestamp - (b.timestamp.min() - pd.Timestamp("2016-01-04 14:30", tz="UTC"))
    return ev.construir(tm.paneles(b))


def test_piezas_sin_mirar_el_futuro():
    d1, d2 = _datos(), _datos(1.5)
    np.testing.assert_array_equal(d1.genes[:, :1500], d2.genes[:, :1500])
    np.testing.assert_array_equal(d1.compuertas[:, :1500], d2.compuertas[:, :1500])
    # el retorno de la fila t es apertura t+1 → t+2: solo cambia cerca del corte
    np.testing.assert_allclose(d1.ret[:1497], d2.ret[:1497])


def test_evoluciona_y_continua(monkeypatch):
    monkeypatch.setattr(ev, "ACTIVOS_POR_MUNDO", 3)
    monkeypatch.setattr(ev, "POBLACION", 30)
    monkeypatch.setattr(ev, "MIN_EVALS", 2)
    d = _datos()
    base = ev.deriva(d)
    a = ev.Evolucion(1)
    for _ in range(6):
        a.paso(d, base)
    b = ev.Evolucion.de_dict(json.loads(json.dumps(a.a_dict())))
    a.paso(d, base)
    b.paso(d, base)
    assert a.historia[-1] == b.historia[-1]  # continuar desde el estado guardado da lo mismo
    s = a.salon(5)
    assert len(s) == 5
    pos = ev.conjunto(s, d)
    assert pos.min() >= -1 and pos.max() <= 1
    assert all(len(e["genes"]) <= ev.MAX_GENES and 1 <= e["umbral"] <= len(e["genes"]) for e in a.poblacion)


def test_siempre_comprado_da_cero_sobre_la_deriva():
    d = _datos()
    largo = np.ones_like(d.ret)
    sobre = ev.neto(largo, d) - ev.deriva(d)
    # solo paga el costo de entrar una vez
    assert abs(sobre[1:].sum()) < 1e-6  # float32
