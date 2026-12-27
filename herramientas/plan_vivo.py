"""El plan de hoy de los 79 gráficos, a pedido: uv run python -m herramientas.plan_vivo

Lee velas diarias ya cerradas y escribe `calibraciones/planes_hoy.json` (en la rama de resultados, no en main). Es lectura:
no manda órdenes ni alimenta ninguna prueba."""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime

from herramientas import graficos_diario as gd
from probable import plan


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ahora = datetime.now(UTC)
    planes = {a: plan.resumen(d) for a, d in gd.por_activo(gd.descargar(ahora), ahora).items()}
    ruta = gd.RAIZ / "calibraciones" / "planes_hoy.json"
    ruta.write_text(json.dumps({"cuando": ahora.isoformat(timespec="seconds"), "planes": planes}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{sum(p['lado'] != 0 for p in planes.values())} de {len(planes)} activos con plan")
    print("\n".join(planes.get("AAPL", {}).get("palabras", ["AAPL: sin datos"])))


if __name__ == "__main__":
    main()
