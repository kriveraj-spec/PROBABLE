"""Pieza de eventos del cerebro (LAB-62): junta subastas, no mira adelante y aprende a poner fuerza donde gana."""

from datetime import date, timedelta

import numpy as np
import pandas as pd

from probable import cerebro_eventos as ce


def _ses(n=900):
    d, out = date(2016, 1, 4), []
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def test_subastas_cercanas_se_juntan():
    ses = _ses(60)
    tlt = pd.Series(np.linspace(100, 110, 60), index=ses)
    ev = ce.subastas(ses, [ses[20], ses[21], ses[40]], tlt)
    assert len(ev) == 2 and ev.iloc[0].entrada == ses[15] and ev.iloc[0].salida == ses[21]


def test_aprende_cuando_poner_fuerza_sin_mirar_adelante():
    rng = np.random.default_rng(0)
    ses = _ses()
    precio = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.01, len(ses)))), index=ses)
    filas = []
    for i in range(70, len(ses) - 3, 6):
        bueno = precio.iloc[i - 1] > precio.iloc[i - 21]  # la tendencia previa decide si el evento gana
        filas.append({"tipo": "subasta", "activo": "TLT", "dir": 1, "entrada": ses[i], "salida": ses[i + 2],
                      "r": 0.02 if bueno else -0.02, "dias": 2})
    ev = ce.contexto(pd.DataFrame(filas), {"TLT": precio})
    v, m = ce.recorrer(ev, {"TLT": 0.0002})
    tarde = v.iloc[len(v) // 2:]
    assert tarde.loc[tarde.neto > 0, "fuerza"].mean() > tarde.loc[tarde.neto < 0, "fuerza"].mean() + 0.2
    assert v.iloc[0].fuerza == 0.5  # sin experiencia toma la mitad
    # Cambiar el resultado de un evento no cambia las decisiones tomadas antes de que termine.
    ev2 = ev.copy()
    ev2.loc[len(ev2) - 1, "r"] *= -1
    v2, _ = ce.recorrer(ev2, {"TLT": 0.0002})
    assert np.allclose(v.fuerza.to_numpy(), v2.fuerza.to_numpy())
    assert ce.Meta.de_dict(m.a_dict()).predecir(v.iloc[-1].to_dict()) == m.predecir(v.iloc[-1].to_dict())


def test_vivo_muestra_proximos_eventos_con_fuerza():
    from herramientas import eventos_vivo as evv
    ses = _ses(400)
    hoy = ses[350]
    ev = evv.proximos(hoy, ses, [ses[355], ses[356]], [ses[352]])
    assert set(ev.tipo) == {"subasta", "fed"} and ev.r.isna().all()
    rng = np.random.default_rng(3)
    p = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.01, len(ses)))), index=ses)
    d = evv.decidir(ev, {"TLT": p, "SPY": p}, ce.Meta())
    assert ((d.fuerza >= 0) & (d.fuerza <= 1)).all()
    texto = evv.informe(d, hoy)
    assert "víspera de la Fed" in texto and "subasta del Tesoro" in texto


def test_seccion_lee_el_archivo_de_subastas(tmp_path, monkeypatch):
    """En vivo falló con AttributeError: filtraba líneas vacías después de leerlas como JSON."""
    from datetime import UTC, datetime

    from herramientas import eventos_vivo as evv
    archivo = tmp_path / "subastas.jsonl"
    archivo.write_text('{"fecha": "2026-12-22", "visto_en": "2026-12-17T16:00:00+00:00"}\n\n', encoding="utf-8")
    monkeypatch.setattr(evv, "SUBASTAS", archivo)
    ses = evv.sesiones(datetime(2025, 9, 1).date(), datetime(2026, 12, 31).date())
    p = pd.Series(100 * np.exp(np.cumsum(np.random.default_rng(5).normal(0, 0.01, len(ses)))), index=ses)
    monkeypatch.setattr(evv, "cierres_diarios", lambda *a, **k: {"TLT": p, "SPY": p})
    texto = evv.seccion(False, datetime(2026, 12, 17, 16, 0, tzinfo=UTC))
    assert "subasta del Tesoro" in texto


def test_rebalanceo_aparece_y_solo_decide_con_el_cierre_de_la_senal():
    from datetime import date

    from herramientas import eventos_vivo as evv
    ses = evv.sesiones(date(2026, 11, 1), date(2026, 12, 31))
    spy = pd.Series(np.linspace(100, 110, len(ses)), index=ses)  # SPY gana en el mes
    tlt = pd.Series(100.0, index=ses)
    antes = {"SPY": spy.loc[spy.index < date(2026, 12, 23)], "TLT": tlt.loc[tlt.index < date(2026, 12, 23)]}
    d = evv.rebalanceo(date(2026, 12, 22), antes)
    assert len(d) == 1 and d.iloc[0].dir == 0 and str(d.iloc[0].entrada) == "2026-12-23"
    d = evv.rebalanceo(date(2026, 12, 23), {"SPY": spy, "TLT": tlt})
    assert d.iloc[0].dir == 1 and d.iloc[0].fuerza == 1.0
    texto = evv.informe(d, date(2026, 12, 23))
    assert "largo TLT / corto SPY" in texto
    assert evv.rebalanceo(date(2026, 12, 2), {"SPY": spy, "TLT": tlt}).empty  # señal a más de 10 sesiones
    d = evv.rebalanceo(date(2026, 12, 28), {"SPY": spy, "TLT": tlt})  # ya abierta: no pide un rango al revés
    assert len(d) == 1 and d.iloc[0].dir == 1
