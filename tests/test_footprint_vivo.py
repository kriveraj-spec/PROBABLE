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


def test_seguir_usa_la_hora_siguiente():
    n = 24
    l = pd.DataFrame({"close": np.exp(np.arange(n) * 1e-3), "absorbe_ventas": False, "absorbe_compras": False,
                      "apilados": 0, "divergencia": 0}, index=pd.date_range("2026-12-23", periods=n, freq="15min", tz="UTC"))
    l.iloc[18, l.columns.get_loc("apilados")] = -1
    l.iloc[22, l.columns.get_loc("apilados")] = 1  # aún sin una hora por delante
    notas = {}
    f.seguir("X", l, notas)
    assert list(notas["apilados"].values()) == [-40.0]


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
