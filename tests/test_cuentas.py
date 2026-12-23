"""Cuentas simuladas (LAB-CM1): no miran el futuro, la plata cuadra y las reglas de vida se cumplen."""

from datetime import UTC, datetime

import numpy as np
import pandas as pd
import pytest

from herramientas import cuentas as h
from probable import cuentas as cu

DIAS = 14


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
    m = cu.mercado(*datos)
    return (m, *h.simular(m, list(range(cu.PREVIAS, DIAS))))


def test_no_mira_el_futuro(datos):
    b, s = datos
    T = (cu.PREVIAS + 1) * 78 + 40
    corte = s.market_open.iloc[cu.PREVIAS + 1].tz_convert("UTC") + 40 * cu.VELA
    b2 = b.copy()
    f = b2.timestamp >= corte
    b2.loc[f, ["open", "high", "low", "close"]] *= 3
    b2.loc[f, "volume"] = 9_999_999
    m1, m2 = cu.mercado(b, s), cu.mercado(b2, s)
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
    assert len(list(tmp_path.iterdir())) == 8
