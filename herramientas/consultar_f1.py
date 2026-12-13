"""Explica una apertura histórica de F1 en modo lectura, sin recalcular ni abrir cotizaciones."""

import argparse
import json
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path

from probable.diario_experimentos import huella
from probable.memoria_f1 import Diario, calendario

RAIZ = Path(__file__).resolve().parents[1]


def resultados(informe):
    paquete = json.loads(informe.read_text(encoding="utf-8"))
    resultado = paquete["resultado"]
    if paquete["sha_resultado"] != huella(resultado):
        raise ValueError("La huella del resultado no coincide con el informe")
    return resultado


@contextmanager
def verificado(ruta, resultado, activo):
    if activo not in resultado["activos"]:
        raise ValueError("Activo sin serie íntegra en esta réplica")
    version = resultado["activos"][activo]["version"]
    with closing(sqlite3.connect(ruta.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("BEGIN")
        diario = Diario(db, activo, version)
        if diario.huella_diario() != resultado["activos"][activo]["sha_diario"]:
            raise ValueError("El diario local no corresponde al informe")
        yield diario


def consultar(ruta, informe, activo, dia):
    if dia not in calendario():
        raise ValueError("Fecha fuera del calendario de diseño")
    with verificado(ruta, resultados(informe), activo) as diario:
        p = diario.explicar(dia)
    apertura = calendario()[dia][0].tz_convert("America/Lima")
    lineas = [
        f"Simulación F1 · {activo} · {apertura:%Y-%m-%d %H:%M} Lima · {p['estado']}",
        f"Probabilidad estimada de salir del rango de dos horas {p['reciente']:.2%}.",
        f"Referencia nominal 10 %. Historial acumulado {p['acumulada']:.2%}.",
        p["motivo"],
    ]
    if p["sesiones_revisadas"]:
        lineas.append(f"Autocrítica sobre las {p['sesiones_revisadas']} sesiones previas.")
        for modelo, delta in p["delta_brier_previo"].items():
            juicio = "mejor" if delta < 0 else "peor" if delta > 0 else "igual"
            lineas.append(f"Brier frente a la referencia {modelo} {delta:+.6f} ({juicio}).")
    lineas.append("Sin señal de dirección. Solo diagnóstico retrospectivo. Sin órdenes.")
    return "\n".join(lineas)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("activo", type=str.upper)
    p.add_argument("dia", help="AAAA-MM-DD")
    p.add_argument("--diario", type=Path, default=RAIZ / "salidas/f1/memoria_f1.sqlite")
    p.add_argument("--informe", type=Path, default=RAIZ / "coordinacion/F1_16.json")
    args = p.parse_args()
    try:
        print(consultar(args.diario, args.informe, args.activo, args.dia))
    except (ValueError, OSError, sqlite3.Error, KeyError) as exc:
        p.error(f"{exc}. Compruebe el informe y la réplica local.")
