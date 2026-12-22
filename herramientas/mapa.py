"""Mapa compacto del proyecto para buscar con grep: una línea por módulo, por comando y por hipótesis.
Se regenera con `uv run python -m herramientas.mapa` (también lo corre `probable.explicador`). Escribe coordinacion/MAPA.md."""

from __future__ import annotations

import ast
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "coordinacion" / "MAPA.md"
CARPETAS = ("probable", "herramientas")


def resumen(ruta: Path) -> str:
    try:
        doc = ast.get_docstring(ast.parse(ruta.read_text(encoding="utf-8"))) or ""
    except SyntaxError:
        return "(no se pudo leer)"
    linea = " ".join(doc.split("Uso:")[0].split())
    return (linea[:160] + "…") if len(linea) > 160 else (linea or "(sin descripción)")


def comandos(ruta: Path) -> bool:
    return "__main__" in ruta.read_text(encoding="utf-8")


def modulos() -> list[str]:
    filas = []
    for c in CARPETAS:
        for r in sorted((RAIZ / c).glob("*.py")):
            if r.name == "__init__.py":
                continue
            mod = f"{c}.{r.stem}"
            filas.append(f"- MOD `{mod}`{' · CMD `uv run python -m ' + mod + '`' if comandos(r) else ''} · {resumen(r)}")
    return filas


def hipotesis() -> list[str]:
    from probable.cerebro import Registro, decision
    filas = []
    for h in Registro.cargar().hipotesis.values():
        e = h.fases.get("diseno")
        estado = "sin resultado" if e is None else f"p {e.p:.3g}, {'pasa' if e.supera() else 'no pasa'}"
        filas.append(f"- HIP `{h.id}` [{h.familia}] {h.descripcion} · {estado} · decisión {decision(h)}"
                     + (f" · `{h.documento}`" if h.documento else ""))
    return filas


def generar() -> str:
    texto = [
        "# Mapa de PROBABLE",
        "",
        ("Generado por `herramientas/mapa.py`; no editar a mano. Pensado para buscar con grep: cada línea empieza con "
        "una etiqueta (MOD, HIP, DOC, REGLA) y se entiende sola."),
        "",
        "## Reglas que siempre aplican",
        "",
        "- REGLA Solo simulación: no hay órdenes ni dinero real; ninguna clave en el chat ni en Git (viven en `.env`).",
        "- REGLA Bloque sellado 2025-01-02 a 2026-12-08: nunca se abre. El vivo empieza el 2026-12-09 (`monitor.INICIO_VIGILANCIA`).",
        ("- REGLA Toda hipótesis nueva: protocolo `investigacion/LABN.md` con adenda C7 → `herramientas.etiquetar` → registro → correr → "
        "registrar evidencia → `probable.explicador` → memoria y lecciones."),
        "- REGLA `datos/` y `salidas/` no se versionan: en Git solo agregados.",
        "- REGLA Pruebas: `bash herramientas/pruebas_rapidas.sh` (en paralelo) o `uv run --locked pytest -o addopts='' -q`; estilo: `uv run --locked ruff check .`.",
        "",
        "## Documentos clave",
        "",
        "- DOC `coordinacion/Memoria_compartida.md` · tabla de todos los LAB y lecciones numeradas",
        "- DOC `coordinacion/contexto/lecciones.md` · lecciones como reglas (L-filas)",
        "- DOC `coordinacion/Estado_cerebro.md` · qué cree el cerebro y por qué (lo genera el explicador)",
        "- DOC `coordinacion/contexto/corto_plazo.md` · pronóstico a 2 horas, 1–2 días y costos",
        "- DOC `coordinacion/contexto/activos.md` · lista de activos y la ficha",
        "- DOC `coordinacion/Tablero.md` · estado y pendientes",
        "",
        "## Módulos y comandos",
        "",
        *modulos(),
        "",
        "## Hipótesis registradas",
        "",
        *hipotesis(),
        "",
    ]
    return "\n".join(texto)


def main() -> None:
    SALIDA.write_text(generar(), encoding="utf-8")


if __name__ == "__main__":
    main()
