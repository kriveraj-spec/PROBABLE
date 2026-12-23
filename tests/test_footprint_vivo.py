import json
from datetime import UTC, datetime, timedelta

import numpy as np
import pandas as pd
import pytest

from herramientas import footprint as f
from herramientas import operaciones as op

AHORA = datetime(2026, 12, 23, 19, 7, tzinfo=UTC)


def operaciones(ini, horas, n=6000, precio=100.0, semilla=1):
    r = np.random.default_rng(semilla)
    t = pd.Timestamp(ini).tz_convert("UTC").tz_localize(None) + pd.to_timedelta(np.sort(r.random(n)) * horas * 3600, unit="s")
    return pd.DataFrame({"t": t.to_numpy("datetime64[ns]"), "precio": np.round(precio + np.cumsum(r.normal(0, precio * 1e-4, n)), 2),
                         "cantidad": r.lognormal(0, 1, n), "lado": r.choice([-1, 1], n)})


@pytest.fixture
def aislado(tmp_path, monkeypatch):
    for k, v in {"INFORME": "c/Footprint.md", "RESUMEN": "s/r.json", "DIARIO": "s/footprint", "NOTAS": "s/n.json", "PRIVADO": "d"}.items():
        monkeypatch.setattr(f, k, tmp_path / v)
    monkeypatch.setattr(op, "binance_vivo", lambda s, a, b: operaciones(a, 8))
    pedidos = []

    def dibujar(h, titulo, subtitulo, ruta, *resto):
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.touch()
    monkeypatch.setattr("herramientas.dibujo_footprint.dibujar", dibujar)  # el dibujo real se prueba en convertir

    def acciones(s, a, b, feed="sip"):
        pedidos.append((s, a, b))
        return operaciones(a, (b - a).total_seconds() / 3600, 3000)
    monkeypatch.setattr(op, "acciones", acciones)
    return tmp_path, pedidos


def test_mirar_escribe_todo_y_no_publica_acciones(aislado):
    base, pedidos = aislado
    r = f.mirar(AHORA)
    assert not r["avisos"] and set(r["miradas"]) == {"BTCUSDT", "ETHUSDT", "SPY", "QQQ", "NVDA"} and r["vota"] is False
    # La última vela de acciones ya pasó el retraso del SIP gratuito.
    assert max(b for _, _, b in pedidos) <= AHORA - f.RETRASO
    assert {p.name for p in (base / "s/footprint").glob("*.png")} == {"BTCUSDT.png", "ETHUSDT.png"}
    filas = [json.loads(x) for p in (base / "s/footprint").glob("*.jsonl") for x in p.read_text().splitlines()]
    assert filas and not {"volumen", "delta", "precio", "close"} & set(filas[0])
    assert "simulación" in (base / "c/Footprint.md").read_text()


def test_segunda_mirada_pide_solo_lo_nuevo_y_no_repite_filas(aislado):
    base, pedidos = aislado
    f.mirar(AHORA)
    antes = sum(len(p.read_text().splitlines()) for p in (base / "s/footprint").glob("*.jsonl"))
    pedidos.clear()
    f.mirar(AHORA)
    assert not pedidos
    assert sum(len(p.read_text().splitlines()) for p in (base / "s/footprint").glob("*.jsonl")) == antes
    f.mirar(AHORA + timedelta(minutes=15))
    assert all(b - a < timedelta(minutes=15) for _, a, b in pedidos) and pedidos


def test_seguir_califica_el_patron_anotado_y_no_el_recalculado(aislado):
    n = 28
    base = {c: 0.0 for c in f.GUARDA} | {"volumen": 1.0, "absorbe_ventas": False, "absorbe_compras": False}
    l = pd.DataFrame({"close": np.exp(np.arange(n) * 1e-3), **base}, index=pd.date_range("2026-12-23", periods=n, freq="15min", tz="UTC"))
    col = l.columns.get_loc("apilados")
    l.iloc[16, col] = 1    # se anota con una hora de atraso: no cuenta
    l.iloc[18, col] = -2   # se ve dos velas después de cerrar
    f.anotar("X", l.iloc[:21], AHORA)
    notas = {}
    f.seguir("X", l.iloc[:21], notas)
    assert not notas       # aún sin una hora por delante
    l["apilados"] = 0.0    # con velas nuevas el patrón desaparece y sale otro
    l.iloc[19, col] = 1
    f.anotar("X", l, AHORA)
    f.seguir("X", l, notas)
    assert notas == {"apilados": {f"X {l.index[18].isoformat()}": -40.0}}


def test_las_notas_con_la_regla_vieja_se_descartan(aislado):
    f.NOTAS.parent.mkdir(parents=True)
    f.NOTAS.write_text(json.dumps({"apilados": {"BTCUSDT viejo": 99.0}}))
    f.mirar(AHORA)
    notas = json.loads(f.NOTAS.read_text())
    assert notas["regla"] == f.REGLA and "BTCUSDT viejo" not in notas.get("apilados", {})


@pytest.mark.parametrize("lado", [True, False])
def test_convertir_csv_propio(tmp_path, lado):
    d = operaciones("2026-12-23T14:00:00Z", 2, 800)
    x = pd.DataFrame({"time": d.t.dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ"), "price": d.precio, "size": d.cantidad})
    if lado:
        x["side"] = np.where(d.lado > 0, "buy", "sell")
    x.to_csv(tmp_path / "mias.csv", index=False)
    tabla, dib = f.convertir(tmp_path / "mias.csv", 15, 6)
    t = pd.read_csv(tabla)
    assert (t.compra + t.venta).sum() == pytest.approx(d.cantidad.sum()) and dib.exists()
    if lado:
        assert t.delta.sum() == pytest.approx((d.cantidad * d.lado).sum())


def test_archivo_diario_de_binance(monkeypatch):
    import io
    import zipfile
    from types import SimpleNamespace
    for unidad in (10**3, 10**6):  # milisegundos hasta 2024, microsegundos desde 2025
        t0 = 1717545600 * unidad
        b = io.BytesIO()
        with zipfile.ZipFile(b, "w") as z:
            z.writestr("a.csv", f"1,10.5,2,1,1,{t0},True,True\n2,10.6,3,2,2,{t0 + unidad},False,True\n")
        monkeypatch.setattr(op.requests, "get", lambda *a, b=b, **k: SimpleNamespace(status_code=200, content=b.getvalue(), raise_for_status=lambda: None))
        d = op.binance_dia("BTCUSDT", datetime(2024, 6, 5).date())
        assert d.lado.tolist() == [-1, 1] and d.t.iloc[1] == pd.Timestamp("2024-06-05 00:00:01")


def test_espera_solo_con_la_bolsa_abierta():
    assert f.espera(AHORA) == pytest.approx((16 - 7 + 0.5) * 60)  # la vela de 19:00 está lista a las 19:16:30
    assert f.espera(datetime(2026, 12, 23, 23, 0, tzinfo=UTC)) is None
    assert f.espera(datetime(2026, 12, 25, 16, 0, tzinfo=UTC)) is None


def test_binance_en_vivo_no_pierde_ni_repite(monkeypatch):
    """Una API de mentira con páginas de 1000: el resultado debe ser exactamente lo que hay en el tramo."""
    from types import SimpleNamespace
    ini = datetime(2026, 12, 23, 10, 0, tzinfo=UTC)
    t0 = int(ini.timestamp() * 1000)
    horas = np.sort(np.random.default_rng(0).integers(t0 - 60_000, t0 + 2_760_000, 9000))
    todas = [{"a": i, "p": "1", "q": str(i), "f": i, "l": i, "T": int(t), "m": bool(i % 2), "M": True} for i, t in enumerate(horas)]

    def get(url, params, timeout):
        i = params["fromId"] if "fromId" in params else int(np.searchsorted(horas, params["startTime"]))
        return SimpleNamespace(raise_for_status=lambda: None, json=lambda: todas[i:i + 1000])
    monkeypatch.setattr(op.requests, "get", get)
    d = op.binance_vivo("X", ini, ini + timedelta(minutes=40))
    dentro = [x["a"] for x in todas if t0 <= x["T"] < t0 + 2_400_000]
    assert d.cantidad.astype(int).tolist() == dentro and d.t.is_monotonic_increasing


def test_no_pide_nada_a_alpaca_mientras_la_cuenta_paper_opera_al_cierre(aislado):
    _, pedidos = aislado
    fin = datetime(2026, 12, 23, 20, 32, tzinfo=UTC)
    assert set(f.mirar(fin)["miradas"]) == {"BTCUSDT", "ETHUSDT"} and not pedidos
    f.mirar(fin - timedelta(minutes=15))
    pedidos.clear()
    assert "SPY" in f.mirar(fin)["miradas"] and not pedidos
    f.mirar(fin + timedelta(minutes=46))
    assert pedidos
    pedidos.clear()
    noche = f.mirar(fin + timedelta(hours=5))
    assert not pedidos and noche["miradas"]["SPY"]["cierre_vela"].startswith("2026-12-23T21:00")
