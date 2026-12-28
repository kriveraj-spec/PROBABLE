import numpy as np
import pandas as pd
import pytest

from herramientas import labdb1
from probable import dibujante as db
from probable import ojos
from tests.test_ojos import barras


@pytest.fixture(scope="module")
def mundo():
    paneles = [ojos.panel(barras(200, i), a) for i, a in enumerate(["SPY", "AAA", "BBB"])]
    prf = ojos.perfil(paneles, "2030-01-01")
    return paneles, prf, db.tabla(paneles, prf)


def test_recorrido_a_mano(mundo):
    paneles, prf, _ = mundo
    p, i, k = paneles[1], 120, 11
    c = np.log(p.c)
    r = db.recorridos(p, prf, "dia")
    j = np.flatnonzero((r["i"] == i) & (r["k"] == k))[0]
    np.testing.assert_allclose(r["z"][j] * r["s"][j], np.r_[c[i, k + 1:], c[i + 1, :k + 1]] - c[i, k], atol=1e-7)
    noche = np.log(p.o[i + 1, 0]) - c[i, -1]
    np.testing.assert_allclose(r["zn"][j] * r["s"][j], np.r_[np.zeros(25 - k), np.full(k + 1, noche)], atol=1e-7)
    r = db.recorridos(p, prf, "semana")
    np.testing.assert_allclose(r["z"][i] * r["s"][i], (c[i + 1:i + 6][:, db.PUNTOS_SEMANA] - c[i, -1]).ravel(), atol=1e-7)
    assert r["fin"][i] == i + 5


@pytest.mark.parametrize("k", db.HORAS)
def test_no_mira_el_futuro(mundo, k):
    """Cambiar lo que viene después de la hora no mueve ni los rasgos ni el movimiento normal."""
    prf = mundo[1]
    b = barras(80)
    corte = b.timestamp.iloc[-26 * 6 + k]
    otro = b.copy()
    otro.loc[otro.timestamp > corte, ["open", "high", "low", "close", "volume"]] *= 1.2
    fecha = corte.normalize().tz_localize(None)
    filas, eses = [], []
    for x in (b, otro):
        p = ojos.panel(x, "SPY")
        t = db.tabla([p], prf)
        filas.append(t.loc[(t.fecha == fecha) & (t.k == k), db.RASGOS].to_numpy())
        for plazo in db.PLAZOS:
            r = db.recorridos(p, prf, plazo)
            eses.append(r["s"][(p.fechas[r["i"]] == fecha) & (r["k"] == k)])
    assert len(filas[0]) == 1
    np.testing.assert_allclose(filas[0], filas[1], rtol=1e-5)
    np.testing.assert_allclose(np.concatenate(eses[:2]), np.concatenate(eses[2:]))


def test_junta_cada_momento_con_su_futuro(mundo):
    paneles, prf, t = mundo
    d = db.con_futuro(t, paneles, prf, "dia")
    r = db.recorridos(paneles[2], prf, "dia")
    j = np.flatnonzero((d["t"].activo == "BBB").to_numpy())[50]
    f = d["t"].iloc[j]
    x = np.flatnonzero((r["i"] == f.i) & (r["k"] == f.k))[0]
    np.testing.assert_allclose(d["z"][j], r["z"][x])
    assert (d["fin"] > d["dia"]).all() and not d["spy"][(d["t"].activo == "SPY").to_numpy()].any()


def test_vocabulario_ordenado_y_nombres():
    z = np.cumsum(np.random.default_rng(0).normal(0, 26**-0.5, (4000, 26)), axis=1).astype(np.float32)
    voc = db.vocabulario(z, 1)
    assert voc.shape == (db.DIBUJOS, 26) and (np.diff(voc[:, -1]) >= 0).all()
    assert (db.cual(voc, voc) == np.arange(db.DIBUJOS)).all()
    x = np.linspace(0, 1, 26)
    assert db.nombre(x * 0) == "casi quieto" and db.nombre(2 * x) == "sube fuerte" and db.nombre(-x) == "baja"
    assert db.nombre(np.sin(np.pi * x)) == "sube y devuelve"


def test_parecido_y_causas():
    x = np.linspace(0, 1, 26)[None]
    assert db.parecido(x, x)[0] == 1 and db.parecido(x + 1, x)[0] == 0
    cero = np.zeros_like(x)
    noche = np.where(np.arange(26) >= 10, 2.0, 0.0)[None]
    for real, zn, spy, espera in ((x + noche, noche, cero, "noche"), (x - 2 * x**2, cero, -2 * x**2, "mercado"),
                                  (2.5 * x, cero, cero, "tamano"), (-x, cero, cero, "rumbo"), (x + 2 * np.sin(20 * x), cero, cero, "propio")):
        assert db.causas(real, x, zn, spy, np.ones(1))[0][0] == espera


def test_aprendiz_solo_aprende_de_lo_ya_conocido_y_mejora():
    voc = db.vocabulario(np.cumsum(np.random.default_rng(0).normal(0, 0.2, (2000, 26)), axis=1).astype(np.float32), 1)
    n = 200
    y = np.full(n, 3)  # siempre sale el mismo dibujo y los expertos no lo saben
    d = {"z": voc[y], "dia": np.arange(n), "fin": np.arange(n) + 2, "t": pd.DataFrame({"activo": ["A"] * n})}
    ps = {"frecuencia": np.full((n, db.DIBUJOS), 1 / db.DIBUJOS, np.float32)}
    q = db.recorrer(db.Aprendiz(voc, ("frecuencia",), "frecuencia", 0.1, 0.0), d, ps, voc)
    np.testing.assert_allclose(q[:3], 1 / db.DIBUJOS, rtol=1e-5)  # el primer resultado se conoce al final de la sesión 2
    assert q[3, 3] > 1 / db.DIBUJOS and q[-1, 3] > 0.5
    quieto = db.recorrer(db.Aprendiz(voc, ("frecuencia",), "frecuencia", 0.1, 0.0), d, ps, voc, corregir=False)
    np.testing.assert_allclose(quieto, 1 / db.DIBUJOS, rtol=1e-5)


def test_prueba_entera_en_pequeno(monkeypatch, tmp_path):
    """Corre de punta a punta con precios al azar y deja el informe y lo aprendido."""
    paneles = [ojos.panel(barras(300, i, "2019-06-03"), a) for i, a in enumerate(["SPY", "AAA", "BBB"])]
    for p in paneles:  # estira el calendario para cubrir 2016–2024 con pocas sesiones
        p.fechas = pd.DatetimeIndex(pd.date_range("2016-01-04", "2024-12-20", periods=len(p.fechas)).normalize())
    monkeypatch.setattr(labdb1, "CALIBRACION", tmp_path / "c.json")
    rs, prf = labdb1.todo(paneles, vueltas=1)
    for r in rs.values():
        for p in r["ps"].values():
            np.testing.assert_allclose(p.sum(axis=1), 1, rtol=1e-4)
        assert (r["v"]["t"].fecha >= labdb1.CORTE).all()
    L = "\n".join(labdb1.escribir(rs))
    assert "| H4 |" in L and "Qué falló" in L
    labdb1.guardar(rs, prf)
    assert (tmp_path / "c.json").stat().st_size > 10_000
    monkeypatch.setattr(labdb1, "HISTORIA", tmp_path / "h.csv.gz")
    labdb1.exportar(rs)
    h = pd.read_csv(tmp_path / "h.csv.gz")
    assert set(h.activo) == {"SPY"} and h.fecha.min() >= labdb1.CORTE and h.sube.between(0, 1).all()
