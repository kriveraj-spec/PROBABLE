import json

import pandas as pd

from herramientas import apuesta_claude as A


def test_registra_a_tiempo_y_rechaza_tarde_o_repetida(tmp_path):
    ahora = pd.Timestamp("2026-12-14 10:45", tz="America/New_York").tz_convert("UTC")
    salida = tmp_path / "ap.jsonl"
    n, rech = A.registrar([{"activo": "SPY", "franja": 5, "dir": 1}, {"activo": "SPY", "franja": 1, "dir": -1},
                           {"activo": "SPY", "franja": 5, "dir": -1}], salida, ahora)
    assert n == 1 and len(rech) == 2
    x = json.loads(salida.read_text().splitlines()[0])
    assert x["autor"] == "claude" and pd.Timestamp(x["inicio"]) == pd.Timestamp("2026-12-14 10:45", tz="America/New_York")


def test_las_apuestas_entran_a_la_liga(tmp_path):
    from herramientas import liga_direccion as L
    ahora = pd.Timestamp("2026-12-14 10:40", tz="America/New_York").tz_convert("UTC")
    salida = tmp_path / "ap.jsonl"
    A.registrar([{"activo": "SPY", "franja": 5, "dir": -1}], salida, ahora)
    diario = [{"inicio": "2026-12-14 10:45:00-05:00", "activo": "SPY", "p05": -0.01, "p95": 0.01, "costo": 0.0002,
               "resultado": {"r": -0.004}}]
    r = L.liga(diario, L._leer(salida))["claude (en vivo)"]
    assert r["apuestas"] == 1 and r["acierto_%"] == 100.0


def test_contexto_avisa_sin_datos_de_hoy():
    ahora = pd.Timestamp("2026-12-14 10:40", tz="America/New_York").tz_convert("UTC")
    d = [{"inicio": "2026-12-11 10:45:00-05:00", "activo": "SPY", "cierre": 700.0, "p05": -0.01, "p95": 0.01}]
    assert "no apostar" in A.contexto(d, ahora)
