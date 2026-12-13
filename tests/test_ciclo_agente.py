"""Extremo a extremo del ciclo diario del agente con datos sintéticos y sin red:
pronóstico → diario de aciertos → cuentas simuladas → informe, sesión a sesión."""

import json

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal

from herramientas import cuenta_simulada, informe_agente, pronostico_diario, vigilar_tom


def test_ciclo_diario_completo(tmp_path, monkeypatch):
    sesiones = mcal.get_calendar("NYSE").valid_days("2026-12-09", "2027-03-01", tz=None)[:35]
    rng = np.random.default_rng(7)
    cierres = pd.DataFrame({a: 100 * np.cumprod(1 + rng.normal(0.0003, 0.012, len(sesiones)))
                            for a in pronostico_diario.ACTIVOS}, index=sesiones)
    vix = pd.Series(18 + 4 * rng.random(len(sesiones)), index=sesiones)
    cal = {a: rng.standard_normal(4000) for a in pronostico_diario.ACTIVOS}
    for mod, nombre, ruta in ((pronostico_diario, "DIARIO", "pronosticos.jsonl"), (pronostico_diario, "DETALLE", "p.md"),
                              (pronostico_diario, "RESUMEN", "Pronostico_diario.md"), (cuenta_simulada, "RESUMEN", "Cuenta.md"),
                              (informe_agente, "SALIDA", "informe.md")):
        monkeypatch.setattr(mod, nombre, tmp_path / ruta)
    monkeypatch.setattr(pronostico_diario, "calibracion", lambda h=5: cal)
    monkeypatch.setattr(pronostico_diario, "vix_vivo", lambda: vix)
    monkeypatch.setattr(informe_agente.decisor, "DECISIONES", tmp_path / "no_existe.jsonl")

    for k in range(1, len(sesiones) + 1):  # una corrida de la rutina por cierre
        monkeypatch.setattr(vigilar_tom, "descargar", lambda simbolos=None, campo="close", k=k: (cierres if campo == "close" else cierres * 0.999).iloc[:k][simbolos or list(cierres)])
        pronostico_diario.main()
        pronostico_diario.main()  # repetir el mismo día no duplica
    original = pronostico_diario.DIARIO.read_bytes()
    cuenta_simulada.main()
    assert pronostico_diario.DIARIO.read_bytes() == original

    diario = [json.loads(x) for x in (tmp_path / "pronosticos.jsonl").read_text(encoding="utf-8").splitlines()]
    claves = [(p["fecha"], p["activo"], p["h"]) for p in diario]
    assert len(claves) == len(set(claves))
    assert {p["h"] for p in diario} == {1, 2, 5}
    diario = [p for p in diario if p["h"] == 5]
    por_activo = pd.Series([p["activo"] for p in diario]).value_counts()
    assert por_activo["SPY"] == len(sesiones)
    assert por_activo["GLD"] == len(sesiones) - 20  # el oro espera 20 sesiones de su propia volatilidad
    calificados = [p for p in diario if "resultado" in p]
    assert sum(p["activo"] == "SPY" for p in calificados) == len(sesiones) - 5
    assert all("promesa_cumplida" in p["decision"] for p in calificados)  # la bitácora juzga cada decisión
    for p in calificados:  # cada calificación usa el cierre 5 sesiones después
        i = sesiones.get_loc(pd.Timestamp(p["fecha"]))
        assert np.isclose(p["resultado"]["r"], cierres[p["activo"]].iloc[i + 5] / p["cierre"] - 1)

    resumen = (tmp_path / "Pronostico_diario.md").read_text(encoding="utf-8")
    assert "calificados" in resumen and "Calibración" in resumen
    assert not any(f"{c:.2f}" in resumen for c in cierres["SPY"])  # solo agregados, sin precios
    cuentas = (tmp_path / "Cuenta.md").read_text(encoding="utf-8")
    assert "mantener SPY" in cuentas and "Sorpresas" in cuentas and "apertura (LAB-23)" in cuentas
    informe = (tmp_path / "informe.md").read_text(encoding="utf-8")
    assert sesiones[-1].strftime("%Y-%m-%d") in informe and "Cómo van mis cuentas simuladas" in informe
    assert "pronósticos ya calificados" in informe
    anexo = informe.split("## Dirección de SPY en simulación paralela")[1]
    assert anexo.count("P(sube)") == 3 and anexo.count("incluidas abstenciones") == 3
