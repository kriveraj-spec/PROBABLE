import numpy as np
import pandas as pd
import pytest

from herramientas import labfp2 as lab
from herramientas import operaciones as op


def barras(dias=60, semilla=1):
    r = np.random.default_rng(semilla)
    s = lab.mcal.get_calendar("NYSE").schedule("2021-11-01", "2022-12-31")
    s = s.loc[(s.market_close - s.market_open) == pd.Timedelta(hours=6.5)].iloc[:dias]
    filas, p = [], 100.0
    for a in s.market_open:
        for k in range(26):
            c = p * np.exp(r.normal(0, 1e-3))
            filas.append((a + k * pd.Timedelta(minutes=15), p, max(p, c) * 1.0002, min(p, c) * 0.9998, c, r.lognormal(10, 0.3), r.integers(50, 90)))
            p = c
    return pd.DataFrame(filas, columns=["timestamp", "open", "high", "low", "close", "volume", "trade_count"])


def huellas(b, semilla=2):
    r = np.random.default_rng(semilla)
    n = len(b)
    c = {q: r.normal(0, 0.1, n) for q in ("delta_rel", "cvd_corta", "cvd_larga", "vuelta", "absorcion", "deseq", "poc_pos",
                                          "sin_terminar", "grandes", "concentra", "parte_grandes")}
    return pd.DataFrame({**c, "apilados": r.integers(-1, 2, n), "divergencia": 0, "absorbe_ventas": r.random(n) < 0.1,
                         "absorbe_compras": False, "racha_compra": 1, "racha_venta": 0}, index=b.index)


def test_objetivos_a_mano_y_sin_cruzar_sesiones():
    b = lab.velas(barras())
    x = lab.rasgos(b, huellas(b))
    d = x.index[40][0]
    c = np.log(b.close.loc[d])
    f = x.loc[(d, 20)]
    assert f.f15 == pytest.approx(c[21] - c[20]) and f.f60 == pytest.approx(c[24] - c[20]) and f.ft == pytest.approx(c[25] - c[21])
    g = x.loc[(d, 19)]  # la entrada posible con dato gratis: dos velas después; en la última vela útil no hay
    assert g.fs == pytest.approx(c[25] - c[21]) and np.isnan(f.fs) and np.isnan(f.ys)
    assert f.yr == pytest.approx(np.log(np.log(b.high.loc[d][21:25].max()) - np.log(b.low.loc[d][21:25].min())))
    assert set(x.index.get_level_values(1)) == set(range(3, 21))


def test_los_rasgos_no_miran_el_futuro():
    b = lab.velas(barras())
    l = huellas(b)
    x = lab.rasgos(b, l)
    d = b.index.unique(0)[40]
    otro = b.copy()
    tarde = (b.index.get_level_values(0) > d) | ((b.index.get_level_values(0) == d) & (b.index.get_level_values(1) > 10))
    otro.loc[tarde, ["open", "high", "low", "close"]] *= 1.3
    otro.loc[tarde, ["volume", "trade_count"]] *= 5
    y = lab.rasgos(otro, l)
    cols = sorted(set(lab.PRECIO + lab.HUELLA + lab.RANGO + lab.RANGO_HUELLA))
    pd.testing.assert_frame_equal(x.loc[(d, slice(3, 10)), cols], y.loc[(d, slice(3, 10)), cols])


def test_lecturas_no_miran_el_futuro_dentro_de_la_sesion():
    r = np.random.default_rng(3)
    abre = pd.Timestamp("2022-03-01 14:30", tz="UTC")
    n = 20000
    t = abre.tz_localize(None) + pd.to_timedelta(np.sort(r.random(n)) * 6.5 * 3600, unit="s")
    d = pd.DataFrame({"t": t, "precio": np.round(400 + np.cumsum(r.normal(0, 0.01, n)), 2), "cantidad": r.lognormal(4, 1, n),
                      "lado": r.choice([-1, 1], n)})
    a = lab.lecturas_sesion(d, abre, 0.001)
    corte = abre.tz_localize(None) + pd.Timedelta(minutes=150)
    e = d.assign(precio=d.precio.where(d.t < corte, d.precio + 5), cantidad=d.cantidad.where(d.t < corte, d.cantidad * 9))
    pd.testing.assert_frame_equal(a.iloc[:10], lab.lecturas_sesion(e, abre, 0.001).iloc[:10])


@pytest.mark.parametrize("efecto", [0.0, 0.004])
def test_azar_no_pasa_y_un_efecto_plantado_se_ve(efecto):
    datos = {}
    for i, a in enumerate(lab.ACTIVOS):
        crudo = barras(280, i)
        b = lab.velas(crudo)
        l = huellas(b, 10 + i)
        if efecto:  # el delta de una vela empuja la siguiente
            empuje = (l.delta_rel.groupby(level=0).shift().fillna(0) * efecto).cumsum()
            for c in ("open", "high", "low", "close"):
                b[c] = b[c] * np.exp(empuje if c != "open" else empuje.shift(fill_value=0))
            b["high"], b["low"] = b[["open", "close", "high"]].max(axis=1), b[["open", "close", "low"]].min(axis=1)
        datos[a] = lab.rasgos(b, l)
    e, _ = lab.juzgar(datos)
    assert (lab.mejora(e, "y15")["p"] < 0.001) == bool(efecto)


def test_muestra_repartida_y_sin_datos_sellados():
    dias = pd.bdate_range("2016-01-04", "2024-12-31")
    m = lab.muestra(dias, 300)
    assert len(m) == len(set(m)) == 600 and sum(d < pd.Timestamp(lab.CORTE) for d in m) == 300
    assert {d.year for d in m[:60]} == set(range(2016, 2025)) and max(m).year == 2024


def test_espera_cuando_alpaca_avisa_del_limite(monkeypatch):
    class R:
        def __init__(self, c):
            self.status_code = c
    codigos, sueno = [429, 429, 200], []
    monkeypatch.setattr(op.requests, "get", lambda *a, **k: R(codigos.pop(0)))
    monkeypatch.setattr(op.time, "sleep", sueno.append)
    monkeypatch.setattr(op, "PACIENCIA", 5)
    assert op.consultar("x").status_code == 200 and sueno == [60.0, 60.0]
    codigos[:] = [429]
    monkeypatch.setattr(op, "PACIENCIA", 0)  # en vivo no se espera: el aviso sube como siempre
    assert op.consultar("x").status_code == 429 and len(sueno) == 2


def test_una_sesion_caida_no_tumba_el_resto(monkeypatch, tmp_path):
    dias = pd.to_datetime(["2024-01-02", "2024-01-03"])
    b = pd.concat({d: pd.DataFrame({"abre": pd.Timestamp(d, tz="UTC") + pd.Timedelta(hours=14.5), "high": 101.0,
                                    "low": 99.0, "close": 100.0}, index=range(26)) for d in dias}, names=["dia", "k"])

    def cae(*a):
        raise op.requests.HTTPError("429")
    monkeypatch.setattr(op, "acciones", cae)
    assert lab.bajar({a: b for a in lab.ACTIVOS}, [dias[1]], tmp_path, float("inf")) == {}
    assert not list(tmp_path.iterdir())
