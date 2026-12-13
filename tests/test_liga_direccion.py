import pandas as pd

from herramientas import liga_direccion as L


def _p(inicio: str, r: float | None, p05=-0.01, p95=0.01, activo="SPY") -> dict:
    p = {"inicio": inicio, "activo": activo, "p05": p05, "p95": p95, "costo": 0.0002}
    if r is not None:
        p["resultado"] = {"r": r}
    return p


def test_ruptura_sigue_usa_solo_la_ventana_ya_cerrada():
    # La vela de 9:45 (franja 1) termina su ventana a las 11:45 (franja 9).
    d = [_p("2026-12-14 09:45:00-05:00", 0.02), _p("2026-12-14 11:45:00-05:00", 0.005),
         _p("2026-12-14 10:45:00-05:00", -0.02)]
    t = L.tabla(d)
    s = L.ruptura_sigue(t)
    fila = t.index[t.inicio == pd.Timestamp("2026-12-14 11:45:00-05:00")][0]
    assert s[fila] == 1.0
    assert s[t.index[t.inicio == pd.Timestamp("2026-12-14 09:45:00-05:00")][0]] == 0.0


def test_apuesta_tardia_no_cuenta():
    d = [_p("2026-12-14 09:45:00-05:00", 0.01)]
    t = L.tabla(d)
    ap = [{"autor": "claude", "activo": "SPY", "inicio": "2026-12-14 09:45:00-05:00", "dir": 1,
           "hecho_en": "2026-12-14T15:20:00+00:00"},  # 10:20 NY: a tiempo
          {"autor": "tarde", "activo": "SPY", "inicio": "2026-12-14 09:45:00-05:00", "dir": 1,
           "hecho_en": "2026-12-14T17:00:00+00:00"}]  # 12:00 NY: ya se veía el resultado
    assert L.externas(t, ap, "claude")[0].iloc[0] == 1.0
    s, tardias = L.externas(t, ap, "tarde")
    assert s.iloc[0] == 0.0 and tardias == 1


def test_calificar_compara_con_la_deriva():
    d = [_p("2026-12-14 09:45:00-05:00", -0.01), _p("2026-12-15 09:45:00-05:00", 0.01)]
    t = L.tabla(d)
    r = L.calificar(t, pd.Series([-1.0, 1.0], index=t.index))
    assert r["acierto_%"] == 100.0
    assert abs(r["sobre_deriva_pb"] - 100.0) < 1e-9
    assert not r["candidato"]


def test_moneda_es_reproducible():
    t = L.tabla([_p("2026-12-14 09:45:00-05:00", 0.01), _p("2026-12-14 10:45:00-05:00", 0.01)])
    assert L.moneda(t).tolist() == L.moneda(t).tolist()


def test_linea_de_la_situacion(tmp_path, monkeypatch):
    import json

    from herramientas import situacion
    monkeypatch.setattr(situacion.cp, "RAIZ", tmp_path)
    assert situacion.linea_liga() == ""
    (tmp_path / "salidas").mkdir()
    (tmp_path / "salidas" / "liga_direccion.json").write_text(json.dumps({
        "siempre sube (deriva)": {"apuestas": 10, "acierto_%": 50.0, "sobre_deriva_pb": 0.0, "candidato": False},
        "moneda (control)": {"apuestas": 10, "acierto_%": 40.0, "sobre_deriva_pb": -3.0, "candidato": False}}))
    texto = situacion.linea_liga()
    assert "ninguna señal de dirección validada" in texto and "moneda" in texto and "siempre sube:" not in texto


def test_solo_cuenta_desde_el_pre_registro():
    d = [_p("2026-12-11 09:45:00-05:00", 0.01), _p("2026-12-14 09:45:00-05:00", 0.01)]
    assert L.liga(d, [])["siempre sube (deriva)"]["apuestas"] == 1


def test_linea_sin_apuestas_no_deja_puntos_sueltos(tmp_path, monkeypatch):
    from herramientas import situacion
    monkeypatch.setattr(situacion.cp, "RAIZ", tmp_path)
    (tmp_path / "salidas").mkdir()
    (tmp_path / "salidas" / "liga_direccion.json").write_text("{}")
    assert ". ." not in situacion.linea_liga()


def test_main_suma_los_votos_de_la_nube(tmp_path, monkeypatch):
    import json
    for n, ruta in (("DIARIO", "d.jsonl"), ("APUESTAS", "a.jsonl"), ("APUESTAS_NUBE", "c.jsonl"),
                    ("SALIDA", "l.json"), ("RESUMEN", "l.md")):
        monkeypatch.setattr(L, n, tmp_path / ruta)
    (tmp_path / "d.jsonl").write_text(json.dumps(_p("2026-12-14 09:45:00-05:00", 0.01)) + "\n", encoding="utf-8")
    voto = {"activo": "SPY", "inicio": "2026-12-14 09:45:00-05:00", "dir": 1, "hecho_en": "2026-12-14T15:20:00+00:00"}
    (tmp_path / "a.jsonl").write_text(json.dumps(voto | {"autor": "claude"}) + "\n", encoding="utf-8")
    (tmp_path / "c.jsonl").write_text(json.dumps(voto | {"autor": "codex"}) + "\n", encoding="utf-8")
    L.main()
    res = json.loads((tmp_path / "l.json").read_text(encoding="utf-8"))
    assert res["codex (en vivo)"]["apuestas"] == 1 and res["claude (en vivo)"]["apuestas"] == 1
