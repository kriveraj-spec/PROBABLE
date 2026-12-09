from probable import bitacora


def test_anota_califica_y_resume_por_confianza():
    p = bitacora.anotar({"activo": "SPY", "tamano": 0.5}, [])
    assert p["decision"]["confianza"] == "media"
    p["resultado"] = {"r": -0.06, "dentro": False}
    bitacora.calificar(p)
    assert abs(p["decision"]["efecto_cuenta"] + 0.03) < 1e-12 and not p["decision"]["promesa_cumplida"]
    q = bitacora.anotar({"activo": "SPY", "tamano": 0.5}, [])
    q["resultado"] = {"r": 0.01, "dentro": True}
    bitacora.calificar(q)
    resumen = bitacora.lecciones([p, q])
    assert resumen == {"media": {"decisiones": 2, "rango_acertado": 0.5, "promesas_rotas": 0.5}}
