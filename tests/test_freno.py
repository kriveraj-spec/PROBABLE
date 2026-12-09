from probable import freno


def _p(r, p05=-0.03, h=5):
    return {"h": h, "p05": p05, "resultado": {"r": r}}


def test_sin_datos_o_con_pocos_errores_no_frena():
    assert freno.estado([])["factor"] == 1.0
    assert freno.estado([_p(0.0)] * 500 + [_p(-0.05)] * 25)["factor"] == 1.0


def test_muchas_rupturas_reducen_el_tamano_sin_pasar_del_piso():
    e = freno.estado([_p(0.0)] * 400 + [_p(-0.05)] * 100)  # 20 % de rupturas frente al 5 % prometido
    assert e["prob_peor"] > 0.9 and freno.PISO <= e["factor"] < 0.5 + 1e-9


def test_rupturas_moderadas_frenan_en_proporcion():
    e = freno.estado([_p(0.0)] * 900 + [_p(-0.05)] * 100)  # 10 %
    assert 0.5 <= e["factor"] < 0.7
