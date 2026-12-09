from probable import informe


def _p(fecha, activo, r=None):
    p = {"fecha": fecha, "activo": activo, "h": 5, "cierre": 600.0, "vix": 18.0, "p05": -0.04, "p50": 0.003,
         "p95": 0.035, "p_sube": 0.55, "p_caida": 0.07, "tamano": 0.5, "ajuste": 1.0}
    if r is not None:
        p["resultado"] = {"r": r, "dentro": -0.04 <= r <= 0.035}
    return p


def test_sin_datos_lo_dice_y_no_inventa():
    t = informe.redactar([], [])
    assert "sin datos en vivo" in t and "No tengo ninguna señal de dirección validada" in t


def test_reporta_tamano_y_sorpresas():
    d = [_p("2026-12-10", "SPY", r=-0.07), _p("2026-12-11", "SPY", r=0.01), _p("2026-12-18", "SPY")]
    dec = [{"asunto": "¿Operar alguna señal propia (en simulación)?", "decision": "no operar", "razones": ["Ninguna validada."]}]
    t = informe.redactar(d, dec, {"mantener SPY": {"valor_final": 10100, "rendimiento": 0.01, "caida_maxima": -0.02, "sesiones": 7}})
    assert "como máximo 50 %" in t and "Sorpresa: SPY del 2026-12-10" in t and "más abajo" in t
    assert "50 % cayeron dentro del rango" in t and "No operar" in t and "10100 USD" in t


def test_nombra_mercados_pendientes_y_escala_propia():
    from probable import informe as inf
    base = {"fecha": "2026-12-10", "h": 5, "cierre": 100.0, "vix": 15.0, "p05": -0.03, "p50": 0.0, "p95": 0.03,
            "p_sube": 0.55, "p_caida": 0.04, "tamano": 0.6}
    diario = [{**base, "activo": "SPY"}, {**base, "activo": "GLD"}]
    t = inf.redactar(diario, [], None, ["SPY", "GLD", "TLT"], {"GLD", "TLT"})
    assert "Aún sin pronóstico: TLT" in t
    assert "volatilidad propia 15.0" in t and "VIX 15.0" in t


def test_coherencia_entre_horizontes():
    from probable import informe as inf
    elevado = {"decision": "riesgo elevado: reducir", "razones": ["x"]}
    normal = {"decision": "riesgo normal o bajo: tamaño habitual", "razones": ["x"]}
    assert "subiendo rápido" in inf.revisar_coherencia([{"activo": "SPY", "vix": 30.0}], normal)
    assert "ya se calmó" in inf.revisar_coherencia([{"activo": "SPY", "vix": 15.0}], elevado)
    assert "coinciden" in inf.revisar_coherencia([{"activo": "SPY", "vix": 15.0}], normal)
    assert inf.revisar_coherencia([], normal) is None
