from herramientas import mapa


def test_mapa_lista_modulos_e_hipotesis():
    t = mapa.generar()
    assert "MOD `herramientas.mapa`" in t and "HIP `LAB-30`" in t and "REGLA" in t
