"""Tanda del investigador autónomo (probable/investigador.py): elige por curiosidad, lee fuentes abiertas y guarda
hallazgos con fuente y fecha. Corre cada noche en `.github/workflows/investigador.yml` (gratis) y guarda su estado
en la rama `investigador`.

    uv run python -m herramientas.investigador                # una tanda (red: API pública de arXiv)
    uv run python -m herramientas.investigador --presupuesto 5
    uv run python -m herramientas.investigador --solo-informe  # sin red: rehace el informe con lo guardado"""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime

from probable import investigador, mente

RAIZ = mente.RAIZ
ESTADO = RAIZ / "salidas" / "investigador_estado.json"
HALLAZGOS = RAIZ / "salidas" / "investigador_hallazgos.jsonl"
INFORME = RAIZ / "coordinacion" / "Investigador.md"


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--presupuesto", type=int, default=3, help="temas por tanda")
    ap.add_argument("--solo-informe", action="store_true")
    a = ap.parse_args(argv)
    cuando = datetime.now(UTC).astimezone(mente.LIMA).strftime("%Y-%m-%d %H:%M Lima")
    s = mente.conocer(RAIZ, RAIZ)
    estado = mente._leer_json(ESTADO, {})
    if estado.get("version") != investigador.VERSION:  # cambió cómo se evalúa: empezar de nuevo
        estado = {"version": investigador.VERSION}
        HALLAZGOS.unlink(missing_ok=True)
    nuevos = [] if a.solo_informe else investigador.ciclo(s, estado, cuando=cuando, presupuesto=a.presupuesto)
    ESTADO.parent.mkdir(exist_ok=True)
    ESTADO.write_text(json.dumps(estado, ensure_ascii=False, indent=1), encoding="utf-8")
    with HALLAZGOS.open("a", encoding="utf-8") as f:
        for h in nuevos:
            f.write(json.dumps(investigador.a_dict(h), ensure_ascii=False) + "\n")
    todos = mente._leer_jsonl(HALLAZGOS)
    INFORME.write_text(investigador.informe(todos, estado, s, cuando), encoding="utf-8")
    print(f"{len(nuevos)} documentos nuevos, {sum(h.util for h in nuevos)} útiles; informe en {INFORME.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
