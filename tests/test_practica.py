"""Práctica (LAB-PR1): no mira el futuro, aprende lo plantado y no inventa acierto donde solo hay ruido."""

import json
from datetime import date

import numpy as np
import pandas as pd
import pytest

from herramientas import cuentas as hc
from herramientas import practica as hp
from probable import practica as pr

ACTIVOS = (*pr.ACCIONES, *pr.FONDOS)
GRUPO = np.array([0] * len(pr.ACCIONES) + [1] * len(pr.FONDOS))


def _datos(S=260, sigue=0.0, semilla=0, corta=None):
    rng = np.random.default_rng(semilla)
    A = len(ACTIVOS)
    r = rng.normal(0, 0.003, (S, pr.VELAS, A)) + rng.normal(0, 0.002, (S, pr.VELAS, 1))
    r[:, 2:] += sigue * np.sign(r[:, :2].sum(1, keepdims=True))
    ci = 100 * np.exp(np.cumsum(r.reshape(-1, A), 0)).reshape(S, pr.VELAS, A)
    ap = np.concatenate([np.full((1, A), 100.0), ci.reshape(-1, A)[:-1]]).reshape(S, pr.VELAS, A)
    mx, mn, vol = np.maximum(ap, ci) * 1.0005, np.minimum(ap, ci) * 0.9995, rng.uniform(1, 9, ap.shape)
    if corta is not None:
        for x in (ap, ci, mx, mn, vol):
            x[corta, 7:] = np.nan
    return pr.Datos([f"{i:04d}" for i in range(S)], ACTIVOS, GRUPO, ap, ci, mx, mn, vol)


def test_rasgos_y_predicciones_no_miran_el_futuro():
    d, e = _datos(260), _datos(260)
    rng = np.random.default_rng(9)
    for x in (e.ap, e.ci, e.mx, e.mn, e.vol):
        x[230, 6:] *= rng.uniform(0.5, 2, x[230, 6:].shape)
        x[231:] *= rng.uniform(0.5, 2, x[231:].shape)
    Xd, Xe = pr.rasgos(d), pr.rasgos(e)
    np.testing.assert_allclose(Xd[:230], Xe[:230])
    np.testing.assert_allclose(Xd[230, :2], Xe[230, :2])  # 10:30 y 12:30 no ven la vela que empieza a las 12:30
    Pd, Pe = (pr.practicar(X, pr.verdad(x, pr.resultados(x)))[0] for X, x in ((Xd, d), (Xe, e)))
    np.testing.assert_allclose(Pd[:230], Pe[:230])
    np.testing.assert_allclose(Pd[230, :2], Pe[230, :2])
    assert np.isfinite(Pd[30:, 0]).all()


def test_las_herramientas_leen_su_vela_y_no_la_de_hoy_en_diario():
    d = _datos(230, corta=220)
    G = pr.graficos(d)
    n, a = len(pr.GRAFICOS), 5
    assert G.shape[-1] == len(pr.HERRAMIENTAS) and (np.abs(G) <= 1).all()
    assert (np.abs(G[210:]).sum((0, 1, 2)) > 0).sum() > 0.8 * len(pr.HERRAMIENTAS)
    b, hay = pr._marco(*(x[..., a].reshape(-1) for x in (d.ap, d.mx, d.mn, d.ci, d.vol)))
    corte = int(hay[: 225 * pr.VELAS + 6].sum())  # hasta la vela que cierra a las 12:30 de la sesión 225
    np.testing.assert_array_equal(G[225, 1, a, :n], pr.leer_grafico(b.iloc[:corte])[-1])
    np.testing.assert_array_equal(G[225, 0, a, n:], G[225, 2, a, n:])


def test_resultados_a_mano_y_sesion_corta():
    d = _datos(40, corta=30)
    R = pr.resultados(d)
    assert R[25, 0, 3, 0] == pytest.approx(d.ap[25, 4, 3] / d.ap[25, 2, 3] - 1)
    assert R[25, 1, 3, 1] == pytest.approx(d.ci[25, 12, 3] / d.ap[25, 6, 3] - 1)
    assert R[25, 2, 3, 3] == pytest.approx(d.ap[28, 10, 3] / d.ap[25, 10, 3] - 1)
    assert R[30, 0, 3, 1] == pytest.approx(d.ci[30, 6, 3] / d.ap[30, 2, 3] - 1) and np.isnan(R[30, 2]).all()
    assert np.isnan(R[-1, :, :, 2:]).all()


def test_aprende_lo_plantado_y_no_inventa():
    for sigue, bajo, alto in ((0.0006, 0.54, 0.75), (0.0, 0.485, 0.515)):
        d = _datos(400, sigue)
        Y = pr.verdad(d, pr.resultados(d))
        P, m = pr.practicar(pr.rasgos(d), Y)
        h = pr.PLAZOS.index("cierre")
        for q in range(2):
            v = np.isfinite(P[150:, 0, :, h, q]) & np.isfinite(Y[150:, 0, :, h, q])
            acierto = (np.sign(P[150:, 0, :, h, q] - 0.5) == Y[150:, 0, :, h, q])[v].mean()
            assert bajo < acierto < alto, (sigue, q, acierto)
        otro = pr.Maestro.desde(m.estado())
        np.testing.assert_allclose(otro.pesos(), m.pesos(), atol=1e-4)


def _barras(s, activos, semilla=4):
    rng = np.random.default_rng(semilla)
    filas = []
    for a in activos:
        p = 100.0
        for ab, ci in zip(s.market_open, s.market_close, strict=True):
            t = pd.date_range(ab, ci, freq="30min", inclusive="left").tz_convert("UTC")
            c = p * np.exp(np.cumsum(rng.normal(0, 0.003, len(t))))
            o = np.r_[p, c[:-1]]
            filas.append(pd.DataFrame({"t": t.strftime("%Y-%m-%dT%H:%M:%SZ"), "o": o, "h": np.maximum(o, c) * 1.001, "l": np.minimum(o, c) * 0.999, "c": c, "v": 100.0, "symbol": a}))
            p = c[-1]
    return pd.concat(filas, ignore_index=True)


def test_en_vivo_predice_una_vez_califica_y_aprende(tmp_path, monkeypatch):
    s = hc.sesiones(date(2024, 1, 2), date(2024, 5, 31))
    b = _barras(s, hp.VIVO)
    t = pd.to_datetime(b.t, utc=True)
    reloj = {}

    def bajar(activos, a, z, feed, pausa, marco="30Min"):
        a, z = (pd.Timestamp(x).tz_localize("UTC") if x.tzinfo is None else pd.Timestamp(x) for x in (a, z))
        q = b.loc[(t >= a) & (t < z) & (t <= reloj["ahora"])]
        if marco == "1Day":
            q = q.assign(d=q.t.str[:10] + "T05:00:00Z").groupby(["symbol", "d"], as_index=False).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"), v=("v", "sum")).rename(columns={"d": "t"})
        return q

    def pedir(ruta, q, pausa=0.0):
        x = b.loc[t < reloj["ahora"]].groupby("symbol").c.last()
        return {"trades": {a: {"p": v, "t": reloj["ahora"].isoformat()} for a, v in x.items()}}

    monkeypatch.setattr(hp, "bajar", bajar)
    monkeypatch.setattr(hp.h, "_pedir", pedir)
    monkeypatch.setattr(hp.h, "SALIDA", tmp_path)
    for n in ("ESTADO", "PREDICCIONES", "INFORME", "MEMORIA"):
        monkeypatch.setattr(hp, n, tmp_path / n)

    def en(texto):
        reloj["ahora"] = pd.Timestamp(texto, tz="America/New_York").tz_convert("UTC")
        return hp.vivo(reloj["ahora"].to_pydatetime())

    assert not en("2024-05-01 10:20") and not en("2024-05-01 11:20")
    assert en("2024-05-01 10:31") and not en("2024-05-01 10:36")
    filas = hp._leer(hp.PREDICCIONES)
    assert len(filas) == len(hp.VIVO) and all(len(r["x"]) == len(pr.RASGOS) and not r["real"] for r in filas)
    assert en("2024-05-01 12:31")
    assert all(not r["real"] for r in hp._leer(hp.PREDICCIONES))
    assert json.loads(hp.ESTADO.read_text())["maestro"]["sesiones"][0][0] == 0
    assert en("2024-05-01 16:01") and not en("2024-05-01 16:06")
    r = next(r for r in hp._leer(hp.PREDICCIONES) if r["activo"] == "JPM" and r["hora"] == "10:30")
    assert set(r["real"]) == {"1 hora", "cierre"}
    dia = b.loc[(b.symbol == "JPM") & (b.t.str[:10] == "2024-05-01")]
    assert r["real"]["cierre"][0] == np.sign(dia.c.iloc[-1] / r["precio"] - 1)
    # Un split de 2 por 1 al día siguiente: Alpaca reajusta la historia y la etiqueta no cambia.
    parte = b.symbol.eq("JPM")
    b.loc[parte, ["o", "h", "l", "c"]] /= 2
    en("2024-05-02 16:01")
    r = next(r for r in hp._leer(hp.PREDICCIONES) if r["activo"] == "JPM" and r["hora"] == "10:30")
    assert set(r["real"]) == {"1 hora", "cierre", "1 día"}
    sale = b.loc[parte & (b.t == pd.Timestamp("2024-05-02 10:30", tz="America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")), "o"]
    assert r["real"]["1 día"][0] == np.sign(sale.item() / (r["precio"] / 2) - 1)
    e = json.loads(hp.ESTADO.read_text())
    assert e["maestro"]["sesiones"][0][0] == 1 and e["maestro"]["sesiones"][3][0] == 0  # los dos turnos comparten un voto
    assert "Por herramienta" in hp.INFORME.read_text()


def test_tabla_de_la_historia(tmp_path, monkeypatch):
    monkeypatch.setattr(hp, "JUICIO", "2024-11-15")
    monkeypatch.setattr(hp, "HERRAMIENTAS", tmp_path / "h.json")
    s = hc.sesiones(date(2024, 1, 2), date(2025, 3, 31))  # velas inventadas: no hay datos reales de 2025
    d = hp.datos(_barras(s, hp.HISTORIA), s, hp.HISTORIA)
    X, Y = pr.rasgos(d), pr.verdad(d, pr.resultados(d))
    P, _ = pr.practicar(X, Y)
    t = hp.tabla(d, X, P, Y)
    assert "Veredicto" in t and "¿Lo que funcionó sigue funcionando?" in t and " nan" not in t


def test_labpr2_cobra_y_encuentra_lo_plantado():
    from herramientas import labpr2 as l2

    rng = np.random.default_rng(2)
    n = len(l2.NUEVAS)
    P = np.full((120, 3, n + 1, 5, 2), 0.5)
    R = np.zeros((120, 3, n + 1, 5))
    P[:, 0, :n, 1, 1] = rng.uniform(0.4, 0.6, (120, n))
    R[:, 0, :n, 1] = 0.01 * (P[:, 0, :n, 1, 1] - 0.5)  # 1 % por punto entero de probabilidad
    x = l2.cobrar(P, R, 1)
    p = np.sort(P[0, 0, :n, 1, 1])
    assert x[0] == pytest.approx(1e4 * 0.01 * (p[-5:].mean() - p[:5].mean()) / 2)
    R[0, 0, np.argmax(P[0, 0, :n, 1, 1]), 1] = np.nan
    assert 0 < l2.cobrar(P, R, 1)[0] < x[0]  # la elegida sin precio de salida no se cambia por otra
    assert len(set(l2.NUEVAS)) == n == 44 and not set(l2.NUEVAS) & {*hp.HISTORIA, *hp.DE_HOY}


def test_labpr2_tabla_completa():
    from herramientas import labpr2 as l2

    s = hc.sesiones(date(2016, 9, 1), date(2017, 4, 28))
    d = hp.datos(_barras(s, l2.ACTIVOS), s, l2.ACTIVOS)
    X, R = pr.rasgos(d), pr.resultados(d)
    Y = pr.verdad(d, R)
    t = l2.tabla(d, pr.practicar(X, Y)[0], Y, R)
    assert "no pasa ninguna" in t and "nan" not in t


def test_labpr3_espera_sin_mirar_el_futuro_y_opera_solo_si_paga():
    from herramientas import labpr3 as l3

    assert len(set(l3.MOVIDAS)) == 54 and not set(l3.MOVIDAS) & {*hp.VIVO, *hp.HISTORIA}
    rng = np.random.default_rng(3)
    X = rng.normal(size=(500, 3, 54, 4))
    mov = np.full(X.shape[:3], 0.02)
    rel = mov * (0.1 * X[..., 1] + rng.normal(size=mov.shape))
    E = l3.esperar(X, rel, mov)
    ideal = 1e4 * 0.02 * 0.1 * X[..., 1]
    assert np.corrcoef(E[400:].ravel(), ideal[400:].ravel())[0, 1] > 0.9
    otro = rel.copy()
    otro[300:] = 0.5
    np.testing.assert_array_equal(l3.esperar(X, otro, mov)[:301], E[:301])  # lo de hoy no se usa hoy
    pb, n, esp = l3.operar(E, rel, 8.0)
    _, k, _ = l3.operar(E, rel, None)
    assert (k == 30).all() and np.nanmean(pb[200:]) > 8 and np.nanmean(esp[200:]) > 8 and n.max() <= 30
    assert (n[:1] == 0).all() and np.isnan(pb[0])  # sin haber aprendido nada, espera
    e, r = np.zeros((1, 1, 54)), np.zeros((1, 1, 54))
    e[0, 0, :3], e[0, 0, 3] = 20.0, -20.0
    r[0, 0, 2], r[0, 0, 3] = 0.01, np.nan
    pb, n, _ = l3.operar(e, r, 8.0)
    assert n[0] == 2 and pb[0] == pytest.approx(50)  # tantas compras como cortos; la que no tiene salida cuenta cero


def test_labpr3_cada_operacion_pesa_igual():
    from herramientas import labpr3 as l3

    pb, n = np.full(2000, np.nan), np.zeros(2000, int)
    pb[100], n[100] = -28.0, 2
    pb[900], n[900] = 2.0, 30
    x, p, lo, hi = l3.por_operacion(np.random.default_rng(1), (pb, n))
    assert x == pytest.approx(0.125) and lo < 0 < hi and p > 0.2  # por sesión daría −13
    rng = np.random.default_rng(2)
    pb, n = rng.normal(5, 20, 2000), rng.integers(1, 30, 2000)
    x, p, lo, hi = l3.por_operacion(rng, (pb, n), (pb - 5, np.full(2000, 30)))
    assert p < 0.01 and lo > 0 and x == pytest.approx(np.average(pb, weights=n) - pb.mean() + 5)


def test_labpr3_tabla_completa():
    from herramientas import labpr3 as l3

    s = hc.sesiones(date(2016, 9, 1), date(2017, 6, 30))
    b = _barras(s, l3.ACTIVOS)
    b = b.loc[~((b.symbol == "APC") | ((b.symbol == "TWTR") & (b.t > "2017-03")))]  # una que falta y otra que deja de cotizar
    d = hp.datos(b, s, l3.ACTIVOS)
    m = l3.movimiento(d)
    assert np.isnan(m[:21]).all() and m[60, 0, 0] == pytest.approx(0.003 * np.sqrt(13) * np.sqrt(11 / 13), rel=0.5)
    t = l3.estudiar(d)
    assert "no pasa ninguna" in t and "nan" not in t and "fuente: APC." in t
