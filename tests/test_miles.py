"""Miles de cuentas (LAB-MC1): varias operaciones por mercado, sin mirar el futuro y sin premiar la suerte."""

import json
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta

import numpy as np
import pandas as pd
import pytest

from herramientas import cripto
from herramientas import cuentas as hc
from herramientas import miles as hm
from probable import cuentas as cu
from probable import miles as mi


def _inventar(semilla: int = 3, desde=date(2024, 1, 2), hasta=date(2024, 1, 31)):
    rng, s, p, out = np.random.default_rng(semilla), hc.sesiones(desde, hasta), np.full(len(cu.ACTIVOS), 5.0), []
    for a, c in zip(s.market_open, s.market_close, strict=True):
        n = int((c - a) / cu.VELA)
        r = rng.normal(0, 0.001, (n, 4, len(p))) + rng.normal(0, 0.0007, (n, 4, 1))
        q = p + np.cumsum(r.reshape(-1, len(p)), axis=0)
        p, q = q[-1], np.exp(q.reshape(n, 4, len(p)))
        ts = pd.date_range(a, periods=n, freq="5min").tz_convert("UTC")
        out += [pd.DataFrame({"symbol": x, "timestamp": ts, "open": q[:, 0, i], "high": q[:, :, i].max(1), "low": q[:, :, i].min(1), "close": q[:, 3, i],
                              "volume": rng.lognormal(10, 0.6, n)}) for i, x in enumerate(cu.ACTIVOS)]
    return s, pd.concat(out, ignore_index=True)


@pytest.fixture(scope="module")
def mundo():
    s, v = _inventar()
    m = cu.mercado(v, s)
    return s, v, m, [np.flatnonzero(m.dia == d) for d in range(len(s))]


def _caminos(nombres, **k) -> mi.Caminos:
    base = {"senal": 0, "sentido": 1, "horario": 0, "filtro": 0, "ambito": 0, "salida": 0, "tope": 0} | k
    return mi.Caminos(*(np.array([v]) for v in base.values()), nombres)


def test_los_caminos_no_se_repiten_ni_cambian(mundo):
    q = mi.caminos(tuple(mi.senales(mundo[2])))
    assert len(q) == 6500 and q.moneda.sum() == 1500 and q.libre.sum() == 1500
    f = np.stack([q.senal, q.sentido, q.horario, q.filtro, q.ambito, q.salida, q.tope], axis=1)[:4000]
    assert len(np.unique(f, axis=0)) == 4000
    assert np.array_equal(q.salida, mi.caminos(q.nombres).salida)


def test_las_libres_son_gemelas_sin_tope(mundo):
    _, _, m, filas = mundo
    sen = mi.senales(m)
    q = mi.caminos(tuple(sen))
    i, j = np.r_[:1000, 4000:4500], np.arange(5000, 6500)
    assert all(np.array_equal(getattr(q, k)[i], getattr(q, k)[j]) for k in ("senal", "sentido", "horario", "filtro", "ambito", "salida"))
    r = mi.sesion(m, 12, filas, np.stack(list(sen.values())), q)
    assert (r["ops"][j] >= r["ops"][i]).all() and r["ops"][j].sum() > 2 * r["ops"][i].sum()
    assert (r["usado"][:5000] <= cu.CAPITAL + 1e-6).all() and r["usado"][5000:].max() > cu.CAPITAL
    assert r["junto"][:5000].max() == 10 < r["junto"][5000:].max()


def _a_mano(m, filas, d, S, q) -> tuple[np.ndarray, int, int]:
    """La misma cuenta, vela por vela y sin atajos."""
    y, tope = mi.SALIDAS[q.salida[0]], mi.TOPES[q.tope[0]]
    f, medio = filas[d], [cu.costo_ida_vuelta(a) / 2 for a in cu.ACTIVOS]
    r = np.concatenate(filas[d : d + 3])
    c, o, dia = m.x["c"], m.x["o"], m.dia
    fin = {j: filas[d + j][-1] for j in range(3)}
    usd, lotes, ult, maximo = np.zeros(3), [], {}, 0
    for i in range(mi.DESDE, len(f) - mi.SIN_ENTRAR):
        t = f[i]
        vivas = [x for x in lotes if x["sale"] > t]
        for a in np.roll(np.arange(len(cu.ACTIVOS)), -(i % len(cu.ACTIVOS))):
            v = S[0, t, a]
            if not v or sum(x["a"] == a for x in vivas) >= tope or len(vivas) >= tope * mi.MERCADOS or ult.get(a, -9) > i - mi.CADA:
                continue
            e, u = o[t + 1, a], m.x["sigma"][t, a] * mi.HORA * (mi.BOLSA.grande if y.noches else 1)
            mejor, sale = 0.0, None
            for w in r[r > t]:
                va = v * np.log(c[w, a] / e) / u
                mejor = max(mejor, va)
                if ((y.velas and w >= t + y.velas) or w == fin[y.noches] - 1 or (y.stop and va < -y.stop) or (y.objetivo and va > y.objetivo)
                        or (y.movil and mejor - va > y.movil)):
                    sale = w + 1
                    break
            x = {"a": a, "sale": sale}
            vivas.append(x)
            lotes.append(x)
            ult[a] = i
            previo = e
            for j in range(3):
                if dia[sale] < d + j:
                    break
                p = o[sale, a] if dia[sale] == d + j else c[fin[j], a]
                usd[j] += v * (p - previo) / e - medio[a] * (dia[sale] == d + j) - medio[a] * (j == 0)
                previo = p
        maximo = max(maximo, *(sum(x["a"] == a and x["sale"] > t for x in lotes) for a in range(len(cu.ACTIVOS))))
    return usd * mi.lotes(q)[0], len(lotes), maximo


@pytest.mark.parametrize("salida", range(len(mi.SALIDAS)))
@pytest.mark.parametrize("tope", [0, 2])
def test_da_lo_mismo_que_la_cuenta_hecha_a_mano(mundo, salida, tope):
    _, _, m, filas = mundo
    sen = mi.senales(m)
    S = np.stack([sen["tendencia, precio a más de 0.5 del VWAP"]])
    q = _caminos(("x",), salida=salida, tope=tope)
    r = mi.sesion(m, 12, filas, S, q)
    usd, n, junto = _a_mano(m, filas, 12, S, q)
    assert r["ops"][0] == n >= 4
    assert r["junto"][0] == junto <= mi.TOPES[tope]
    np.testing.assert_allclose(r["usd"][0], usd, atol=1e-3)


def test_abre_varias_a_la_vez_en_un_mismo_mercado(mundo):
    _, _, m, filas = mundo
    S = np.ones((1, *m.x["c"].shape), np.int8)
    assert [mi.sesion(m, 12, filas, S, _caminos(("x",), ambito=1, salida=2, tope=j))["junto"][0] for j in range(4)] == [1, 3, 6, 10]


def test_el_futuro_no_cambia_lo_que_se_ve(mundo):
    s, v, m, filas = mundo
    corte = filas[14][30]
    otro = v.copy()
    futuro = otro.timestamp + cu.VELA > m.cierres[corte]
    otro.loc[futuro, ["open", "high", "low", "close"]] *= 1.05
    a, b = mi.senales(m), mi.senales(cu.mercado(otro, s))
    assert all(np.array_equal(a[k][: corte + 1], b[k][: corte + 1]) for k in a)


def test_en_vivo_nada_se_anota_antes_de_tiempo(mundo):
    s, v, m, filas = mundo
    d = len(s) - 1
    hasta = filas[d][30]
    x = cu.mercado(v.loc[v.timestamp + cu.VELA <= m.cierres[hasta]], s)
    S, T = np.stack(list(mi.senales(m).values())), np.stack(list(mi.senales(x).values()))
    completa, parcial = mi.casos(m, d, filas, S), mi.casos(x, d, filas, T, hasta)
    ya = (completa[0] >= 0) & (completa[0] <= 30)
    assert np.array_equal(completa[0][ya], parcial[0][ya])
    dos_horas = parcial[1][..., 1]
    assert np.isfinite(dos_horas).any()
    np.testing.assert_allclose(dos_horas[np.isfinite(dos_horas)], completa[1][..., 1][np.isfinite(dos_horas)])
    assert np.isnan(parcial[1][..., 2]).all()  # el cierre aún no llega
    assert (mi.sesion(x, d, filas, T, mi.caminos(tuple(mi.senales(x))), hasta)["siguen"] > 0).any()


def test_la_suerte_no_pasa_por_acierto():
    """Mil cuentas de puro azar: la mejor parece buena, pero elegirla no sirve. Una con ventaja real sí se encuentra."""
    rng = np.random.default_rng(1)
    usd, spy, ops = rng.normal(0, 5, (1200, 1000)), rng.normal(0, 0.01, 1200), np.full((1200, 1000), 3.0)
    usd += 400 * spy[:, None]  # todas llevan algo de SPY
    moneda = np.arange(1000) >= 800
    i = 700
    w = mi.caminata(usd[i:], spy[i:], ops[i:], moneda, mi.sumas(usd[:i], spy[:i], ops[:i]))
    assert np.sort(usd[:i].sum(0))[-1] > 100
    assert abs(w["propio"].mean()) < 0.15
    usd[:, :40] += 1.0
    w = mi.caminata(usd[i:], spy[i:], ops[i:], moneda, mi.sumas(usd[:i], spy[:i], ops[:i]))
    assert w["propio"].mean() > 0.6 and (w["grupos"] < 800).all()


def test_dibujo_solo_si_ya_estaba_escrito():
    p = {"id": "a", "activo": "SPY", "creado": "2026-12-29T15:30:00Z", "vence": "2026-12-30T15:30:00Z", "sube": 0.6}
    ps = [p, p | {"id": "b", "creado": "2026-12-29T17:30:00Z"}, p | {"id": "c", "activo": "QQQ"}]
    assert hm.dibujo_de(ps, "SPY", pd.Timestamp("2026-12-29T16:00Z"))["id"] == "a"
    assert hm.dibujo_de(ps, "SPY", pd.Timestamp("2026-12-29T18:00Z"))["id"] == "b"
    assert hm.dibujo_de(ps, "SPY", pd.Timestamp("2026-12-29T15:00Z")) is None
    assert hm.dibujo_de(ps, "SPY", pd.Timestamp("2026-12-30T16:00Z")) is None


def test_una_sesion_en_vivo_de_principio_a_fin(mundo, monkeypatch, tmp_path):
    s, v, m, filas = mundo
    nombres = tuple(mi.senales(m))
    np.savez(tmp_path / "h.npz", sumas=np.zeros((7, 6500)), nombres=np.array(nombres), espera=np.zeros((len(nombres), 2, 3)), cumple=np.zeros((len(nombres), 2, 3)))
    monkeypatch.setattr(hm.Caso, "historia", tmp_path / "h.npz")
    monkeypatch.setattr(hm.Caso, "informe", tmp_path / "Miles.md")
    monkeypatch.setattr(hc, "SALIDA", tmp_path / "s")
    monkeypatch.setitem(hm.CASOS, "bolsa", replace(hm.CASOS["bolsa"], desde=s.index[-2].date()))
    monkeypatch.setattr(hm, "_velas", lambda ahora, k: (v.loc[v.timestamp + cu.VELA <= pd.Timestamp(ahora)], s, None))
    ps = [{"id": x, "activo": x, "creado": "2024-01-01T00:00:00Z", "vence": "2024-03-01T00:00:00Z", "sube": 0.6} for x in mi.BOLSA.activos]
    monkeypatch.setattr(hm, "dibujos", lambda: ps)
    hoy = s.index[-1].date().isoformat()

    def en(vela: int) -> datetime:
        return m.cierres[filas[-1][vela]].to_pydatetime().astimezone(UTC)
    assert hm.vivo(en(20))
    ruta = tmp_path / "s" / f"miles_casos_{hoy}.jsonl"
    antes = ruta.read_text(encoding="utf-8")
    assert antes and all("precio" not in json.loads(x) for x in antes.splitlines())
    assert {json.loads(x)["dibujo_de_acuerdo"] for x in antes.splitlines()} == {True, False}
    assert not (tmp_path / "s" / f"miles_{hoy}.npz").exists()
    assert (tmp_path / "s" / f"miles_{s.index[-2].date()}.npz").exists()  # la de ayer, que faltaba, se completa
    assert hm.vivo(en(-1))
    assert ruta.read_text(encoding="utf-8").startswith(antes)  # lo anotado no se reescribe
    assert (tmp_path / "s" / f"miles_{hoy}.npz").exists()
    r = json.loads((tmp_path / "s" / "miles.json").read_text(encoding="utf-8"))
    assert r["sesiones"] == 2 and r["junto_max"] > 10 and len(r["elegidas"]) == 50
    assert "Suerte o acierto" in (tmp_path / "Miles.md").read_text(encoding="utf-8")


def _cripto(dias: int = 14) -> tuple[pd.DataFrame, pd.DataFrame]:
    k, rng = hm.CASOS["cripto"], np.random.default_rng(3)
    s = k.sesiones(date(2024, 3, 1), date(2024, 3, dias))  # incluye el cambio de hora del 10 de marzo: ese día tiene 23 horas
    t = pd.date_range(s.market_open.iloc[0], s.market_close.iloc[-1], freq="5min", inclusive="left").tz_convert("UTC")
    v = []
    for a in k.u.activos:
        p = np.exp(np.cumsum(rng.normal(0, 0.002, len(t))))
        o = np.r_[1.0, p[:-1]]
        v.append(pd.DataFrame({"symbol": a, "timestamp": t, "open": o, "high": np.maximum(o, p), "low": np.minimum(o, p), "close": p, "volume": rng.lognormal(3, 0.5, len(t))}))
    return s, pd.concat(v, ignore_index=True)


def test_cripto_corre_todo_el_dia_solo_compra_y_paga_su_comision():
    s, v = _cripto()
    v = v.loc[(v.symbol != "TRUMP/USD") & ~((v.symbol == "PEPE/USD") & (v.timestamp < s.market_open.iloc[8]))]  # una no existe y otra nace a mitad
    u = hm.CASOS["cripto"].u
    m = mi.mercado(v, s, None, u)
    largos = np.bincount(m.dia)
    assert set(largos) == {276, 288} and largos.max() <= u.maximo
    r = mi.correr(m, [11, 12], None, u)
    q = mi.caminos(tuple(mi.senales(m, u)), u)
    assert len(q) == u.base + u.libres + u.monedas_libres == 3250
    assert np.isfinite(r["usd"]).all() and r["ops"].sum() > 1000
    filas = [np.flatnonzero(m.dia == d) for d in range(len(s))]
    R = mi.resultados(m, 11, filas, u)
    assert not R.neto[:, 1].any()  # Alpaca no deja apostar a la baja en cripto
    btc, trump = 0, u.activos.index("TRUMP/USD")
    np.testing.assert_allclose(R.bruto[0, 0, 50, btc] - R.neto[0, 0, 50, btc].sum(), u.costo("BTC/USD"), rtol=1e-3)
    assert u.costo("BTC/USD") > 0.005
    assert not R.neto[:, :, :, trump].any() and np.isnan(m.x["c"][:, trump]).all()


def test_los_mundos_no_repiten_mercados_y_cada_ambito_cabe():
    juntos = [a for k in hm.CASOS.values() for a in k.u.activos if a != "SPY"]
    assert len(juntos) == len(set(juntos))
    for k in hm.CASOS.values():
        assert all(set(v) <= set(k.u.activos) for v in k.u.ambitos.values()) and set(k.u.quietos) <= set(k.u.activos)
        assert mi.nombre(k.u.base, k.u) == "camino-0001-libre" and mi.nombre(k.u.caminos, k.u) == "moneda-0001"


def test_cripto_no_pide_lo_sellado(tmp_path):
    with pytest.raises(ValueError, match="sellado"):
        cripto.historia(("BTC/USD",), date(2024, 1, 1), date(2025, 1, 1), tmp_path / "x")
    d = cripto._tabla(pd.DataFrame([[1704067200000, 1, 2, 0.5, 1.5, 9, 0], [1735689600000000, 1, 2, 0.5, 1.5, 9, 0]]), "BTC/USD")
    assert [str(x)[:10] for x in d.timestamp] == ["2024-01-01", "2025-01-01"]


def test_en_vivo_lo_que_aun_no_sale_no_paga_la_salida(mundo):
    s, v, m, filas = mundo
    d = len(s) - 1
    hasta = filas[d][30]
    x = cu.mercado(v.loc[v.timestamp + cu.VELA <= m.cierres[hasta]], s)
    completa, parcial = mi.resultados(m, d, filas), mi.resultados(x, d, filas, hasta=hasta)
    media_hora, medio = 0, np.array([cu.costo_ida_vuelta(a) / 2 for a in cu.ACTIVOS])
    np.testing.assert_allclose(parcial.neto[media_hora, :, 20], completa.neto[media_hora, :, 20], atol=1e-7)  # salió en la vela 27: ya se vio
    np.testing.assert_allclose((parcial.bruto - parcial.neto.sum(-1))[media_hora, 0, 28], medio, atol=1e-6)  # sigue abierta: solo pagó la entrada
    e = m.x["o"][filas[d][29]]
    np.testing.assert_allclose(parcial.bruto[media_hora, 0, 28], m.x["c"][hasta] / e - 1, atol=1e-6)


def test_lo_que_duerme_abierto_cuenta_al_dia_siguiente(mundo):
    _, _, m, filas = mundo
    S = np.zeros((1, *m.x["c"].shape), np.int8)
    S[0, filas[11][:10], 1] = 1  # solo entra el primer día, en un mercado
    q = _caminos(("x",), salida=4, tope=1)  # al cierre de pasado mañana, hasta 3 a la vez
    ayer = mi.sesion(m, 11, filas, S, q)
    hoy = mi.sesion(m, 12, filas, S, q, traidas=ayer["duermen"])
    manana = mi.sesion(m, 13, filas, S, q, traidas=hoy["duermen"])
    assert [r["ops"][0] for r in (ayer, hoy, manana)] == [3, 0, 0]
    assert [r["junto"][0] for r in (ayer, hoy, manana)] == [3, 3, 3] and hoy["usado"][0] == ayer["usado"][0] > 0
    assert [r["siguen"][0] for r in (ayer, hoy, manana)] == [3, 3, 0] and not len(manana["duermen"][0])
    assert mi.sesion(m, 13, filas, S, q, filas[13][20], hoy["duermen"])["siguen"][0] == 3


def test_donde_no_hubo_negocio_se_paga_el_primer_precio_que_aparece():
    o, c = np.array([[1.0], [1.0], [1.0], [1.4], [1.5]]), np.array([[1.0], [1.0], [1.0], [1.5], [1.5]])
    crudo = np.array([[1.0], [np.nan], [np.nan], [1.5], [np.nan]])
    assert [x[:, 0].tolist() for x in mi._primer_precio(o, crudo, c)] == [[1.0, 1.4, 1.4, 1.4, 1.5], [0, 3, 3, 3, 4]]
    s, v = _cripto()
    u, a = hm.CASOS["cripto"].u, 3
    t = pd.date_range(s.market_open.iloc[11], periods=288, freq="5min")[21:24].tz_convert("UTC")
    m = mi.mercado(v.loc[~((v.symbol == u.activos[a]) & v.timestamp.isin(t))], s, None, u)
    f = [np.flatnonzero(m.dia == d) for d in range(len(s))]
    R, w = mi.resultados(m, 11, f, u), f[11]
    np.testing.assert_allclose(R.bruto[0, 0, 20, a], m.x["o"][w[27], a] / m.x["o"][w[24], a] - 1, atol=1e-6)  # ordenó en la 21 y compró en la 24
    # el precio salta 20 % mientras no se negocia: ni el stop mira precios de antes de comprar, ni la salida ocurre antes de su vela
    y = v.copy()
    y.loc[(y.symbol == u.activos[a]) & (y.timestamp >= t[0]), ["open", "high", "low", "close"]] *= 1.2
    m = mi.mercado(y.loc[~((y.symbol == u.activos[a]) & y.timestamp.isin(t))], s, None, u)
    R = mi.resultados(m, 11, f, u)
    con_stop = [i for i, z in enumerate(mi.SALIDAS) if z.stop or z.movil]
    assert (R.sale[con_stop, 0, 20, a] > 24).all()
    assert R.sale[0, 0, 15, a] == 24 and R.sale[0, 0, 14, a] == 24 and R.sale[0, 0, 13, a] == 20


def _cripto_en_vivo(monkeypatch, tmp_path) -> pd.DataFrame:
    s, v = _cripto()
    k = replace(hm.CASOS["cripto"], desde=s.index[-2].date(), carpeta=tmp_path)
    monkeypatch.setitem(hm.CASOS, "cripto", k)
    monkeypatch.setattr(hm.Caso, "historia", tmp_path / "h.npz")
    monkeypatch.setattr(hc, "SALIDA", tmp_path)
    monkeypatch.setattr(hc, "RAIZ", tmp_path)
    monkeypatch.setattr(hm, "dibujos", list)
    monkeypatch.setattr(cripto, "velas", lambda activos, a, b: v.loc[(v.timestamp >= a) & (v.timestamp < b)])
    monkeypatch.setattr(cripto, "diarias", lambda activos, hoy: v.assign(fecha=v.timestamp.dt.date).groupby(["symbol", "fecha"]).agg(high=("high", "max"), low=("low", "min"), close=("close", "last")).reset_index())
    nombres = tuple(mi.senales(mi.mercado(v, s, None, k.u), k.u))
    np.savez(tmp_path / "h.npz", sumas=np.zeros((7, 3250)), nombres=np.array(nombres), espera=np.zeros((len(nombres), 2, 3)), cumple=np.zeros((len(nombres), 2, 3)))
    monkeypatch.setattr(hm.Caso, "sesiones", lambda self, a, b, sesiones=hm.Caso.sesiones: sesiones(self, max(a, date(2024, 3, 1)), b))
    return s


def test_el_ensayo_ve_el_fallo_del_29_de_diciembre(monkeypatch, tmp_path):
    """Con un dibujo de verdad, el acuerdo salía como booleano de numpy, no se podía guardar y las cuentas se trababan."""
    s = _cripto_en_vivo(monkeypatch, tmp_path)
    ps = [{"id": a, "activo": a, "creado": "2026-12-29T00:00:00Z", "vence": "2026-12-30T00:00:00Z", "sube": 0.6, "plazo": "dia"} for a in hm.CASOS["cripto"].u.activos]
    monkeypatch.setattr(hm, "dibujos", lambda: ps)
    k, ahora = hm.CASOS["cripto"], (s.market_close.iloc[-1] + pd.Timedelta(hours=1)).to_pydatetime().astimezone(UTC)
    antes = sorted(tmp_path.rglob("*miles*"))
    hm.ensayo("cripto", ahora)
    assert hm.CASOS["cripto"] is k and hc.SALIDA == tmp_path and hm.dibujos() is ps and sorted(tmp_path.rglob("*miles*")) == antes  # no deja rastro
    monkeypatch.setattr(hm, "bool", np.bool_, raising=False)
    with pytest.raises(TypeError):
        hm.ensayo("cripto", ahora)
    monkeypatch.setattr(hm, "dibujos", list)  # si los dibujos no llegan, el ensayo usa unos de muestra y lo ve igual
    with pytest.raises(TypeError):
        hm.ensayo("cripto", ahora)
    assert hm.CASOS["cripto"] is k


def test_si_falla_al_cerrar_el_intento_siguiente_rehace_el_informe(monkeypatch, tmp_path):
    s = _cripto_en_vivo(monkeypatch, tmp_path)
    cierre = (s.market_close.iloc[-1] + pd.Timedelta(minutes=1)).to_pydatetime().astimezone(UTC)
    informe = hm.informe
    monkeypatch.setattr(hm, "informe", lambda r: 1 / 0)
    with pytest.raises(ZeroDivisionError):
        hm.vivo(cierre, "cripto")
    assert not list(tmp_path.glob("miles_cripto_20*.npz"))
    monkeypatch.setattr(hm, "informe", informe)
    assert hm.vivo(cierre, "cripto") and (tmp_path / "Miles_cripto.md").exists() and len(list(tmp_path.glob("miles_cripto_20*.npz"))) == 2


def test_si_se_traba_lo_dice_una_vez_arriba_del_informe(monkeypatch, tmp_path):
    monkeypatch.setitem(hm.CASOS, "global", replace(hm.CASOS["global"], carpeta=tmp_path))
    ruta = tmp_path / "Miles_global.md"
    ruta.write_text("# Miles\n", encoding="utf-8")
    t = datetime(2026, 12, 29, 14, 45, tzinfo=UTC)
    hm.trabada("global", "Traceback\nTypeError: algo\n", t)
    hm.trabada("global", "otro", t + timedelta(minutes=5))
    x = ruta.read_text(encoding="utf-8")
    assert x.startswith(hm.AVISO) and "29-12 09:45" in x and "TypeError: algo" in x and x.endswith("# Miles\n") and x.count(hm.AVISO) == 1


def test_cripto_en_vivo_a_cualquier_hora(monkeypatch, tmp_path):
    s = _cripto_en_vivo(monkeypatch, tmp_path)
    ahora = s.market_open.iloc[-1] + pd.Timedelta(hours=5, minutes=3)
    assert hm.vivo(ahora.to_pydatetime().astimezone(UTC), "cripto")
    r = json.loads((tmp_path / "miles_cripto.json").read_text(encoding="utf-8"))
    assert r["sesiones"] == 2 and r["operaciones_hoy"] > 0 and r["vara"] == "BTC"
    assert (tmp_path / f"miles_cripto_{s.index[-2].date()}.npz").exists()
    texto = (tmp_path / "Miles_cripto.md").read_text(encoding="utf-8")
    assert "cripto y memecoins" in texto and "SPY" not in texto and "{r[" not in texto


@pytest.mark.parametrize("cual", ["bolsa", "cripto"])
def test_el_estudio_entero_se_escribe(cual, mundo):
    s, v = _cripto(20) if cual == "cripto" else mundo[:2]
    k = replace(hm.CASOS[cual], corte=s.index[-4].date().isoformat())
    texto, H = hm.estudiar(mi.mercado(v, s, None, k.u), [x.date().isoformat() for x in s.index], 1, k)
    assert "Veredicto" in texto and k.titulo in texto and "¿Se cumple el porqué?" in texto and texto.count("| camino-") == 10
    assert "SPY" not in texto if cual == "cripto" else "SPY" in texto
    assert H["sumas"].shape == (7, len(mi.caminos(tuple(H["nombres"]), k.u)))
