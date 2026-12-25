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


def _dos_dias(c0, o1, c1):
    idx = pd.to_datetime(["2026-12-28", "2026-12-29"])
    return pd.DataFrame({"SPY": [c0, c1]}, index=idx), pd.DataFrame({"SPY": [c0, o1]}, index=idx)


def test_lo_comprado_paga_la_apertura_siguiente_y_no_el_cierre_en_que_se_decidio(monkeypatch):
    monkeypatch.setattr(cp, "COSTO", 0.0)
    libros = cp.rebalancear({}, {"x": {"SPY": 1.0}}, pd.Series({"SPY": 100.0}), "2026-12-28")
    cierres, aperturas = _dos_dias(100.0, 103.0, 104.0)
    assert libros["x"]["acciones"] == {"SPY": 60.0}
    cp.poner_al_dia(libros, cierres, aperturas)
    assert cp.valor(libros["x"], cierres.iloc[-1]) == pytest.approx(6000 + 60 * (104 - 103))  # no 60 × 4
    cp.poner_al_dia(libros, cierres, aperturas)  # no se corrige dos veces
    assert cp.valor(libros["x"], cierres.iloc[-1]) == pytest.approx(6060)


def test_dividendos_solo_para_lo_que_ya_se_tenia_y_division_de_acciones(monkeypatch):
    monkeypatch.setattr(cp, "COSTO", 0.0)
    base = {"efectivo": 0.0, "acciones": {"SPY": 60.0}, "historia": []}
    marca = {"fecha": "2026-12-28", "precios": {"SPY": 100.0}}
    # dividendo de 1: Alpaca reajusta el cierre anterior de 100 a 99 y el precio abre en 99
    cierres, aperturas = _dos_dias(99.0, 99.0, 99.0)
    viejas = {"x": {**base, "acciones": {"SPY": 60.0}, "marca": {**marca, "ordenes": {}}}}
    nuevas = {"x": {**base, "acciones": {"SPY": 60.0}, "marca": {**marca, "ordenes": {"SPY": 60.0}}}}
    assert cp.poner_al_dia(viejas, cierres, aperturas)["x"]["efectivo"] == pytest.approx(60)
    assert cp.poner_al_dia(nuevas, cierres, aperturas)["x"]["efectivo"] == pytest.approx(60)  # sin dividendo, pero compró a 99
    # división 2 por 1: el cierre anterior pasa de 100 a 50
    cierres, aperturas = _dos_dias(50.0, 50.0, 51.0)
    lb = cp.poner_al_dia({"x": {**base, "acciones": {"SPY": 60.0}, "marca": {**marca, "ordenes": {}}}}, cierres, aperturas)["x"]
    assert lb["acciones"] == {"SPY": 120.0} and lb["efectivo"] == pytest.approx(0)


def test_una_orden_rechazada_no_pierde_el_dia_de_los_libros(tmp_path, monkeypatch):
    """17-dic-2026: Alpaca rechazó SPY, la corrida murió dos veces y los 13 libros se saltaron esa sesión."""
    from types import SimpleNamespace as N
    cierres = pd.DataFrame({a: [100.0, 101.0] for a in cp.ETF}, index=pd.to_datetime(["2026-12-16", "2026-12-17"]))
    c = cp.Contexto(hoy=cierres.index[-1], cierres=cierres, vix=20.0, siguiente=None, aperturas=cierres)
    mandadas = []

    def submit(r):
        if r.symbol == "SPY":
            raise RuntimeError("potential wash trade detected")
        mandadas.append(r.symbol)
        return N(id="1", status="accepted")

    cli = N(get_account=lambda: N(equity="100000"), get_all_positions=list, get_orders=list, submit_order=submit)
    for k, v in {"LIBROS_JSON": "l.json", "BITACORA": "o.jsonl", "RESUMEN": "r.md", "PARAR": "no"}.items():
        monkeypatch.setattr(cp, k, tmp_path / v)
    for modulo in ("paper_base", "paper_fomc", "paper_intradia", "paper_rebalanceo", "paper_subastas"):
        monkeypatch.setattr(f"herramientas.{modulo}.abiertas", lambda *a: {})
    monkeypatch.setattr(cp, "nube_activa", lambda: False)
    monkeypatch.setattr(cp, "cliente_paper", lambda: cli)
    monkeypatch.setattr(cp, "contexto", lambda _: c)
    cp.main(["--enviar"])
    assert "TLT" in mandadas and "XLV" in mandadas
    assert cp.leer_libros()["mantener_spy"]["historia"][-1][0] == "2026-12-17"
    assert "wash trade" in (tmp_path / "o.jsonl").read_text()


def test_libros_guardados_antes_del_arreglo_tambien_se_corrigen():
    """Sin `marca`, la última decisión sale de lo que tenía antes (`previas`) y lo que tiene ahora."""
    cierres, aperturas = _dos_dias(100.0, 103.0, 104.0)
    lb = {"efectivo": 0.0, "acciones": {"SPY": 10.0}, "previas": {"SPY": 4.0}, "historia": [["2026-12-28", 1000.0]]}
    assert cp.poner_al_dia({"x": lb}, cierres, aperturas)["x"]["efectivo"] == pytest.approx(-6 * 3)


def test_la_historia_se_corrige_una_sola_vez_y_guarda_lo_publicado():
    libros = {"x": {"efectivo": 5.0, "acciones": {"SPY": 1.0}, "historia": [["2026-12-23", 100.0], ["2026-12-24", 110.0], ["2026-12-28", 120.0]]}}
    dif = {"libros": {"x": {"2026-12-23": 1.0, "2026-12-24": -2.0}, "otro": {"2026-12-24": 1.0}}}
    for _ in range(2):
        cp.corregir_historia(libros, dif)
    assert libros["x"]["historia"] == [["2026-12-23", 101.0], ["2026-12-24", 108.0], ["2026-12-28", 118.0]]
    assert libros["x"]["efectivo"] == 3.0 and libros["x"]["historia_publicada"][1] == ["2026-12-24", 110.0]


def test_un_libro_nuevo_no_recibe_la_correccion_de_diciembre():
    libros = {"x": {"efectivo": 5.0, "acciones": {}, "historia": [["2026-12-28", 6000.0]]}}
    cp.corregir_historia(libros, {"libros": {"x": {"2026-12-24": 79.33}}})
    assert libros["x"]["efectivo"] == 5.0 and "historia_publicada" not in libros["x"]
