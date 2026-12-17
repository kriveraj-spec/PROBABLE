import pytest

from probable.cerebro import Evidencia, Hipotesis, Registro, decision, probabilidad

BIEN = Evidencia(p=0.001, exceso=0.001)
MAL = Evidencia(p=0.4, exceso=0.0)


def _h(id_="H1", etiqueta="H1"):
    return Hipotesis(id_, "prueba", "familia", "calendario", "mensual", etiqueta)


def test_sin_etiqueta_no_se_registran_resultados():
    r = Registro([_h(etiqueta="")])
    with pytest.raises(ValueError):
        r.registrar("H1", "diseno", BIEN)


def test_no_se_salta_fases_ni_se_reescribe():
    r = Registro([_h()])
    with pytest.raises(ValueError):
        r.registrar("H1", "validacion", BIEN)
    r.registrar("H1", "diseno", BIEN)
    with pytest.raises(ValueError):
        r.registrar("H1", "diseno", BIEN)
    with pytest.raises(ValueError):
        r.registrar("H1", "prueba_final", BIEN)


def test_fase_fallida_descarta_para_siempre():
    r = Registro([_h()])
    r.registrar("H1", "diseno", MAL)
    assert r.hipotesis["H1"].estado == "descartada_diseno"
    assert decision(r.hipotesis["H1"]) == "descartar"
    with pytest.raises(ValueError):
        r.registrar("H1", "validacion", BIEN)


def test_diseno_superado_no_aumenta_la_probabilidad():
    r = Registro([_h()])
    antes = probabilidad(r.hipotesis["H1"])
    r.registrar("H1", "diseno", BIEN)
    assert probabilidad(r.hipotesis["H1"]) == pytest.approx(antes)
    assert decision(r.hipotesis["H1"]) == "candidata: siguiente fase pre-registrada"


def test_veredicto_por_defecto_es_sin_ventaja_hasta_la_prueba_final():
    r = Registro([_h()])
    r.registrar("H1", "diseno", BIEN)
    r.registrar("H1", "validacion", BIEN)
    assert r.veredicto() == "sin ventaja demostrada"
    r.registrar("H1", "prueba_final", BIEN)
    assert r.hipotesis["H1"].estado == "validada"
    assert r.veredicto() != "sin ventaja demostrada"


def test_evidencia_debil_fuera_de_muestra_no_basta():
    r = Registro([_h()])
    debil = Evidencia(p=0.04, exceso=0.001)
    for f in ("diseno", "validacion", "prueba_final"):
        r.registrar("H1", f, debil)
    assert probabilidad(r.hipotesis["H1"]) < 0.5
    assert r.veredicto() == "sin ventaja demostrada"


def test_id_duplicado_rechazado_y_guardar_cargar(tmp_path):
    r = Registro([_h()])
    with pytest.raises(ValueError):
        r.agregar(_h())
    r.registrar("H1", "diseno", MAL)
    ruta = tmp_path / "r.json"
    r.guardar(ruta)
    r2 = Registro.cargar(ruta)
    assert r2.hipotesis["H1"].estado == "descartada_diseno"
    assert r2.variantes_totales() == 1


def test_registro_del_repositorio_es_coherente():
    r = Registro.cargar()
    assert r.veredicto() == "sin ventaja demostrada"
    # Ninguna hipótesis se considera explotable sin haber pasado la prueba final.
    assert all(decision(h) != "vigilar en simulación" for h in r.hipotesis.values())
    assert not any(h.estado == "validada" for h in r.hipotesis.values())


def test_umbral_de_prueba_final_se_endurece_y_suma_alfa():
    import math

    from probable.cerebro import ALFA, umbral_final
    assert umbral_final(1) > umbral_final(2) > umbral_final(3)
    assert sum(umbral_final(k) for k in range(1, 200000)) < ALFA
    assert math.isclose(umbral_final(1), ALFA * 6 / math.pi ** 2)


def test_segunda_hipotesis_en_prueba_final_necesita_p_menor():
    r = Registro([_h("A", "A"), _h("B", "B")])
    for i in ("A", "B"):
        r.registrar(i, "diseno", BIEN)
        r.registrar(i, "validacion", BIEN)
    r.registrar("A", "prueba_final", Evidencia(p=0.02, exceso=0.001))
    r.registrar("B", "prueba_final", Evidencia(p=0.02, exceso=0.001))
    assert r.hipotesis["A"].estado == "validada"
    assert r.hipotesis["B"].estado == "descartada_prueba_final"


def test_razon_de_verosimilitud_fuera_de_muestra_usa_el_t_completo():
    import math

    from probable.cerebro import factor_bayes
    e_bueno = Evidencia(p=0.2, exceso=0.001, t=[2.0], ncp=2.0)
    e_malo = Evidencia(p=0.6, exceso=-0.001, t=[-0.5], ncp=2.0)
    assert factor_bayes(e_bueno, "validacion") == pytest.approx(math.exp(2.0 * 2.0 - 2.0))
    assert factor_bayes(e_bueno, "validacion") > 1 > factor_bayes(e_malo, "validacion")
    promedio = factor_bayes(Evidencia(p=0.2, exceso=0.0, t=[2.0, -0.5], ncp=2.0), "validacion")
    assert promedio == pytest.approx((math.exp(2.0) + math.exp(-3.0)) / 2)
    # en diseño los t no suman: esa muestra se usó para elegir
    assert factor_bayes(Evidencia(p=0.001, exceso=0.01, t=[5.0], ncp=2.0), "diseno") == 1.0
