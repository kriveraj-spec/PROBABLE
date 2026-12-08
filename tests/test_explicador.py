from probable.cerebro import Evidencia, Hipotesis, Registro
from probable.explicador import SALIDA, explicar


def test_explica_conclusion_y_cada_hipotesis():
    r = Registro([Hipotesis("H1", "cambio de mes", "calendario", "calendario", "mensual", "H1")])
    r.registrar("H1", "diseno", Evidencia(p=0.5, exceso=0.0, nota="potencia baja"))
    texto = explicar(r)
    assert "sin ventaja demostrada" in texto
    assert "H1: cambio de mes" in texto and "no la superó" in texto and "Potencia baja" in texto
    assert "**descartar**" in texto


def test_documento_del_repositorio_esta_al_dia():
    assert SALIDA.read_text(encoding="utf-8") == explicar(Registro.cargar())
