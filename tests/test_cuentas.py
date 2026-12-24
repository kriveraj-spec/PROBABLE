"""Cuentas simuladas (LAB-CM1): no miran el futuro, la plata cuadra y las reglas de vida se cumplen."""

from datetime import UTC, datetime

import numpy as np
import pandas as pd
import pytest

from herramientas import cuentas as h
from probable import cuentas as cu

DIAS = 14


def _diarias(semilla=2):
    rng = np.random.default_rng(semilla)
    f = pd.bdate_range("2022-06-01", "2024-03-29")
    c = {a: (100 + i) * np.exp(np.cumsum(rng.normal(0, 0.01, len(f)))) for i, a in enumerate(cu.ACTIVOS)}
    return pd.concat([pd.DataFrame({"symbol": a, "fecha": f.date, "high": x * 1.01, "low": x * 0.99, "close": x}) for a, x in c.items()])


def _datos(semilla=1):
    rng = np.random.default_rng(semilla)
    s = h.sesiones(datetime(2024, 3, 1).date(), datetime(2024, 3, 29).date()).iloc[:DIAS]
    partes = []
    for i, a in enumerate(cu.ACTIVOS):
        p = 100.0 + i
        for ab in s.market_open:
            r = rng.normal(0, 0.001, 78)
            c = p * np.exp(np.cumsum(r))
            o = np.r_[p, c[:-1]]
            partes.append(pd.DataFrame({"symbol": a, "timestamp": pd.date_range(ab, periods=78, freq="5min").tz_convert("UTC"), "open": o,
                                        "high": np.maximum(o, c) * 1.0002, "low": np.minimum(o, c) * 0.9998, "close": c,
                                        "volume": rng.integers(500, 5000, 78)}))
            p = c[-1]
    return pd.concat(partes, ignore_index=True), s


@pytest.fixture(scope="module")
def datos():
    return _datos()


@pytest.fixture(scope="module")
def corrida(datos):
    m = cu.mercado(*datos, None, _diarias())
    return (m, *h.simular(m, list(range(cu.PREVIAS, DIAS))))


def test_no_mira_el_futuro(datos):
    b, s = datos
    T = (cu.PREVIAS + 1) * 78 + 40
    corte = s.market_open.iloc[cu.PREVIAS + 1].tz_convert("UTC") + 40 * cu.VELA
    b2 = b.copy()
    f = b2.timestamp >= corte
    b2.loc[f, ["open", "high", "low", "close"]] *= 3
    b2.loc[f, "volume"] = 9_999_999
    d2 = _diarias()
    d2.loc[pd.to_datetime(d2.fecha) >= s.index[cu.PREVIAS + 1], ["high", "low", "close"]] *= 3
    m1, m2 = cu.mercado(b, s, None, _diarias()), cu.mercado(b2, s, None, d2)
    for q in ("tendencia", "maximo", "minimo"):
        for n, v in getattr(m1.tf, q).items():
            np.testing.assert_allclose(v[:T], getattr(m2.tf, q)[n][:T], err_msg=f"{q} {n}")
            assert np.isfinite(v[T - 1]).all(), (q, n)
    for n in m1.x:
        np.testing.assert_allclose(m1.x[n][:T], m2.x[n][:T], err_msg=n)
    for c1, c2 in zip(cu.fundar("x").values(), cu.fundar("x").values(), strict=True):
        assert cu.decidir(c1, m1, T - 1, {}) == cu.decidir(c2, m2, T - 1, {})


def test_se_mueven_y_nadie_duerme_con_posicion(corrida):
    _, v, ops, _ = corrida
    por_cuenta = ops.groupby("cuenta").size()
    for n in ("tendencia", "giro", "fuerza", "cerebro", "azar-1"):
        assert por_cuenta[n] >= 2 * len(v), n
    # todo lo que se abre un día se cierra ese mismo día
    assert (ops.entro.str[:10] == ops.hora.str[:10]).all()


def test_la_plata_cuadra(corrida):
    """Lo que cambia la cuenta es exactamente la suma de sus operaciones cerradas, costos incluidos."""
    _, v, ops, _ = corrida
    for n in v.columns.drop("mantener-spy"):
        assert v[n].iloc[-1] - cu.CAPITAL == pytest.approx(ops.loc[ops.cuenta == n, "usd"].sum(), abs=0.05), n


def test_corto_y_costo_a_mano():
    c = cu.abrir("x", {"estilo": "tendencia"}, "h")
    mem: dict = {}
    cu.ejecutar(c, {"activo": "SPY", "dir": -1, "razon": "r", "estilo": "tendencia", "sit": "s"}, 100.0, 100.0, 1.0, "h", "2024-01-02", mem)
    m = cu.ejecutar(c, {"activo": "SPY", "dir": 0, "razon": "fin"}, 99.0, 99.0, 1.0, "h", "2024-01-02", mem)[0]
    lado = cu.costo_ida_vuelta("SPY") / 2
    base = 1000 / 3
    assert c["caja"] == pytest.approx(1000 + base * 0.01 - base * lado - base * 0.99 * lado)
    assert m["bruto_pb"] == pytest.approx(100)
    assert m["propio_pb"] == pytest.approx(0)  # todo fue el mercado
    assert cu.esperado(mem, "tendencia a la baja", "s") == cu.PREVIA_PB  # de hoy todavía no se aprende
    cu.cerrar_memoria(mem, "2024-01-03")
    assert cu.esperado(mem, "tendencia a la baja", "s") > cu.PREVIA_PB


def test_veredictos():
    assert cu._veredicto("NVDA", 20, 14, 10) == "acertó por su razón"
    assert cu._veredicto("NVDA", 20, 14, -5) == "ganó porque se movió todo el mercado"
    assert cu._veredicto("NVDA", 3, -3, 3) == "acertó la dirección, pero el costo se la comió"
    assert cu._veredicto("SPY", -3, -5, 0) == "falló"


def test_un_dia_vale_una_observacion():
    mem: dict = {}
    for _ in range(50):
        cu.recordar(mem, "r", "s", "2024-01-02", 100.0, True)
    cu.cerrar_memoria(mem, "2024-01-03")
    assert mem["r"]["dias"] == 1 and mem["r"]["suma"] == pytest.approx(100)
    assert cu.esperado(mem, "r", "") < 0


def test_giro_se_da_la_vuelta_cuando_lo_desmienten(corrida):
    _, _, ops, _ = corrida
    v = ops.loc[(ops.cuenta == "giro") & (ops.que == "voltea")]
    assert len(v) and v.razon_salida.str.contains("me desmintió").all()


def test_retiro_y_nacimiento():
    cs = cu.fundar("h")
    hija, mov = cu.nacer(cs, "h", 1)
    assert hija["madre"] in cs and mov["que"] == "nace"
    for q, (lo, hi) in cu.RANGOS.items():
        assert q not in hija or lo <= hija[q] <= hi
    cs[hija["id"]] = hija
    assert cu.retirar(cs, "h") == []
    hija["valor"] = 960.0
    cs["tendencia"]["valor"] = 500.0  # las fundadoras no se retiran
    assert [x["cuenta"] for x in cu.retirar(cs, "h")] == [hija["id"]]


def test_titular_solo_cuenta_despues_de_publicado(datos):
    b, s = datos
    pub = s.market_open.iloc[-1].tz_convert("UTC") + pd.Timedelta(minutes=62)
    m = cu.mercado(b, s, [{"publicado": pub.isoformat(), "titular": "x", "simbolos": ["NVDA"]},
                          {"publicado": pub.isoformat(), "titular": "lista", "simbolos": ["AAPL"], "nombrados": 9}])
    ts = sorted(t for t, _ in m.noticias)
    assert ts and m.cierres[ts[0]] >= pub and {a for _, a in m.noticias} == {cu.ACTIVOS.index("NVDA")}


def test_vuelta_en_vivo_completa(datos, tmp_path, monkeypatch):
    """De punta a punta con la red simulada: decide, ejecuta, publica y no repite la misma vela."""
    b, s = datos
    for n, r in {"SALIDA": "c", "ESTADO": "c/e.json", "RESUMEN": "c/r.json", "INFORME": "i.md", "MEMORIA": "no.json"}.items():
        monkeypatch.setattr(h, n, tmp_path / r)
    m = cu.mercado(b, s)
    ab = s.market_open.iloc[-1].tz_convert("UTC")
    monkeypatch.setattr(h, "titulares", lambda *a, **k: [])
    monkeypatch.setattr(h, "_cargar_diarias", lambda c: _diarias())
    for j in range(30, 78):
        ahora = (ab + (j + 1) * cu.VELA + pd.Timedelta(seconds=15)).to_pydatetime()
        monkeypatch.setattr(h, "_cargar", lambda c: (b.loc[b.timestamp + cu.VELA <= pd.Timestamp(c)], s))
        t = (DIAS - 1) * 78 + j
        monkeypatch.setattr(h, "ultimos", lambda t=t: dict(zip(cu.ACTIVOS, m.x["c"][t], strict=True)))
        assert h.mirar(ahora)
    e = h._json(tmp_path / "c/e.json", {})
    assert e["numero"] >= 4
    assert all(not c["pos"] for c in e["cuentas"].values() if c["estilo"] != "mantener")
    texto = (tmp_path / "i.md").read_text(encoding="utf-8")
    assert "break even" in texto and " nan" not in texto
    n = len(next((tmp_path / "c").glob("movimientos_*")).read_text().splitlines())
    h.mirar(ahora)
    assert n == len(next((tmp_path / "c").glob("movimientos_*")).read_text().splitlines())


def test_datos_vencidos_no_abren(datos, tmp_path, monkeypatch):
    b, s = datos
    for n, r in {"SALIDA": "c", "ESTADO": "c/e.json", "RESUMEN": "c/r.json", "INFORME": "i.md", "MEMORIA": "no.json"}.items():
        monkeypatch.setattr(h, n, tmp_path / r)
    ahora = (s.market_open.iloc[-1].tz_convert("UTC") + 40 * cu.VELA + pd.Timedelta(seconds=15))
    monkeypatch.setattr(h, "_cargar", lambda c: (b.loc[b.timestamp + 6 * cu.VELA <= ahora], s))
    monkeypatch.setattr(h, "titulares", lambda *a, **k: [])
    monkeypatch.setattr(h, "_cargar_diarias", lambda c: _diarias())
    monkeypatch.setattr(h, "ultimos", dict)
    h.mirar(ahora.to_pydatetime())
    assert "Datos vencidos" in (tmp_path / "i.md").read_text(encoding="utf-8")
    assert not any(c["pos"] for c in h._json(tmp_path / "c/e.json", {})["cuentas"].values())


def test_proxima_no_decide_hacia_atras():
    d = datetime(2026, 12, 23, 18, 0, 20, tzinfo=UTC)
    assert h.proxima(d, None) == datetime(2026, 12, 23, 18, 0, tzinfo=UTC)
    assert h.proxima(d, "2026-12-23T18:00:00+00:00") == datetime(2026, 12, 23, 18, 5, tzinfo=UTC)
    assert h.proxima(datetime(2026, 12, 25, 18, 0, tzinfo=UTC), None) is None
    # 24-dic cierra a la 1 p. m.
    assert h.proxima(datetime(2026, 12, 24, 18, 10, tzinfo=UTC), None) is None


def test_la_historia_se_siembra_una_vez_y_se_distingue_de_lo_vivo(tmp_path, monkeypatch):
    mem: dict = {}
    for f in ("2024-01-02", "2024-01-03"):
        cu.recordar(mem, "r", "s", f, 10.0, True)
    cu.cerrar_memoria(mem, "2024-01-04")
    ruta = tmp_path / "m.json"
    ruta.write_text(h.json.dumps(mem), encoding="utf-8")
    monkeypatch.setattr(h, "MEMORIA", ruta)
    e = {"memoria": {}, "sembrada": False}
    cu.recordar(e["memoria"], "r", "s", "2026-12-23", -5.0, False)
    h.sembrar(e)
    h.sembrar(e)
    q = next(x for x in h.razones(e["memoria"]) if x["situacion"] == "todas")
    assert (q["sesiones"], q["sesiones_vivo"], q["operaciones"]) == (3, 1, 3)


def test_exporta_el_neto_diario(corrida, tmp_path, monkeypatch):
    _, v, _, _ = corrida
    monkeypatch.setattr(h, "EXAMEN", tmp_path)
    h.exportar(v)
    d = h.json.loads((tmp_path / "cuentas_giro.json").read_text(encoding="utf-8"))["diario"]
    assert list(d) == list(v.index)
    assert cu.CAPITAL * np.prod([1 + x / 1e4 for x in d.values()]) == pytest.approx(v.giro.iloc[-1], abs=0.01)
    assert len(list(tmp_path.iterdir())) == 22


def _tf(tendencias, precio, minimo=90.0, maximo=100.0, rompe=0):
    from probable import temporalidades as te
    u = lambda v: np.array([[float(v)]])
    ns = (*te.NOMBRES, "hoy")
    return te.Temporalidades({n: u(v) for n, v in zip(te.NOMBRES, tendencias, strict=True)}, {n: u(maximo) for n in ns},
                             {n: u(minimo) for n in ns}, u(precio), u(rompe))


def test_revision_de_temporalidades():
    from probable.temporalidades import revisar
    assert revisar(_tf([1, 1, 1, 1, -1, -1, -1], 95), 0, 0, 1)["aprueba"]
    assert not revisar(_tf([1, 1, 1, 0, -1, -1, -1], 95), 0, 0, 1)["aprueba"]  # sin mayoría
    # lo que pasó con SPY y XLK: vender justo en el mínimo del día
    r = revisar(_tf([-1] * 7, 90.2), 0, 0, -1)
    assert not r["aprueba"] and "pegado al mínimo" in r["texto"]
    assert revisar(_tf([-1] * 7, 90.2, rompe=-1), 0, 0, -1)["aprueba"]  # si lo rompe, ya no es perseguir
    assert not revisar(None, 0, 0, 1)["aprueba"]


def test_velas_grandes_a_mano(corrida):
    """1 h y semana recalculadas con pandas para un momento cualquiera."""
    m = corrida[0]
    t = (cu.PREVIAS + 2) * 78 + 30  # 31 velas de hoy: 2 horas cerradas y 7 velas de la tercera
    a, c, h_, d = 3, m.x["c"][:, 3], m.x["h"][:, 3], cu.PREVIAS + 2
    horas = [h_[j * 78 + i: j * 78 + min(i + 12, 78)].max() for j in range(d) for i in range(0, 78, 12)]
    horas += [h_[d * 78: d * 78 + 12].max(), h_[d * 78 + 12: d * 78 + 24].max()]
    assert m.tf.maximo["1 h"][t, a] == max(*horas[-7:], h_[d * 78 + 24: t + 1].max())
    cie = [c[j * 78 + min(i + 11, 77)] for j in range(d) for i in range(0, 78, 12)] + [c[d * 78 + 11], c[d * 78 + 23]]
    mm, mp = np.mean(cie[-10:]), np.mean(cie[-11:-1])
    esperado = 1 if cie[-1] > mm > mp else -1 if cie[-1] < mm < mp else 0
    assert m.tf.tendencia["1 h"][t, a] == esperado
    x = _diarias()
    x = x.loc[(x.symbol == cu.ACTIVOS[a]) & (pd.to_datetime(x.fecha) < pd.Timestamp(m.fecha(t)))].set_index("fecha")
    x.index = pd.to_datetime(x.index)
    lunes = pd.Timestamp(m.fecha(t)) - pd.Timedelta(days=pd.Timestamp(m.fecha(t)).day_of_week)
    desde = lunes - pd.Timedelta(weeks=20)
    assert m.tf.maximo["semana"][t, a] == pytest.approx(max(x.loc[x.index >= desde, "high"].max(), h_[d * 78: t + 1].max()))


def test_las_7t_solo_entran_aprobadas_y_todas_escriben_la_revision(corrida):
    _, v, ops, memoria = corrida
    x = ops.loc[ops.cuenta.str.contains("-7")]
    assert len(x) and x.revision.map(lambda q: q["aprueba"]).all()
    assert ops.loc[ops.cuenta.isin(cu.ESTILOS)].revision.map(lambda q: len(q["texto"]) > 20).all()
    assert any(k.startswith(cu.REGLA_7T) for k in memoria)
    assert "H1" in h.tabla_7t(v, ops)


def test_analizar_un_activo_da_lo_mismo_que_las_matrices(datos, corrida):
    from probable.temporalidades import NOMBRES, analizar
    b, _ = datos
    m, dd = corrida[0], _diarias()
    for a, t in ((0, (cu.PREVIAS + 1) * 78 + 5), (3, (cu.PREVIAS + 2) * 78 + 30), (8, (cu.PREVIAS + 3) * 78 + 60)):
        n = cu.ACTIVOS[a]
        r = analizar(dd.loc[dd.symbol == n], m.cierres[t], 1, b.loc[b.symbol == n])
        for q in (*NOMBRES, "hoy"):
            assert r["plazos"][q]["maximo"] == pytest.approx(m.tf.maximo[q][t, a]), (q, n)
            assert r["plazos"][q]["minimo"] == pytest.approx(m.tf.minimo[q][t, a]), (q, n)
            if q != "hoy":
                assert r["plazos"][q]["tendencia"] == m.tf.tendencia[q][t, a], (q, n)
    solo = analizar(dd.loc[dd.symbol == "SPY"], pd.Timestamp("2024-03-15 16:05", tz="America/New_York"), -1)
    assert list(solo["plazos"]) == ["mes", "semana", "día"] and solo["resumen"] in ("a favor", "en contra", "mixto")
    assert solo["precio"] == dd.loc[(dd.symbol == "SPY") & (dd.fecha == datetime(2024, 3, 15).date()), "close"].item()


def test_reducir_cierra_la_mitad_y_la_plata_cuadra():
    c = cu.abrir("x", {"estilo": "tendencia"}, "h")
    cu.ejecutar(c, {"activo": "SPY", "dir": 1, "razon": "r", "estilo": "tendencia", "sit": "s"}, 100.0, 100.0, 1.0, "h", "2024-01-02", None)
    antes = c["pos"]["SPY"]["acciones"]
    a = cu.ejecutar(c, {"activo": "SPY", "dir": 1, "reducir": 0.5, "razon": "seguimiento"}, 101.0, 101.0, 1.0, "h", "2024-01-02", None)[0]
    assert a["que"] == "reduce" and c["pos"]["SPY"]["acciones"] == pytest.approx(antes / 2)
    b = cu.ejecutar(c, {"activo": "SPY", "dir": 0, "razon": "fin"}, 99.0, 99.0, 1.0, "h", "2024-01-02", None)[0]
    assert c["caja"] - cu.CAPITAL == pytest.approx(a["usd"] + b["usd"], abs=0.01)


def test_seguimiento_decide(monkeypatch):
    def caso(tend, d=1, rompe=0, precio=95.0):
        m = cu.Mercado(None, None, None, None, {"c": np.array([[precio]])}, tf=_tf(tend, precio, rompe=rompe))
        return cu.seguir(m, 0, 0, {"dir": d, "precio": 95.0, "revision": {"a_favor": 6}})["decision"]
    assert caso([1, 1, 1, 1, 1, 0, 0]) == "mantener"
    assert caso([1, 1, 1, 0, 0, 0, -1]) == "reducir"
    assert caso([-1, -1, -1, -1, 1, 1, 1]) == "voltear"
    assert caso([-1] * 7, precio=90.2) == "salir"  # en contra, pero no vende pegado al mínimo


def test_las_7s_siguen_la_operacion(corrida):
    _, v, ops, _ = corrida
    s = ops.loc[ops.cuenta.str.endswith("-7s")]
    assert s.razon_salida.str.startswith("seguimiento").any()
    assert not ops.loc[~ops.cuenta.str.endswith("-7s")].razon_salida.str.startswith("seguimiento").any()
    assert "H1" in h.tabla_7s(v, ops)


def test_reconoce_a_quien_toca_un_titular():
    assert h.tocados("Fed's Powell Signals Patience On Rates") == ["SPY", "QQQ", "IWM", "DIA", "GLD", "TLT"]
    assert h.tocados("Copper Hits Record High") == ["FCX"]
    assert h.tocados("FedEx Beats Estimates; Federated Hermes Rises") == []


def test_en_vivo_lee_todos_los_titulares(monkeypatch):
    crudos = [{"created_at": "2024-01-02T15:00:00Z", "headline": "Tesla Recalls Cars", "symbols": []},
              {"created_at": "2024-01-02T15:01:00Z", "headline": "Apple Among 20 Movers", "symbols": list("ABCDE")},
              {"created_at": "2024-01-02T15:02:00Z", "headline": "Something Else", "symbols": ["NVDA"]}]
    pedidos = []
    monkeypatch.setattr(h, "_pedir", lambda ruta, q, pausa=0.0: pedidos.append(q) or {"news": crudos, "next_page_token": None})
    ns = h.titulares(h.datetime(2024, 1, 2, 14), h.datetime(2024, 1, 2, 16), todos=True)
    assert [n["simbolos"] for n in ns] == [["TSLA"], [], ["NVDA"]] and "symbols" not in pedidos[0]


def test_labcm4_solo_compra_y_mide_contra_la_canasta(datos):
    from herramientas import labcm4
    m = cu.mercado(*datos)
    dias = list(range(cu.PREVIAS, DIAS))
    d = labcm4.medir(m, dias)
    _, ops, _ = h.simular(m, dias, labcm4.cuentas())
    o = ops.loc[ops.cuenta == "fuerza-alza"]
    assert len(o) and (o.dir == 1).all() and d.ops.sum() == len(o)
    q = o.iloc[0]  # la canasta a mano, para la primera operación
    i, j = (int(np.flatnonzero([c.isoformat() == z for c in m.cierres])[0]) + 1 for z in (q.entro, q.hora))
    primera = o.loc[o.entro.str[:10] == q.entro[:10]]
    if len(primera) == 1:
        assert d.elegir.iloc[0] == pytest.approx((q.bruto_pb - 1e4 * np.mean(m.x["o"][j] / m.x["o"][i] - 1)) / cu.PUESTOS, abs=0.01)
    assert "Veredicto" in labcm4.tabla(d)
