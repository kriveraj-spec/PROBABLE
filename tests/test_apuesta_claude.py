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


def _dia(activo, cierres, desde="09:30"):
    ini = pd.Timestamp(f"2026-12-14 {desde}", tz="America/New_York")
    return [{"inicio": str(ini + k * pd.Timedelta(minutes=15)), "activo": activo, "cierre": c, "p05": -0.01, "p95": 0.02}
            for k, c in enumerate(cierres)]


def test_numeros_calculados_a_mano():
    from herramientas import liga_direccion as L
    t = L.tabla(_dia("SPY", [100, 101, 102, 103, 104, 103, 102, 101, 102]) + _dia("QQQ", [200, 198]))
    n = A.numeros(t, "2026-12-14")
    s = n.loc["SPY"]
    assert s.hasta == "11:45"
    assert abs(s.hoy - 2.0) < 1e-9 and abs(s["2h"] - 2.0) < 1e-9 and abs(s["2h/banda"] - 1.0) < 1e-9
    assert abs(s["1h"] - 100 * (102 / 104 - 1)) < 1e-9 and abs(s.rango - 50) < 1e-9 and s["hoy-SPY"] == 0
    assert pd.isna(s.previo)  # sin sesión anterior en el diario
    # QQQ solo tiene dos velas: sin 1 h ni 2 h, y no se compara con un SPY que llega a otra hora.
    q = n.loc["QQQ"]
    assert abs(q.hoy + 1.0) < 1e-9 and pd.isna(q["1h"]) and pd.isna(q["2h"]) and pd.isna(q["hoy-SPY"])


def test_una_vela_faltante_no_corre_el_plazo():
    from herramientas import liga_direccion as L
    d = _dia("SPY", [100, 101, 102, 103, 104, 105])
    del d[1]  # falta la vela de hace una hora: el cambio de 1 h no se inventa con otra
    assert pd.isna(A.numeros(L.tabla(d), "2026-12-14").loc["SPY", "1h"])


def test_guarda_la_version_y_compara(tmp_path):
    from herramientas import liga_direccion as L
    ahora = pd.Timestamp("2026-12-14 10:40", tz="America/New_York").tz_convert("UTC")
    salida = tmp_path / "ap.jsonl"
    A.registrar([{"activo": "SPY", "franja": 5, "dir": 1}], salida, ahora)
    nueva = L._leer(salida)
    assert nueva[0]["version"] == A.VERSION
    vieja = [{k: v for k, v in nueva[0].items() if k != "version"} | {"activo": "QQQ"}]
    diario = [{"inicio": "2026-12-14 10:45:00-05:00", "activo": a, "p05": -0.01, "p95": 0.01, "costo": 0.0002,
               "resultado": {"r": r}} for a, r in (("SPY", 0.004), ("QQQ", -0.004))]
    texto = A.por_version(L.tabla(diario), vieja + nueva)[0]
    assert "versión 1: 0 % en 1" in texto and f"versión {A.VERSION}: 100 % en 1" in texto
    assert A.por_version(L.tabla(diario), vieja) == []


def test_previo_mide_el_salto_de_la_noche():
    from herramientas import liga_direccion as L
    ayer = [{"inicio": "2026-12-11 13:45:00-05:00", "activo": "SPY", "cierre": 100.0, "p05": -0.01, "p95": 0.01}]
    n = A.numeros(L.tabla(ayer + _dia("SPY", [96, 97])), "2026-12-14")
    assert abs(n.loc["SPY", "previo"] + 3.0) < 1e-9


def test_banda_es_la_vigente_al_empezar_las_dos_horas():
    from herramientas import liga_direccion as L
    d = _dia("SPY", [100, 100, 100, 100, 100, 100, 100, 100, 101])
    d[0] |= {"p05": -0.02, "p95": 0.02}
    d[-1] |= {"p05": -0.005, "p95": 0.005}  # la banda se estrecha después: mide las 2 h siguientes, no las pasadas
    assert abs(A.numeros(L.tabla(d), "2026-12-14").loc["SPY", "2h/banda"] - 0.5) < 1e-9
    d[0] |= {"p05": None, "p95": None}
    assert pd.isna(A.numeros(L.tabla(d), "2026-12-14").loc["SPY", "2h/banda"])
