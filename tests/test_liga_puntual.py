"""Disponibilidad nominal y voto local en sombra, con un diario sintético."""

import json
from datetime import date

import pandas as pd

from herramientas import cerebro_direccion, liga_puntual
from probable import intradia


def test_cron_fuera_de_plazo_y_alternativa_antes_del_limite():
    dia = date(2026, 12, 17)
    filas = liga_puntual.ventanas(dia)
    assert len(filas) == 5 and not any(f["coincidencias_nominales"] for f in filas)
    assert filas[0]["primera_descarga_ny"] == "2026-12-17T10:20:00-05:00"
    assert filas[-1]["limite_registro_ny"] == "2026-12-17T14:30:00-05:00"
    prueba = liga_puntual.ventanas(dia, (19, 22, 31))
    assert prueba[0]["coincidencias_nominales"] == ["2026-12-17T10:22:00-05:00"]


def test_festivo_cierre_corto_y_horario_de_verano():
    assert not liga_puntual.ventanas(date(2026, 12, 25))
    assert len(liga_puntual.ventanas(date(2026, 12, 24))) == 2
    verano = liga_puntual.ventanas(date(2027, 3, 15))
    assert verano[0]["primera_descarga_ny"] == "2027-03-15T10:20:00-04:00"


def test_comprobar_distingue_ausencia_de_vela_de_abstencion_sin_escribir(tmp_path, monkeypatch):
    monkeypatch.setattr(cerebro_direccion, "SALIDAS", tmp_path)
    diario = tmp_path / "intradia.jsonl"
    inicio = pd.Timestamp("2026-12-17 09:30", tz=intradia.ZONA)
    velas = [{"activo": "SPY", "inicio": (inicio + k * intradia.VELA).isoformat(),
              "cierre": 100 + k, "p05": -0.01, "p95": 0.01} for k in range(2)]
    for minuto in (5, 22, 35):
        ahora = inicio + pd.Timedelta(minutes=30 + minuto)
        monkeypatch.setattr(cerebro_direccion, "_ahora", lambda t=ahora: t.tz_convert("UTC"))
        corte = ahora - liga_puntual.DEMORA
        lote = [p for p in velas if pd.Timestamp(p["inicio"]) + intradia.VELA <= corte]
        contenido = "\n".join(map(json.dumps, lote))
        diario.write_text(contenido, encoding="utf-8")
        informe = liga_puntual.comprobar()
        assert informe["votos_posibles"] == int(minuto == 22)
        if minuto == 5:
            assert informe["entrega"]["estado"] == "sin vela de decisión"
        if minuto == 22:
            assert informe["entrega"]["abstenciones_propuestas"] == 1
        assert list(tmp_path.iterdir()) == [diario]
        assert diario.read_text(encoding="utf-8") == contenido
