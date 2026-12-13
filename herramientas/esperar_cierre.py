"""Espera, dentro de la corrida diaria, a que Alpaca publique los cierres del día.

Alpaca publica la barra diaria SIP un rato después de las 17:00 de Nueva York (auditoría del 11-dic) y el
despertador de la corrida diaria puede llegar antes. Sin esta espera, la corrida temprana no rebalancea y
el respaldo programado de GitHub llega con horas de retraso (el del 11-dic llegó el sábado). Revisa cada
5 minutos durante, como mucho, 40 minutos; si siguen faltando, sigue igual (cada paso ya sabe esperar a la
próxima corrida). Solo lee datos: no manda órdenes.

Uso: uv run python -m herramientas.esperar_cierre [--max-min 40]"""

from __future__ import annotations

import argparse
import sys
import time
from collections.abc import Callable


def esperar(faltan: Callable[[], list[str]], dormir: Callable[[float], None] = time.sleep,
            intentos: int = 9, pausa: float = 300.0) -> list[str]:
    """Repite `faltan()` hasta que devuelva [] o se acaben los intentos. Devuelve lo que aún falta."""
    pendientes: list[str] = []
    for i in range(intentos):
        try:
            pendientes = faltan()
        except (OSError, ValueError, KeyError) as e:  # red o descarga vacía: se reintenta
            pendientes = [f"error: {e}"]
        if not pendientes:
            return []
        print(f"Intento {i + 1}: faltan cierres de {', '.join(pendientes)}", flush=True)
        if i < intentos - 1:
            dormir(pausa)
    return pendientes


def main(argv: list[str] | None = None) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--max-min", type=int, default=40)
    args = ap.parse_args(argv if argv is not None else sys.argv[1:])
    from herramientas import cuenta_paper as cp
    from herramientas import vigilar_tom
    resto = esperar(lambda: cp.incompletos(vigilar_tom.descargar(cp.ETF)), intentos=args.max_min // 5 + 1)
    print("Cierres del día publicados." if not resto else f"Siguen faltando: {', '.join(resto)}; se sigue igual.")


if __name__ == "__main__":
    main()
