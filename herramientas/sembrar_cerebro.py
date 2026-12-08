"""Crea coordinacion/registro_hipotesis.json con los experimentos ya cerrados. Uso único:
    uv run python -m herramientas.sembrar_cerebro
Las cifras vienen de los documentos de resultados enlazados en cada hipótesis."""

from probable.cerebro import Evidencia, Hipotesis, Registro

SEMILLA = [
    (Hipotesis("G01-v1", "Rechazo de nivel en velas de 15 min (SPY)", "velas", "precio propio",
               "intradía", "G01-v1", "investigacion/G01_v1_resultados.md"),
     Evidencia(p=0.001, exceso=0.0002, variantes=1, nota="diseño prometedor"),
     Evidencia(p=0.20, exceso=0.0001, nota="validación SIP no confirma; IEX cambia de signo")),
    (Hipotesis("G01-v2", "G01 sin la vela de 9:30, 10 ETF", "velas", "precio propio", "intradía",
               "G01-v2", "investigacion/G01_v2_resultados.md"),
     Evidencia(p=0.65, exceso=-0.00009, variantes=1), None),
    (Hipotesis("LAB-1", "24 reversiones diarias con filtros de régimen", "reversión", "precio propio",
               "diaria", "LAB-1", "investigacion/Laboratorio_resultados.md"),
     Evidencia(p=0.99, exceso=0.0, variantes=24), None),
    (Hipotesis("LAB-2/3", "36 variantes intradía de momentum y rupturas (Codex)", "momentum intradía",
               "precio y volumen propios", "intradía", "", "coordinacion/Impulso_revision.md"),
     None, None),
    (Hipotesis("LAB-4", "Rotación, tendencia y calendario", "baja frecuencia",
               "fuerza relativa y calendario", "mensual", "LAB-4", "investigacion/LAB4_resultados.md"),
     Evidencia(p=0.67, exceso=0.0042, variantes=12, potencia=0.3, nota="potencia baja: 58 meses"), None),
]


def main() -> None:
    r = Registro()
    for h, diseno, validacion in SEMILLA:
        r.agregar(h)
        if h.id == "LAB-2/3":
            # Codex no etiquetó el pre-registro: se marca por su documento y se registra el resultado.
            h.etiqueta = "PR-19"
            r.registrar(h.id, "diseno", Evidencia(p=0.86, exceso=0.00012, variantes=36))
            continue
        r.registrar(h.id, "diseno", diseno)
        if validacion:
            r.registrar(h.id, "validacion", validacion)
    r.guardar()
    print(r.informe())


if __name__ == "__main__":
    main()
