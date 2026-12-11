"""Publicación opcional de un informe de laboratorio en una rama aislada de PROBABLE."""

import subprocess
from pathlib import Path

ORIGENES = {
    "https://github.com/kriveraj-spec/PROBABLE",
    "git@github.com:kriveraj-spec/PROBABLE",
    "ssh://git@github.com/kriveraj-spec/PROBABLE",
}


def _git(raiz, *args, contenido=None):
    return (
        subprocess.run(
            ["git", *args],
            cwd=raiz,
            input=contenido.encode() if contenido is not None else None,
            capture_output=True,
            check=True,
        )
        .stdout.decode()
        .strip()
    )


def _enviar(raiz, origen, identificador, resumen, resultados):
    """Construye un commit raíz con dos archivos en memoria sin tocar índice ni rama local."""
    ref = f"refs/heads/replicas-2h/{identificador}"
    entradas = []
    for nombre, texto in [("resultados.json", resultados), ("resumen.md", resumen)]:
        blob = _git(raiz, "hash-object", "-w", "--stdin", contenido=texto)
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
            raiz, "commit-tree", arbol, "-m", f"Réplica de laboratorio {identificador}"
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
