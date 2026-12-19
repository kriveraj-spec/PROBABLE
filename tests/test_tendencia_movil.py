import numpy as np
import pandas as pd

from probable import tendencia_movil as tm


def _barras(precios: dict[str, np.ndarray]) -> pd.DataFrame:
    fechas = pd.bdate_range("2016-01-04", periods=len(next(iter(precios.values()))), tz="America/New_York")
    filas = []
    for a, c in precios.items():
        o = np.r_[c[0], c[:-1]]
        filas.append(pd.DataFrame({"symbol": a, "timestamp": (fechas + pd.Timedelta(hours=9, minutes=30)).tz_convert("UTC"),
                                   "open": o, "high": np.maximum(o, c) * 1.002, "low": np.minimum(o, c) * 0.998, "close": c}))
    return pd.concat(filas, ignore_index=True)


def test_stop_movil_sale_tras_el_giro():
    # sube 100 días, luego cae: entra largo por ruptura y sale poco después del giro, nunca antes de la entrada
    c = np.r_[np.full(30, 100.0), np.linspace(100, 150, 100), np.linspace(150, 120, 40)]
    o = np.r_[c[0], c[:-1]]
    atr = np.full(len(c), 1.0)
    s = np.zeros(len(c), int)
    s[40] = 1
    dia, ops = tm.recorrer(o, c, atr, s, 2.0, 0.0)
    assert len(ops) == 1
    i0, t, d, neto = ops[0]
    assert i0 == 41 and d == 1
    assert 130 <= t <= 135  # el giro está en el día 130; sale en uno o dos días
    assert neto > 0.2
    assert dia[:41].sum() == 0  # nada antes de la apertura de entrada


def test_sin_mirar_el_futuro():
    rng = np.random.default_rng(1)
    c = {a: 100 * np.exp(np.cumsum(rng.normal(0, 0.01, 400))) for a in ("AAA", "BBB")}
    p = tm.paneles(_barras(c))
    r = tm.VARIANTES[0]
    base = tm.cartera(p, r).diario
    # cambiar el futuro desde el día 300 no cambia nada hasta el día 300
    c2 = {a: np.r_[v[:300], v[300:] * 1.5] for a, v in c.items()}
    otro = tm.cartera(tm.paneles(_barras(c2)), r).diario
    pd.testing.assert_series_equal(base.iloc[:300], otro.iloc[:300])


def test_placebo_imita_la_tasa_de_entradas():
    rng = np.random.default_rng(2)
    tendencia = np.r_[np.linspace(0, 0.6, 500), np.linspace(0.6, 0.0, 500)]
    c = {a: 100 * np.exp(tendencia + np.cumsum(rng.normal(0, 0.01, 1000))) for a in ("AAA", "BBB", "CCC")}
    p = tm.paneles(_barras(c))
    r = tm.VARIANTES[0]
    real = tm.cartera(p, r)
    azar = [tm.cartera(p, r, placebo=np.random.default_rng(s), guia=real.ops) for s in range(8)]
    n_real, n_azar = len(real.ops), np.mean([len(x.ops) for x in azar])
    assert n_real > 5
    assert 0.6 * n_real < n_azar < 1.6 * n_real


def test_tendencia_limpia_gana():
    rng = np.random.default_rng(3)
    c = {a: 100 * np.exp(np.cumsum(rng.normal(0.002, 0.008, 600))) for a in ("AAA", "BBB")}
    res = tm.cartera(tm.paneles(_barras(c)), tm.VARIANTES[0])
    assert res.diario.sum() > 0
    assert (res.ops.dir > 0).mean() > 0.7


def test_filtros_limpia_vs_zigzag():
    n = 300
    rng = np.random.default_rng(5)
    limpia = 100 * np.exp(np.linspace(0, 0.5, n) + rng.normal(0, 0.002, n))
    zigzag = 100 * np.exp(np.linspace(0, 0.5, n) + 0.08 * np.sin(np.arange(n)) + rng.normal(0, 0.002, n))
    p = tm.paneles(_barras({"LIM": limpia, "ZIG": zigzag}))
    for f in ("eficiencia", "r2"):
        s, _ = tm.senales(p, tm.Regla(20, 3.0, False, filtro=f))
        assert (s["LIM"] > 0).sum() > (s["ZIG"] > 0).sum()
        assert (s < 0).sum().sum() == 0
    base, _ = tm.senales(p, tm.Regla(20, 3.0, False))
    calma, _ = tm.senales(p, tm.Regla(20, 3.0, False, filtro="eficiencia+calma"))
    assert ((calma != 0) <= (base != 0)).all().all()  # un filtro solo quita señales


def test_filtros_sin_mirar_el_futuro():
    rng = np.random.default_rng(6)
    c = {a: 100 * np.exp(np.cumsum(rng.normal(0, 0.01, 400))) for a in ("AAA", "BBB")}
    r = tm.Regla(20, 3.0, False, filtro="r2+calma")
    s1, _ = tm.senales(tm.paneles(_barras(c)), r)
    c2 = {a: np.r_[v[:300], v[300:] * 1.4] for a, v in c.items()}
    s2, _ = tm.senales(tm.paneles(_barras(c2)), r)
    pd.testing.assert_frame_equal(s1.iloc[:300], s2.iloc[:300])
