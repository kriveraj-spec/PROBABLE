"""Audita el registro, actualiza las decisiones del cerebro y el panel sin abrir el navegador.
La red solo se usa con --tom."""

import argparse
import sys

from herramientas.auditar_registro import auditar
from probable import panel


def ejecutar(base=None, tom=False):
    registro = auditar(base)
    if tom:
        from herramientas import vigilar_tom

        vigilar_tom.main()
        from herramientas import vigilar_lab14

        vigilar_lab14.main()
        from herramientas import pronostico_diario

        pronostico_diario.main()
        from herramientas import cuenta_simulada

        cuenta_simulada.main()
    try:
        from herramientas import decidir

        decidir.main()
    except FileNotFoundError as exc:  # sin datos locales (p. ej. en CI) el panel sale sin decisiones nuevas
        print(f"Decisor omitido: falta {exc.filename}")
    if not tom:
        from herramientas import informe_agente

        informe_agente.main()
    from herramientas import revision_mensual

    revision_mensual.main()
    html = panel.generar(registro)
    panel.SALIDA.parent.mkdir(parents=True, exist_ok=True)
    panel.SALIDA.write_text(html, encoding="utf-8")
    print(f"Panel actualizado en {panel.SALIDA}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="SHA de Git para verificar el historial")
    parser.add_argument(
        "--tom", action="store_true", help="Consultar barras nuevas de Alpaca en simulación"
    )
    args = parser.parse_args()
    ejecutar(args.base, args.tom)
