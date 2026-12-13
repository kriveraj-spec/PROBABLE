"""Publicación opcional de un informe de laboratorio en una rama aislada de PROBABLE."""

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

from herramientas.informe_replica import serializar, texto

ORIGENES = {
    "https://github.com/kriveraj-spec/PROBABLE",
    "git@github.com:kriveraj-spec/PROBABLE",
    "ssh://git@github.com/kriveraj-spec/PROBABLE",
}


def _git(raiz, *args, contenido=None):
    proceso = subprocess.run(
        ["git", *args],
        check=False,
        cwd=raiz,
        input=contenido.encode() if contenido is not None else None,
        capture_output=True,
    )
    if proceso.returncode:
        detalle = proceso.stderr.decode(errors="replace").strip()
        raise RuntimeError(
            f"Git falló al ejecutar {args[0]} (código {proceso.returncode}). {detalle}"
        )
    return proceso.stdout.decode().strip()


def _identidad(raiz):
    """Completa la identidad solo para el commit automático, sin cambiar la configuración."""
    opciones = []
    for campo, valor in (
        ("user.name", "PROBABLE"),
        ("user.email", "replicas@probable.invalid"),
    ):
        consulta = subprocess.run(
            ["git", "config", "--get", campo],
            check=False,
            cwd=raiz,
            capture_output=True,
        )
        if consulta.returncode not in (0, 1):
            raise RuntimeError(consulta.stderr.decode(errors="replace").strip())
        if not consulta.stdout.strip():
            opciones.extend(["-c", f"{campo}={valor}"])
    return opciones


def _enviar(raiz, origen, identificador, resumen, resultados):
    """Construye un commit raíz con dos archivos en memoria sin tocar índice ni rama local."""
    ref = f"refs/heads/replicas-2h/{identificador}"
    entradas = []
    for nombre, valor in [("resultados.json", resultados), ("resumen.md", resumen)]:
        blob = _git(raiz, "hash-object", "-w", "--stdin", contenido=valor)
        entradas.append(f"100644 blob {blob}\t{nombre}\n")
    arbol = _git(raiz, "mktree", contenido="".join(entradas))
    existente = _git(raiz, "ls-remote", "--refs", origen, ref)
    if existente:
        actual = existente.split()[0]
        _git(raiz, "fetch", "--no-tags", "--no-write-fetch-head", origen, ref)
        if _git(raiz, "rev-parse", actual + "^{tree}") != arbol:
            raise ValueError("La rama de réplica ya existe con contenido diferente")
    else:
        commit = _git(
            raiz,
            *_identidad(raiz),
            "commit-tree",
            arbol,
            "-m",
            f"Réplica de laboratorio {identificador}",
        )
        _git(raiz, "push", origen, f"{commit}:{ref}")
    return ref.removeprefix("refs/heads/")


def compartir(raiz: Path, identificador: str, resumen: str, resultados: str):
    """Solo se llama al solicitar expresamente la publicación del agregado recién generado."""
    origen = _git(raiz, "remote", "get-url", "--push", "--all", "origin")
    if origen.removesuffix(".git") not in ORIGENES:
        raise ValueError(
            "Se requiere un único origen de GitHub para kriveraj-spec/PROBABLE"
        )
    return _enviar(raiz, origen, identificador, resumen, resultados)


def publicar_guardado(raiz, ruta):
    """Usa el JSON verificado y reconstruye el resumen. No lee barras ni diarios."""
    identificador = ruta.name
    if not re.fullmatch(r"[0-9a-f]{16}", identificador):
        raise ValueError("Identificador de réplica inválido")
    contenido = (ruta / "resultados.json").read_text(encoding="utf-8")
    if hashlib.sha256(contenido.encode()).hexdigest()[:16] != identificador:
        raise ValueError("El identificador no coincide con los resultados guardados")
    informe = json.loads(contenido)
    if informe.get("protocolo") != 1 or serializar(informe) != contenido:
        raise ValueError("Formato de réplica incompatible")
    try:
        rama = compartir(raiz, identificador, texto(informe), contenido)
    except (RuntimeError, ValueError) as exc:
        raise SystemExit(
            f"{exc}\nInforme guardado en {ruta}. Para reintentar desde la raíz del proyecto, "
            f'ejecuta uv run --no-project python -m herramientas.compartir_replica "{ruta}"'
        ) from exc
    print(
        f"Informe disponible en https://github.com/kriveraj-spec/PROBABLE/tree/{rama}"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "replica", help="Identificador de 16 caracteres o carpeta del informe"
    )
    args = parser.parse_args()
    raiz = Path(__file__).resolve().parents[1]
    ruta = Path(args.replica)
    if re.fullmatch(r"[0-9a-f]{16}", args.replica):
        ruta = raiz / "coordinacion" / "replicas_2h" / args.replica
    publicar_guardado(raiz, ruta)


if __name__ == "__main__":
    main()
