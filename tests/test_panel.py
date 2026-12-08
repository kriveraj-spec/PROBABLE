from probable.cerebro import Evidencia, Hipotesis, Registro
from probable.panel import generar


def test_panel_muestra_hipotesis_y_veredicto_sin_red():
    h = Hipotesis("X-1", "Idea <de prueba>", "familia", "precio", "diaria", "X-1", "doc.md")
    r = Registro([h])
    r.registrar("X-1", "diseno", Evidencia(p=0.4, exceso=0.001, nota="no llega"))
    texto = generar(r, vigilancia=False)
    assert "X-1" in texto and "Descartada" in texto
    assert "Idea &lt;de prueba&gt;" in texto  # escapado
    assert "Sin ventaja demostrada" in texto
