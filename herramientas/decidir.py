"""Corre el decisor explicado y guarda sus decisiones. Uso: uv run python -m herramientas.decidir
Escribe coordinacion/contexto/decisiones.md y agrega a decisiones.jsonl (solo agregados)."""

import sys

from probable import decisor


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ds = decisor.decidir()
    n = decisor.guardar(ds)
    texto = decisor.explicar(ds)
    (decisor.DECISIONES.parent / "decisiones.md").write_text(texto, encoding="utf-8")
    print(texto)
    print(f"\n{n} decisiones nuevas o cambiadas agregadas al historial.")


if __name__ == "__main__":
    main()
