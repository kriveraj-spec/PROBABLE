from datetime import date

from herramientas import revision_mensual


def test_revision_mensual_se_genera_y_avisa():
    texto = revision_mensual.generar(date(2026, 12, 9))
    assert "Revisión mensual del cerebro (2026-12)" in texto
    assert "Avisos de salud" in texto and "Decisiones vigentes" in texto
