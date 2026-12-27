"""Lo que PROBABLE aprende de redes (probable/redes.py): lee videos y blogs, guarda ideas con su fuente y las pone en cola.
Corre cada noche en `.github/workflows/investigador.yml` y guarda su estado en la rama `investigador`.

    uv run python -m herramientas.redes tanda                       # una tanda (usa GEMINI_API_KEY y YOUTUBE_API_KEY si están)
    uv run python -m herramientas.redes conexion                    # ¿sirven las dos claves? no guarda nada
    uv run python -m herramientas.redes agregar ENLACE [--fuente Instagram --autor X --texto "…"]   # para la próxima tanda
    uv run python -m herramientas.redes resultado I-1234abcd no_pasa "LAB-R1: qué dio"              # tras probar una idea
    uv run python -m herramientas.redes informe                     # rehace el informe con lo guardado, sin red"""

from __future__ import annotations

import argparse
import json
import os
from datetime import UTC, datetime
from pathlib import Path

from probable import mente, redes

RAIZ = mente.RAIZ
CONTEXTO = RAIZ / "coordinacion" / "contexto"
CURADAS = CONTEXTO / "ideas_redes.jsonl"  # versionado: primera tanda a mano y resultados de las pruebas
BANDEJA = CONTEXTO / "redes_bandeja.jsonl"  # versionado: lo que pega Rivera
SALIDAS = RAIZ / "salidas"
ESTADO, IDEAS, FUENTES = SALIDAS / "redes_estado.json", SALIDAS / "redes_ideas.jsonl", SALIDAS / "redes_fuentes.json"
HALLAZGOS = SALIDAS / "investigador_hallazgos.jsonl"
INFORME = RAIZ / "coordinacion" / "Redes.md"


def escribir(ruta: Path, filas: list[dict]) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text("".join(json.dumps(f, ensure_ascii=False) + "\n" for f in filas), encoding="utf-8")


def juntar(curadas: list[dict], nocturnas: list[dict]) -> list[dict]:
    """Todas las ideas; si una está en las dos listas manda la versionada, que trae el resultado."""
    por_id = {i["id"]: i for i in nocturnas}
    por_id.update({i["id"]: i for i in curadas})
    return list(por_id.values())


def claves() -> dict[str, str]:
    """Los dos secretos, sin los espacios o saltos de línea que se cuelan al pegarlos."""
    return {"gemini": os.getenv("GEMINI_API_KEY", "").strip(), "youtube": os.getenv("YOUTUBE_API_KEY", "").strip()}


def tanda(ahora: datetime, cuantas: int, sin_red: bool = False) -> list[dict]:
    cuando = ahora.astimezone(mente.LIMA).strftime("%Y-%m-%d %H:%M Lima")
    estado, nocturnas, curadas = mente._leer_json(ESTADO, {}), mente._leer_jsonl(IDEAS), mente._leer_jsonl(CURADAS)
    s = mente.conocer(RAIZ, RAIZ)
    nuevas, notas = [], ["Informe rehecho sin red"]
    if not sin_red:
        nuevas, notas = redes.tanda(
            estado, juntar(curadas, nocturnas), mente._leer_jsonl(BANDEJA), cuando, claves(), cuantas,
            lambda idea: mente.ya_probado(s, idea) if len(mente.fichas(idea)) >= 2 else None)
    nocturnas += nuevas
    redes.caducar(nocturnas, ahora)
    redes.caducar(estado.get("leidos", []), ahora)
    todas = juntar(curadas, nocturnas)
    SALIDAS.mkdir(exist_ok=True)
    escribir(IDEAS, nocturnas)
    ESTADO.write_text(json.dumps(estado, ensure_ascii=False, indent=1), encoding="utf-8")
    FUENTES.write_text(json.dumps({"cuando": cuando, "fuentes": {a: redes.confianza(todas, a) for a in sorted({i["autor"] for i in todas})},
                                   "cola": [i["id"] for i in redes.cola(todas)]}, ensure_ascii=False, indent=1), encoding="utf-8")
    # La mente ya lee este archivo: así puede citar y objetar las ideas sin tocar su código ni la corrida en vivo.
    # Las que ya estaban se rehacen en su sitio, para que un resultado nuevo reemplace a la primera impresión.
    faltan = {i["id"]: redes.a_hallazgo(i) for i in todas}
    antes = [faltan.pop(h.get("doc", {}).get("id"), h) for h in mente._leer_jsonl(HALLAZGOS)]
    escribir(HALLAZGOS, [*antes, *faltan.values()])
    INFORME.write_text(redes.informe(todas, estado, notas, cuando), encoding="utf-8")
    print("\n".join(notas))
    print(f"{len(nuevas)} ideas nuevas; {len(redes.cola(todas))} en cola; informe en {INFORME.relative_to(RAIZ)}")
    return nuevas


def agregar(a: argparse.Namespace, ahora: datetime) -> None:
    if not redes.enlace_video(a.enlace) and not a.texto:
        raise SystemExit("De Instagram, Facebook u otra red hace falta también --texto: el enlace solo no se puede leer.")
    fila = {"enlace": a.enlace, "fuente": a.fuente, "autor": a.autor, "texto": a.texto, "cuando": ahora.strftime("%Y-%m-%d")}
    escribir(BANDEJA, [*mente._leer_jsonl(BANDEJA), fila])
    print("Anotado: se lee en la próxima tanda.")


def resultado(id_: str, veredicto: str, prueba: str) -> None:
    curadas = mente._leer_jsonl(CURADAS)
    idea = next((i for i in juntar(curadas, mente._leer_jsonl(IDEAS)) if i["id"] == id_), None)
    if idea is None:
        raise SystemExit(f"No conozco la idea {id_}")
    idea = {**idea, "resultado": veredicto, "prueba": prueba}
    escribir(CURADAS, [*[i for i in curadas if i["id"] != id_], idea])
    print(f"{idea['nombre']}: {veredicto}")


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="orden", required=True)
    t = sub.add_parser("tanda")
    t.add_argument("--cuantas", type=int, default=6, help="videos o textos por tanda")
    sub.add_parser("informe")
    sub.add_parser("conexion")
    g = sub.add_parser("agregar")
    g.add_argument("enlace")
    for x in ("--fuente", "--autor", "--texto"):
        g.add_argument(x, default="")
    r = sub.add_parser("resultado")
    r.add_argument("id")
    r.add_argument("veredicto", choices=["pasa", "no_pasa"])
    r.add_argument("prueba")
    a = ap.parse_args(argv)
    ahora = datetime.now(UTC)
    if a.orden == "agregar":
        agregar(a, ahora)
    elif a.orden == "conexion":
        bien, notas = redes.conexion(claves())
        print("\n".join(notas))
        raise SystemExit(0 if bien else 1)
    elif a.orden == "resultado":
        resultado(a.id, a.veredicto, a.prueba)
    else:
        tanda(ahora, getattr(a, "cuantas", 0), sin_red=a.orden == "informe")


if __name__ == "__main__":
    main()
