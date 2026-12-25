import numpy as np
import pytest

from probable import footprint as fp

T0 = np.datetime64("2024-01-02T00:00:00", "ns")


def armar(ops, paso=1.0, velas=1, **k):
    """ops: (segundo, precio, cantidad, lado)."""
    s, p, q, d = (np.array(x) for x in zip(*ops))
    return fp.construir(T0 + (s * 10**9).astype("timedelta64[ns]"), p, q, d, paso, T0, velas, **k)


def test_celdas_delta_y_extremos_a_mano():
    h = armar([(0, 10.2, 5, 1), (1, 11.5, 2, -1), (2, 10.7, 4, -1), (900, 12.0, 1, 1)], velas=2, grande=50)
    assert h.piso.tolist() == [10, 11, 12]
    assert h.compra.tolist() == [[5, 0, 0], [0, 0, 1]]
    assert h.venta.tolist() == [[4, 2, 0], [0, 0, 0]]
    assert h.ohlc[0].tolist() == [10.2, 11.5, 10.2, 10.7]
    assert (h.delta_max[0], h.delta_min[0]) == (5, -1)
    assert h.grandes[0].tolist() == [5, 0]
    l = fp.lecturas(h)
    assert l.delta.tolist() == [-1, 1] and l.cvd.tolist() == [-1, 0]
    assert l.poc.iloc[0] == 10.5


def test_regla_tick_y_lee_ready():
    assert fp.regla_tick(np.array([10, 10, 11, 11, 10, 10])).tolist() == [0, 0, 1, 1, -1, -1]
    # Compra al ask, venta al bid y una justo en el medio que decide el tick.
    assert fp.lee_ready([10.02, 10.0, 10.01], [10.0] * 3, [10.02] * 3).tolist() == [1, -1, 1]
    assert fp.lee_ready([10.0, 10.1], [np.nan] * 2, [np.nan] * 2).tolist() == [0, 1]


def test_lado_desconocido_se_reparte():
    h = armar([(0, 10, 4, 0)])
    assert h.compra.sum() == h.venta.sum() == 2


def test_desequilibrio_diagonal_y_zona_apilada():
    ops = [(i, 10 + i, q, d) for i in range(5) for q, d in ((9, 1), (1, -1))]
    ops = [(k, p, q, d) for k, (_, p, q, d) in enumerate(ops)]
    h = armar(ops)
    dc, dv = fp.desequilibrios(h)
    assert dc[0].tolist() == [False, True, True, True, True] and not dv.any()
    l = fp.lecturas(h).iloc[0]
    assert l.apilados == 1 and l.racha_compra == 4 and l.zona_compra == 11


def test_absorcion_de_ventas():
    h = armar([(0, 14, 1, 1), (1, 10, 9, -1), (2, 10.5, 2, 1), (3, 18, 1, 1)])
    l = fp.lecturas(h)
    assert l.absorbe_ventas.iloc[0] and not l.absorbe_compras.iloc[0] and l.absorcion.iloc[0] > 0
    assert "absorbió esas ventas" in fp.frases(l)[0]


def test_espejo_cambia_el_signo_de_las_lecturas():
    """Invertir precio y lado debe dar las mismas lecturas con el signo contrario."""
    rng = np.random.default_rng(3)
    n = 6000
    t = T0 + np.sort(rng.integers(0, 40 * 900 * 10**9, n)).astype("timedelta64[ns]")
    # Precios en el centro del nivel para que el espejo no cambie de fila.
    p = 500.5 + np.round(np.cumsum(rng.normal(0, 0.4, n)))
    q, d = rng.exponential(1, n), rng.choice([-1, 1], n)
    a = fp.lecturas(fp.construir(t, p, q, d, 1.0, T0, 40, grande=1000))
    # El tamaño «grande» se mide en valor: en el espejo se fija por cantidad equivalente, así que no se compara.
    b = fp.lecturas(fp.construir(t, 1001 - p, q, -d, 1.0, T0, 40))
    for c in ("delta_rel", "cvd_corta", "cvd_larga", "vuelta", "absorcion", "deseq", "apilados", "divergencia",
              "poc_pos", "sin_terminar"):
        np.testing.assert_allclose(a[c], -b[c], atol=1e-9, err_msg=c)


def test_no_mira_el_futuro():
    rng = np.random.default_rng(5)
    n = 4000
    s = np.sort(rng.integers(0, 20 * 900 * 10**9, n)).astype("timedelta64[ns]")
    p, q, d = 100 + np.cumsum(rng.normal(0, 0.05, n)), rng.exponential(1, n), rng.choice([-1, 1], n)
    todo = fp.lecturas(fp.construir(T0 + s, p, q, d, 0.1, T0, 20))
    m = s < np.timedelta64(10 * 900 * 10**9, "ns")
    corto = fp.lecturas(fp.construir((T0 + s)[m], p[m], q[m], d[m], 0.1, T0, 10))
    for c in corto.columns.drop(["poc"]):
        np.testing.assert_allclose(todo[c].iloc[:10].astype(float), corto[c].astype(float), atol=1e-9, err_msg=c)


def test_area_de_valor_y_paso():
    a, p, b = fp.area_valor(np.array([1, 2, 10, 5, 1, 1.0]))
    assert (a, p, b) == (2, 2, 3)
    assert fp.paso_redondo(140) == 10 and fp.paso_redondo(0.3) == pytest.approx(0.05)
    assert fp.paso_redondo(0.01, minimo=0.01) == 0.01


def test_vela_vacia_y_desorden():
    h = armar([(0, 10, 1, 1)], velas=3)
    l = fp.lecturas(h)
    assert np.isnan(l.delta_rel.iloc[1]) and fp.frases(l) == ["No hubo operaciones en esta vela."]
    with pytest.raises(ValueError):
        armar([(5, 10, 1, 1), (1, 10, 1, 1)])


def test_recien_abierta_la_bolsa_no_habla_de_tendencia():
    def hay(n):
        return any("dominan" in f for f in fp.frases(fp.lecturas(fp.construir(
            np.datetime64("2026-01-02T00:00") + np.arange(n) * np.timedelta64(15, "m"), np.full(n, 100.0), np.full(n, 5.0),
            np.ones(n, int), 1.0, np.datetime64("2026-01-02T00:00"), n, 15))))
    assert not hay(3) and hay(4)
