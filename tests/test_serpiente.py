import numpy as np
import pandas as pd

from herramientas import labdb2
from probable import dibujante as db
from probable import ojos
from probable import serpiente as sp
from tests.test_ojos import barras

S = {n: j for j, n in enumerate(sp.SERPIENTE[:-3])}


def test_serpiente_que_sube_con_altos_y_bajos():
    pata = [np.linspace(a, b, 11)[1:] for a, b in ((0, 10), (10, 6), (6, 16), (16, 12), (12, 22))]
    c = np.concatenate([[0.0], *pata])
    f = sp.serpiente(c, np.ones(len(c)))
    x = f[-1]
    assert x[S["sentido"]] == 1 and x[S["escalera"]] == 2
    np.testing.assert_allclose([x[S["tramo"]], x[S["t1"]], x[S["altos"]], x[S["bajos"]]], [10, -4, 6, 6])
    np.testing.assert_allclose([x[S["al_alto"]], x[S["al_bajo"]]], [0, 22])
    y = sp.serpiente(-c, np.ones(len(c)))[-1]
    assert y[S["sentido"]] == -1 and y[S["escalera"]] == -2
    assert f[11][S["sentido"]] == 1 and f[20][S["sentido"]] == -1  # el giro solo cuenta tras alejarse GIRO del alto


def test_ver_no_mira_el_futuro():
    p = ojos.panel(barras(260, 3), "AAA")
    corto = ojos.panel(barras(260, 3), "AAA")
    n = 200
    for x in ("fechas", "o", "h", "lo", "c", "v", "vw", "velas_dia"):
        setattr(corto, x, getattr(corto, x)[:n])
    prf = ojos.perfil([p], "2030-01-01")
    a, b = sp.ver(p, prf).iloc[:n], sp.ver(corto, prf)
    pd.testing.assert_frame_equal(a.reset_index(drop=True), b)


def test_mismo_grafico_solo_recuerda_lo_terminado_del_mismo_activo():
    n = 600
    g = np.random.default_rng(0)
    t = pd.DataFrame(g.normal(size=(2 * n, len(sp.FIGURA))), columns=sp.COLUMNAS_FIGURA)
    t["activo"], t["pendiente"], t["sin_figura"] = ["A"] * n + ["B"] * n, 1.0, False
    dia = np.tile(np.arange(n), 2)
    y = g.integers(0, db.DIBUJOS, 2 * n)
    e = sp.mismo_grafico(t, y, dia, dia + 21, np.ones(2 * n, bool))
    assert not e[:sp.MINIMO].any() and e[n - 1].any()
    otro = y.copy()
    otro[n:] = 0  # cambia B entero y lo que A aún no podía saber
    otro[450:n] = 0
    np.testing.assert_array_equal(e[:450], sp.mismo_grafico(t, otro, dia, dia + 21, np.ones(2 * n, bool))[:450])


def test_empujes_encuentra_el_rumbo_y_no_inventa():
    voc = db.vocabulario(np.cumsum(np.random.default_rng(0).normal(0, 0.2, (3000, 21)), axis=1).astype(np.float32), 1)
    g = np.random.default_rng(1)
    x = g.normal(size=(20_000, 3))
    base = np.zeros((len(x), db.DIBUJOS))
    p = db._blando(0.5 * x[:, [0]] * sp._direcciones(voc)[0])
    y = (p.cumsum(axis=1) > g.random((len(x), 1))).argmax(axis=1)
    b = sp.empujes(x, y, base, voc, 1)["b"]
    assert 0.4 < b[0, 0] < 0.55 and np.abs(b[1:]).max() < 0.05 and abs(b[0, 1]) < 0.05


def test_mes_a_mano():
    p = ojos.panel(barras(200, 1), "AAA")
    prf = ojos.perfil([p], "2030-01-01")
    r, c, i = db.recorridos(p, prf, "mes"), np.log(p.c[:, -1]), 120
    np.testing.assert_allclose(r["z"][i] * r["s"][i], c[i + 1:i + 22] - c[i], atol=1e-7)
    assert r["fin"][i] == i + 21 and np.isnan(r["z"][-21:]).any(axis=1).all()


def test_prueba_entera_en_pequeno(monkeypatch, tmp_path):
    paneles = [ojos.panel(barras(500, i, "2019-06-03"), a) for i, a in enumerate(["SPY", "AAA", "BBB"])]
    for p in paneles:
        p.fechas = pd.DatetimeIndex(pd.date_range("2016-01-04", "2024-12-20", periods=len(p.fechas)).normalize())
    rs = labdb2.todo(paneles, vueltas=1)
    for r in rs.values():
        for p in r["ps"].values():
            np.testing.assert_allclose(p.sum(axis=1), 1, rtol=1e-4)
        assert (r["v"]["t"].fecha >= labdb2.CORTE).all()
    L = "\n".join(labdb2.escribir(rs))
    assert "Prácticas a ciegas" in L and "La serpiente" in L and L.count("| H4 |") == 2
    monkeypatch.setattr(labdb2, "PRACTICA", tmp_path / "p.csv.gz")
    labdb2.exportar(rs)
    h = pd.read_csv(tmp_path / "p.csv.gz")
    assert set(h.activo) == {"SPY"} and set(h.plazo) == {"semana", "mes"} and h.fecha.min() >= labdb2.CORTE
