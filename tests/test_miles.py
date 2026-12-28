"""Miles de cuentas (LAB-MC1): varias operaciones por mercado, sin mirar el futuro y sin premiar la suerte."""

import json
from datetime import UTC, date, datetime

import numpy as np
import pandas as pd
import pytest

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
            e, u = o[t + 1, a], m.x["sigma"][t, a] * mi.HORA * (mi.GRANDE if y.noches else 1)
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
    monkeypatch.setattr(hm, "HISTORIA", tmp_path / "h.npz")
    monkeypatch.setattr(hm, "INFORME", tmp_path / "Miles.md")
    monkeypatch.setattr(hc, "SALIDA", tmp_path / "s")
    monkeypatch.setattr(hm, "VIVO_DESDE", s.index[-2].date())
    monkeypatch.setattr(hm, "_velas", lambda ahora: (v.loc[v.timestamp + cu.VELA <= pd.Timestamp(ahora)], s))
    monkeypatch.setattr(hc, "_cargar_diarias", lambda ahora: None)
    monkeypatch.setattr(hm, "dibujos", list)
    hoy = s.index[-1].date().isoformat()

    def en(vela: int) -> datetime:
        return m.cierres[filas[-1][vela]].to_pydatetime().astimezone(UTC)
    assert hm.vivo(en(20))
    ruta = tmp_path / "s" / f"miles_casos_{hoy}.jsonl"
    antes = ruta.read_text(encoding="utf-8")
    assert antes and all("precio" not in json.loads(x) for x in antes.splitlines())
    assert not (tmp_path / "s" / f"miles_{hoy}.npz").exists()
    assert (tmp_path / "s" / f"miles_{s.index[-2].date()}.npz").exists()  # la de ayer, que faltaba, se completa
    assert hm.vivo(en(-1))
    assert ruta.read_text(encoding="utf-8").startswith(antes)  # lo anotado no se reescribe
    assert (tmp_path / "s" / f"miles_{hoy}.npz").exists()
    r = json.loads((tmp_path / "s" / "miles.json").read_text(encoding="utf-8"))
    assert r["sesiones"] == 2 and r["junto_max"] > 10 and len(r["elegidas"]) == 50
    assert "Suerte o acierto" in (tmp_path / "Miles.md").read_text(encoding="utf-8")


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
