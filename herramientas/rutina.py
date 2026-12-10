"""Audita el registro, actualiza las decisiones del cerebro y el panel sin abrir el navegador.
La red solo se usa con --tom."""

import argparse
import importlib
import sys
from datetime import datetime

from herramientas.auditar_registro import auditar
from probable import panel

FALLOS = panel.SALIDA.parent / "rutina_fallos.log"


def _paso(nombre: str, fn, fallos: list[str]) -> None:
    """Ejecuta un paso; si falla, lo anota y sigue con los demás (un dato que falta no debe
    tumbar el resto de la rutina)."""
    try:
        fn()
    except Exception as exc:  # noqa: BLE001 (la rutina reporta todo y continúa)
        fallos.append(f"{datetime.now():%Y-%m-%d %H:%M} {nombre}: {type(exc).__name__}: {exc}")
        print(f"FALLO en {nombre}: {exc}")


def _modulo(nombre: str):
    return lambda: importlib.import_module(f"herramientas.{nombre}").main()


def ejecutar(base=None, tom=False) -> list[str]:
    registro = auditar(base)
    fallos: list[str] = []
    if tom:
        for nombre in ("vigilar_tom", "vigilar_lab14", "pronostico_diario", "cuenta_simulada", "intradia_vivo", "vigilar_reportes"):
            _paso(nombre, _modulo(nombre), fallos)
        _paso("fichas", lambda: importlib.import_module("herramientas.analizar").todas(), fallos)
        # Órdenes de práctica en la cuenta paper de Alpaca (autorizadas por Rivera el 2026-12-10).
        _paso("cuenta_paper", lambda: importlib.import_module("herramientas.cuenta_paper").main(["--enviar"]), fallos)

    def decidir():
        try:
            importlib.import_module("herramientas.decidir").main()
        except FileNotFoundError as exc:  # sin datos locales (p. ej. en CI) el panel sale sin decisiones nuevas
            print(f"Decisor omitido: falta {exc.filename}")

    _paso("decidir", decidir, fallos)
    if not tom:
        _paso("informe_agente", _modulo("informe_agente"), fallos)
    _paso("revision_mensual", _modulo("revision_mensual"), fallos)
    html = panel.generar(registro)
    panel.SALIDA.parent.mkdir(parents=True, exist_ok=True)
    panel.SALIDA.write_text(html, encoding="utf-8")
    print(f"Panel actualizado en {panel.SALIDA}")
    if fallos:
        with FALLOS.open("a", encoding="utf-8") as f:
            f.writelines(x + "\n" for x in fallos)
        print(f"{len(fallos)} paso(s) fallaron; detalle en {FALLOS}")
    return fallos


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="SHA de Git para verificar el historial")
    parser.add_argument(
        "--tom", action="store_true", help="Consultar barras nuevas de Alpaca en simulación"
    )
    args = parser.parse_args()
    sys.exit(1 if ejecutar(args.base, args.tom) else 0)
