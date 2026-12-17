"""Diagnóstico de entrega de codex-v1 sin descargas, escrituras ni órdenes.

    python -m herramientas.liga_puntual --fecha 2026-12-17
    python -m herramientas.liga_puntual --comprobar

Para votar en local, con el diario ya actualizado dentro del intervalo mostrado,
usar el registrador existente antes del límite. Este vuelve a comprobar la hora.

    python -m herramientas.cerebro_direccion intradia --apuestas salidas/apuestas_codex.jsonl --registrar
"""

import argparse
import json
from datetime import date

import pandas as pd

from herramientas import cerebro_direccion
from probable import intradia, sombra_intradia

# Supuestos operativos de intradia_vivo.descargar y paper.yml. Son horas nominales,
# el inicio real de la descarga y la escritura pueden demorarse.
DEMORA = pd.Timedelta(minutes=20)
MINUTOS_CRON = (5, 35)


def ventanas(dia: date, minutos: tuple[int, ...] = MINUTOS_CRON) -> list[dict]:
    """Intersección del corte del proveedor y el plazo congelado de cada vela NYSE."""
    filas = []
    for inicio in sombra_intradia._ventanas(dia):
        cierre = inicio + intradia.VELA
        desde = cierre + DEMORA
        limite = cierre + sombra_intradia.TOLERANCIA
        nominales = [cierre.floor("h") + pd.Timedelta(minutes=m) for m in minutos]
        filas.append({
            "cierre_ny": cierre.isoformat(),
            "primera_descarga_ny": desde.isoformat(),
            "limite_registro_ny": limite.isoformat(),
            "coincidencias_nominales": [t.isoformat() for t in nominales if desde <= t <= limite],
        })
    return filas


def comprobar() -> dict:
    """Examina la entrega efectiva con el reloj del registrador, sin publicar votos."""
    carpeta = cerebro_direccion.SALIDAS
    informe = cerebro_direccion.ejecutar(
        carpeta / "intradia.jsonl", carpeta / "apuestas_codex.jsonl", registrar=False
    )
    return {"corte": informe["corte"], "entrega": informe["entrega"],
            "votos_posibles": len(informe["propuestas"])}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument("--fecha", type=date.fromisoformat, help="Solo calendario NYSE (AAAA-MM-DD)")
    grupo.add_argument("--comprobar", action="store_true", help="Lee el diario local de hoy")
    args = parser.parse_args()
    try:
        actual = comprobar() if args.comprobar else {}
    except (OSError, KeyError, ValueError, TypeError) as exc:
        parser.error(str(exc))
    corte = pd.Timestamp(actual["corte"]) if actual else pd.Timestamp.now(tz="UTC")
    dia = args.fecha or corte.tz_convert(intradia.ZONA).date()
    resultado = {"fecha_ny": dia.isoformat(), "minutos_nominales": MINUTOS_CRON,
                 "demora_min": DEMORA // pd.Timedelta(minutes=1), "ventanas": ventanas(dia), **actual}
    print(json.dumps(resultado, indent=2, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
