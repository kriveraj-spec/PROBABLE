"""Despertador: mira qué trabajo programado no llegó a su hora y lo lanza (.github/workflows/despertador.yml).

El reloj de GitHub se salta horas. A este lo despiertan la cuenta paper (que un reloj externo lanza puntual) y otros trabajos,
así que basta con que uno llegue para recuperar a los atrasados. Nunca lanza trabajos que mandan órdenes.

Uso: python herramientas/despertador.py   (necesita GITHUB_REPOSITORY y GITHUB_TOKEN; solo biblioteca estándar)"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from datetime import UTC, datetime, timedelta

GRACIA = timedelta(minutes=40)  # cuánto se le espera al reloj propio antes de lanzarlo
TODOS = tuple(range(7))
# Archivo: (días en UTC con lunes = 0, horas, minuto) en que ya debería haber corrido.
# Cuentas cripto y novedades corren cada media hora, pero aquí se les pide una cada dos: cada vuelta rehace lo que faltó, y con
# turnos más seguidos cuentas cripto y el despertador se llamarían uno al otro todo el día.
HORARIOS = {"investigador.yml": (TODOS, (0, 6, 12, 18), 41), "movimientos.yml": ((1, 2, 3, 4, 5), (7,), 41),
            "indicadores.yml": ((0, 1, 2, 3, 4), (22,), 20), "cuentas_cripto.yml": (TODOS, tuple(range(0, 24, 2)), 13),
            "novedades.yml": (TODOS, tuple(range(0, 24, 2)), 11), "ensayo_cuentas.yml": (TODOS, (11,), 10)}


def ultimo_turno(horario: tuple, ahora: datetime) -> datetime:
    """El último turno cuya espera ya venció."""
    dias, horas, minuto = horario
    turnos = [datetime(d.year, d.month, d.day, h, minuto, tzinfo=UTC) for k in range(8) for d in [ahora - timedelta(days=k)]
              if d.weekday() in dias for h in horas]
    return max(t for t in turnos if t + GRACIA <= ahora)


def atrasados(ultimas: dict[str, datetime | None], ahora: datetime) -> list[str]:
    """Los que no corrieron desde su último turno. `ultimas` trae la hora de la última corrida de cada uno (None: nunca)."""
    return [f for f, h in HORARIOS.items() if f in ultimas and ((u := ultimas[f]) is None or u < ultimo_turno(h, ahora))]


def _api(ruta: str, datos: dict | None = None) -> dict:
    q = urllib.request.Request(f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/{ruta}",
                               data=None if datos is None else json.dumps(datos).encode(),
                               headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(q, timeout=30) as r:
        return json.loads(r.read() or b"{}")


def main() -> int:
    ahora, ultimas, fallas = datetime.now(UTC), {}, 0
    for f in HORARIOS:
        try:
            if _api(f"actions/workflows/{f}")["state"] != "active":
                print(f"{f}: apagado a mano, no se toca")
                continue
            x = _api(f"actions/workflows/{f}/runs?branch=main&per_page=1")["workflow_runs"]
            ultimas[f] = datetime.fromisoformat(x[0]["created_at"]) if x else None
        except (urllib.error.URLError, KeyError, TimeoutError) as e:
            fallas += 1
            print(f"::warning::{f}: no se pudo mirar ({e})")
    tarde = atrasados(ultimas, ahora)
    for f in tarde:
        try:
            _api(f"actions/workflows/{f}/dispatches", {"ref": "main"})
            print(f"::notice::{f} no llegó a su hora (última: {ultimas[f]}): lanzado")
        except (urllib.error.URLError, TimeoutError) as e:
            fallas += 1
            print(f"::warning::{f}: no se pudo lanzar ({e})")
    print(f"{len(ultimas)} revisados, {len(tarde)} atrasados")
    return int(fallas > 0)


if __name__ == "__main__":
    sys.exit(main())
