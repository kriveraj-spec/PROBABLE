import pandas as pd
import pytest

from herramientas import cuenta_paper as cp


def ctx(n=60, **k):
    idx = pd.bdate_range("2026-12-09", periods=n)
    cierres = pd.DataFrame({a: 100 + i * pd.Series(range(n), index=idx) * 0.1 for i, a in enumerate(cp.ETF)})
    return cp.Contexto(hoy=idx[-1], cierres=cierres, vix=k.get("vix", 20.0), siguiente=k.get("siguiente"),
                       sesiones=k.get("sesiones", []), agente=k.get("agente", {}), reportes=k.get("reportes", {}))


def test_estrategias_respetan_pesos_y_lista():
    c = ctx(agente={"SPY": 0.5, "QQQ": 0.8, "XXX": 1.0}, reportes={"AAPL": 1})
    for n, f in cp.ESTRATEGIAS.items():
        w = f(c)
        assert set(w) <= cp.PERMITIDOS, n
        assert sum(abs(v) for v in w.values()) <= 1 + 1e-9, n
    assert cp.vol_objetivo(c) == {"SPY": 0.75}
    assert cp.reportes(c) == {}  # AAPL no está permitido
    assert cp.momento_vivo(ctx(n=10)) == {} and cp.tendencia_viva(ctx(n=10)) == {}


def test_ventana_cambio_de_mes():
    ses = list(pd.bdate_range("2026-12-01", "2027-01-31"))
    assert cp.en_ventana_tom(pd.Timestamp("2026-12-31"), ses)
    assert cp.en_ventana_tom(pd.Timestamp("2027-01-05"), ses)  # 3.ª sesión de enero (bdate: 1, 4, 5)
    assert not cp.en_ventana_tom(pd.Timestamp("2026-12-15"), ses)


def test_libros_no_gastan_mas_de_lo_que_tienen_y_ordenes_con_topes():
    c = ctx()
    precios = c.cierres.iloc[-1]
    libros = cp.rebalancear({}, {n: f(c) for n, f in cp.ESTRATEGIAS.items()}, precios, "2027-03-01")
    for lb in libros.values():
        assert lb["efectivo"] >= -1e-6 and abs(lb["historia"][-1][1] - cp.CAPITAL_LIBRO) < 0.01 * cp.CAPITAL_LIBRO
    plan = cp.ordenes(cp.neto(libros), {}, precios, 100_000)
    assert plan and all(o["lado"] == "buy" for o in plan)
    with pytest.raises(RuntimeError):
        cp.ordenes(cp.neto(libros), {}, precios, 10_000)  # exposición mayor al patrimonio
    with pytest.raises(RuntimeError):
        cp.ordenes({"AAPL": 1}, {}, pd.Series({"AAPL": 100.0}), 100_000)


def test_clave_que_no_es_paper_no_opera(monkeypatch):
    monkeypatch.setattr("dotenv.load_dotenv", lambda *a, **k: None)
    monkeypatch.setenv("ALPACA_API_KEY", "AKFALSA")
    monkeypatch.setenv("ALPACA_SECRET_KEY", "x")
    with pytest.raises(RuntimeError, match="paper"):
        cp.cliente_paper()


def test_clave_paper_pasa_el_candado(monkeypatch):
    monkeypatch.setattr("dotenv.load_dotenv", lambda *a, **k: None)
    monkeypatch.setenv("ALPACA_API_KEY", "PKFALSA")
    monkeypatch.setenv("ALPACA_SECRET_KEY", "x")
    cli = cp.cliente_paper()  # no se conecta: solo construye el cliente
    assert "paper-api" in cli._base_url.value


def test_no_rebalancea_sin_el_cierre_de_hoy(monkeypatch, capsys):
    import numpy as np
    import pandas as pd

    from herramientas import cuenta_paper as cp

    cierres = pd.DataFrame({"SPY": [700.0, np.nan], "QQQ": [600.0, 601.0]},
                           index=pd.to_datetime(["2026-12-10", "2026-12-11"]))
    assert cp.incompletos(cierres) == ["SPY"]
    assert cp.incompletos(cierres.iloc[:1]) == []
    c = cp.Contexto(hoy=cierres.index[-1], cierres=cierres, vix=None, siguiente=None, sesiones=[], agente={}, reportes={})
    monkeypatch.setattr(cp, "cliente_paper", lambda: object())
    monkeypatch.setattr(cp, "contexto", lambda cli: c)
    monkeypatch.setattr(cp, "leer_libros", lambda: (_ for _ in ()).throw(AssertionError("no debía rebalancear")))
    cp.main([])
    assert "aún sin publicar (SPY)" in capsys.readouterr().out
