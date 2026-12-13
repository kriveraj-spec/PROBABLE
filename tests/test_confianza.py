from probable import confianza


def _p(activo="SPY", dentro=True, **kw):
    return {"activo": activo, "resultado": {"dentro": dentro}, **kw}


def test_sin_historial_en_vivo_la_confianza_es_media():
    nivel, razones = confianza.evaluar({"activo": "SPY"}, [])
    assert nivel == "media" and "ningún pronóstico calificado" in razones[0]


def test_con_buen_historial_y_sin_debilidades_es_alta():
    diario = [_p() for _ in range(27)] + [_p(dentro=False) for _ in range(3)]
    assert confianza.evaluar({"activo": "SPY", "freno": 1.0, "ajuste": 1.0}, diario) == ("alta", [])


def test_rango_que_falla_o_freno_activo_bajan_a_baja():
    malo = [_p() for _ in range(20)] + [_p(dentro=False) for _ in range(10)]
    assert confianza.evaluar({"activo": "SPY"}, malo)[0] == "baja"
    bueno = [_p() for _ in range(30)]
    assert confianza.evaluar({"activo": "SPY", "freno": 0.6}, bueno)[0] == "baja"


def test_debilidad_historica_conocida_limita_a_media():
    bueno = [_p("QQQ") for _ in range(27)] + [_p("QQQ", dentro=False) for _ in range(3)]
    nivel, razones = confianza.evaluar({"activo": "QQQ"}, bueno)
    assert nivel == "media" and "exageró" in razones[0]
