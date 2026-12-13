import json

import numpy as np
import pandas as pd

from herramientas import intradia_vivo as iv
from probable import intradia


def _barras(dias=3, simbolo="SPY", seed=0):
    rng = np.random.default_rng(seed)
    filas = []
    for d in pd.bdate_range("2026-12-09", periods=dias):
        t0 = pd.Timestamp(d.date()).tz_localize("America/New_York") + pd.Timedelta(hours=9, minutes=30)
        precio = 100.0
        for k in range(26):
            precio *= 1 + rng.normal(0, 0.002)
            filas.append({"symbol": simbolo, "timestamp": (t0 + pd.Timedelta(minutes=15 * k)).tz_convert("UTC"), "close": precio})
    return pd.DataFrame(filas)


def test_sesion_y_perfil():
    s = intradia.sesion(_barras(2))
    assert len(s) == 52 and s["franja"].min() == 0 and s["franja"].max() == 25
    assert np.isclose(intradia.perfil(s).sum(), 1.0)


def test_vivo_pronostica_califica_y_no_duplica():
    barras = _barras(3)
    vix = pd.Series(20.0, index=pd.bdate_range("2026-12-09", periods=3))
    cal = {"SPY": {"z": np.random.default_rng(1).standard_normal(5000), "perfil": pd.Series(1 / 26, index=range(26))}}
    d = iv.actualizar([], barras, vix, cal)
    assert len(d) == 2 * 18  # el primer día no tiene σ del cierre anterior; 18 franjas con 2 h por delante
    assert all("resultado" in p for p in d)
    assert all(p["p05"] < 0 < p["p95"] and 0 < p["tamano"] <= 1 for p in d)
    p = d[0]
    i = barras.index[(barras["symbol"] == "SPY") & (pd.to_datetime(barras["timestamp"]).dt.tz_convert("America/New_York").astype(str) == p["inicio"])][0]
    assert np.isclose(p["resultado"]["r"], barras.at[i + 8, "close"] / p["cierre"] - 1)
    assert len(iv.actualizar(d, barras, vix, cal)) == len(d)
    json.dumps(d)  # el diario se guarda en JSON: sin tipos de numpy (falló en vivo el 2026-12-10)


def test_solo_entra_si_la_ventaja_supera_el_costo():
    c = intradia.costo_ida_vuelta("SPY")
    assert 2e-4 < c < 3e-4
    assert intradia.decidir(c * 1.1, "SPY")[0] and not intradia.decidir(c * 0.9, "SPY")[0]
    assert intradia.costo_ida_vuelta("XLF") > c


def test_cripto_dia_completo_y_costo():
    t = pd.date_range("2026-12-09", periods=96 * 2, freq="15min", tz="UTC")
    b = pd.DataFrame({"timestamp": t, "close": 100.0})
    s = intradia.sesion(b, cripto=True)
    assert len(s) == 192 and s["franja"].max() == 95
    assert intradia.costo_ida_vuelta("BTC/USD") > 2 * intradia.TARIFA_CRIPTO


def _contexto():
    vix = pd.Series(20.0, index=pd.bdate_range("2026-12-09", periods=10))
    perfil = pd.Series(1 / 25, index=range(26))
    perfil.loc[0] = np.nan  # instantánea antigua de la nube
    cal = {"SPY": {"z": np.linspace(-4, 4, 301), "perfil": perfil}}
    return vix, cal


def test_apertura_mismo_perfil_en_historico_y_en_vivo():
    barras = _barras(2)
    vix, cal = _contexto()
    s = intradia.sesion(barras)
    assert intradia.perfil(s).iloc[0] == 0
    tabla = intradia.tabla(s, vix / 100, cal["SPY"]["perfil"])
    d = iv.actualizar([], barras, vix, cal)
    assert len(tabla) == len(d) == 18
    assert np.isclose(d[0]["s"], 0.2 * np.sqrt(8 / 25 / 252))
    assert np.allclose(tabla["s"], [p["s"] for p in d])
    json.dumps(d, allow_nan=False)


def test_historial_invalido_se_audita_sin_reemitir_ni_aprender():
    barras = _barras(5)
    vix, cal = _contexto()
    d = iv.actualizar([], barras, vix, cal)
    d[0].update(s=float("nan"), p05=float("nan"), p_caida=0, entrar=True)
    d = iv.actualizar(d, barras, vix, cal)
    assert len(d) == 72 and iv.agregados(d)["calificados"] == 71
    assert iv.agregados(d)["excluidos"] == 1
    assert "resultado_original" in d[0] and "resultado" not in d[0]
    assert d[0]["p_caida"] is None and not d[0]["entrar"]
    copia = json.loads(json.dumps(d, allow_nan=False))
    assert iv.actualizar(d, barras, vix, cal) == copia


def test_hueco_no_desplaza_el_objetivo_y_se_puede_completar():
    barras = _barras(2)
    vix, cal = _contexto()
    d = iv.actualizar([], barras.drop(index=34), vix, cal)
    assert "resultado" not in d[0]
    assert np.isclose(d[1]["resultado"]["r"], barras.at[35, "close"] / barras.at[27, "close"] - 1)
    d = iv.actualizar(d, barras, vix, cal)
    assert np.isclose(d[0]["resultado"]["r"], barras.at[34, "close"] / barras.at[26, "close"] - 1)


def test_misma_memoria_por_lotes_y_sin_aprender_del_futuro():
    barras = _barras(6)
    vix, cal = _contexto()
    completo = iv.actualizar([], barras, vix, cal)
    assert any(p["ajuste"] != 1 for p in completo)
    d = []
    for fin in (45, 97, 119, len(barras)):
        d = iv.actualizar(d, barras.iloc[:fin], vix, cal)
    assert completo == d
    # El primer ajuste solo puede ocurrir después del vencimiento número 40.
    assert all(p["ajuste"] == 1 for p in d[:47])
    assert d[47]["ajuste"] != 1
    parcial = completo[:40] + completo[41:]
    repuesto = iv.actualizar(parcial, barras, vix, cal)
    assert repuesto[-1] == completo[40]


def test_vigencia_desde_cierre_de_vela_hasta_dos_horas():
    vix, cal = _contexto()
    d = iv.actualizar([], _barras(2).iloc[:27], vix, cal)
    t = pd.Timestamp(d[0]["inicio"]) + iv.VELA
    assert not iv.vigentes(d, t - pd.Timedelta(seconds=1))
    assert iv.vigentes(d, t)["SPY"] == d[0]
    assert not iv.vigentes(d, t + iv.HORIZONTE)
    d.append(dict(d[0], inicio=str(t), s=np.nan))
    assert not iv.vigentes(d, t + iv.VELA)


def test_cripto_apertura_y_fin_de_dia_utc():
    t = pd.date_range("2026-12-09", periods=192, freq="15min", tz="UTC")
    barras = pd.DataFrame({"timestamp": t, "symbol": "BTC/USD", "close": 100 + np.sin(np.arange(192))})
    vix, cal = _contexto()
    perfil = pd.Series(1 / 95, index=range(96))
    perfil.loc[0] = np.nan
    cal["BTC/USD"] = {"z": cal["SPY"]["z"], "perfil": perfil}
    d = iv.actualizar([], barras, vix, cal)
    assert len(d) == 88
    assert all(iv.valido(p) and "resultado" in p for p in d)
    assert pd.Timestamp(d[-1]["inicio"]) + iv.HORIZONTE == t[-1]


def test_mezcla_solo_cambia_tras_cerrar_la_sesion():
    from herramientas.evaluar_memoria_2h import intervalo, mezclar

    prueba = pd.DataFrame({"fecha": [1, 1, 2, 2, 3], "s": 1.0, "ajuste": 2.0, "r": 0.0})
    pesos = mezclar(prueba, -1, 1)
    assert pesos.iloc[0] == pesos.iloc[1] == 0.5
    assert pesos.iloc[2] == pesos.iloc[3] < 0.5
    prueba.loc[2:3, "r"] = 3.0
    revisados = mezclar(prueba, -1, 1)
    pd.testing.assert_series_equal(pesos.iloc[:4], revisados.iloc[:4])
    assert revisados.iloc[4] > pesos.iloc[4]
    assert np.allclose(intervalo(pd.Series([0.5] * 30)), 0.5)


def test_error_de_escritura_conserva_el_diario(tmp_path, monkeypatch):
    import pytest

    ruta = tmp_path / "intradia.jsonl"
    monkeypatch.setattr(iv, "DIARIO", ruta)
    iv.guardar([{"numero": 1}])
    with pytest.raises(ValueError):
        iv.guardar([{"numero": 2}, {"numero": np.nan}])
    assert json.loads(ruta.read_text()) == {"numero": 1}
    assert list(tmp_path.iterdir()) == [ruta]


def test_winkler_igual_al_de_lab24():
    from herramientas.lab24 import winkler

    r = np.array([-0.03, 0.0, 0.02])
    assert np.allclose(intradia.winkler(-0.01, 0.01, r), winkler(-0.01, 0.01, r))


def test_vivo_aplica_la_mezcla_aprendida_por_sesion():
    barras = _barras(6)
    vix, cal = _contexto()
    d = iv.actualizar([], barras, vix, cal)
    for p in d:
        assert np.isclose(p["ajuste"], 1 + p["peso_memoria"] * (p["ajuste_memoria"] - 1))
        assert 0.005 <= p["peso_memoria"] <= 0.995
    por_dia = {}
    for p in d:
        por_dia.setdefault(p["fecha"], set()).add(p["peso_memoria"])
    assert all(len(v) == 1 for v in por_dia.values())  # un solo peso por sesión
    assert por_dia[d[0]["fecha"]] == {0.5}
    # El peso de cada sesión sale solo de las sesiones anteriores.
    cuantiles = np.quantile(cal["SPY"]["z"], intradia.pn.CUANTILES)
    fechas = sorted(por_dia)
    previas = [iv._perdidas(p, cuantiles) for p in d if p["fecha"] < fechas[3] and "resultado" in p]
    assert por_dia[fechas[3]] == {intradia.pesos_mezcla(*zip(*previas))[1]}


def test_diario_anterior_sin_mezcla_usa_su_ajuste_como_memoria():
    p = {"fecha": "2026-12-09", "s": 0.01, "ajuste": 2.0, "resultado": {"r": 0.0}}
    _, base, memoria = iv._perdidas(p, np.array([-1.0, 0.0, 1.0]))
    assert np.isclose(base, 0.02) and np.isclose(memoria, 0.04)


def test_escala_con_la_sesion_en_curso_sin_mirar_adelante():
    barras = _barras(3)
    vix, cal = _contexto()
    base = iv.actualizar([], barras, vix, cal)
    cal["SPY"]["escala"] = iv.ESCALA_SESION
    nueva = iv.actualizar([], barras, vix, cal)
    assert len(base) == len(nueva) and all(p["escala"] == iv.ESCALA_SESION for p in nueva)
    aperturas = [(a, b) for a, b in zip(base, nueva) if pd.Timestamp(a["inicio"]).strftime("%H:%M") == "09:30"]
    assert aperturas and all(np.isclose(a["s"], b["s"]) for a, b in aperturas)  # λ = 0 al abrir
    assert any(not np.isclose(a["s"], b["s"]) for a, b in zip(base, nueva))
    corto = iv.actualizar([], barras.iloc[:40], vix, cal)  # cortar el futuro no cambia lo ya pronosticado
    assert all(np.isclose(p["s"], q["s"]) for p, q in zip(corto, nueva))


def test_memoria_ignora_pronosticos_de_otra_escala():
    barras = _barras(6)
    vix, cal = _contexto()
    viejo = iv.actualizar([], barras.iloc[:104], vix, cal)  # escala anterior (sin etiqueta)
    cal["SPY"]["escala"] = iv.ESCALA_SESION
    d = iv.actualizar([dict(p) for p in viejo], barras, vix, cal)
    nuevos = [p for p in d if p.get("escala") == iv.ESCALA_SESION]
    assert nuevos and all(p["ajuste_memoria"] == 1 for p in nuevos[:40])  # empieza de cero


def test_calibracion_compacta_del_repositorio(tmp_path, monkeypatch):
    z = np.random.default_rng(0).normal(size=5000)
    c = iv.compactar({"X": {"z": z, "perfil": None}}, puntos=2001)["X"]["z"]
    assert len(c) == 2001 and np.isclose(np.quantile(c, 0.05), np.quantile(z, 0.05), atol=1e-3)
    d = np.load(iv.CAL_REPO, allow_pickle=True)["cal"].item()
    assert iv._vigente(d)
    monkeypatch.setattr(iv, "CAL", tmp_path / "no_existe.npz")
    assert iv._vigente(iv.calibracion())
