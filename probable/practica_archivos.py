"""Reinicio de la práctica con un único escritor y los dos archivos de siempre."""

import hashlib
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


def _huella(texto):
    return hashlib.sha256(texto.replace("\r\n", "\n").encode("utf-8")).hexdigest()


def _reemplazar(ruta, texto):
    with NamedTemporaryFile(dir=ruta.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(texto.encode("utf-8"))
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            f.close()
            tmp.unlink(missing_ok=True)
            raise
    try:
        tmp.replace(ruta)
    finally:
        tmp.unlink(missing_ok=True)


def cargar(estado, diario):
    texto = diario.read_text(encoding="utf-8") if diario.exists() else ""
    digest = _huella(texto)
    pendiente = estado.with_suffix(".pendiente")
    # Si se interrumpió tras sustituir el diario, sus resultados ya han
    # sido aprendidos por la memoria preparada. No volver a aplicarlos.
    if pendiente.exists() and diario.exists():
        nuevo = json.loads(pendiente.read_text(encoding="utf-8"))
        if nuevo["diario_sha256"] == digest:
            pendiente.replace(estado)
    if estado.exists() != diario.exists():
        raise ValueError(
            "Falta el estado o el diario de práctica. Restaurar la misma copia de ambos"
        )
    e = json.loads(estado.read_text(encoding="utf-8")) if estado.exists() else {"calificado": None}
    if e.get("diario_sha256", digest) != digest:
        raise ValueError("El diario no coincide con su memoria. Conservar ambos para revisión")
    filas = [json.loads(linea) for linea in texto.splitlines() if linea.strip()]
    return e, filas


def guardar(estado, diario, e, filas):
    texto = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in filas)
    pendiente = estado.with_suffix(".pendiente")
    preparado = {**e, "diario_sha256": _huella(texto)}
    _reemplazar(pendiente, json.dumps(preparado, allow_nan=False))
    _reemplazar(diario, texto)
    pendiente.replace(estado)
