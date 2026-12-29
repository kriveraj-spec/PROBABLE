"""Puente con Blood: los dos cálculos más pesados de simulación, compilados. Python sigue mandando y es el respaldo.

El código está en `blood/probable.blood` y se compila con `herramientas/compilar_blood.sh` (versión fija). Si no está
compilado, si `PROBABLE_BLOOD=0` o si algo falla, estas funciones devuelven None y quien llama usa NumPy: los resultados son
los mismos (tests/test_blood.py). La biblioteca lleva en el nombre la huella del código: si el código cambia, la vieja no se usa."""

from __future__ import annotations

import ctypes
import hashlib
import os
import warnings
from functools import cache
from pathlib import Path

import numpy as np

CODIGO = Path(__file__).resolve().parent.parent / "blood"
ANCHO = 12  # columnas por grupo: lo que Blood suma de una vez


def huella() -> str:
    return hashlib.sha256(b"".join((CODIGO / n).read_bytes().replace(b"\r\n", b"\n") for n in ("package.blood", "probable.blood"))).hexdigest()[:16]


def ruta() -> Path:
    return CODIGO / "compilado" / f"probable-{huella()}.so"


@cache
def _cargar() -> ctypes.CDLL | None:
    try:
        lib = ctypes.CDLL(str(ruta()))
        lib.probable_remuestreo.restype, lib.probable_sesion.restype = ctypes.c_int32, ctypes.c_int64
        return lib
    except (OSError, AttributeError):
        return None


def biblioteca() -> ctypes.CDLL | None:
    return None if os.environ.get("PROBABLE_BLOOD") == "0" else _cargar()


def _tira(x: np.ndarray, tipo: type) -> tuple[ctypes.c_void_p, ctypes.c_size_t, np.ndarray]:
    x = np.ascontiguousarray(x, dtype=tipo)
    return ctypes.c_void_p(x.ctypes.data), ctypes.c_size_t(x.size), x  # el arreglo viaja también para que siga vivo


def _llamar(f, *args) -> int:
    """Los arreglos van como (puntero, largo). Blood devuelve 0 si se detuvo por un error."""
    planos, vivos = [], []
    for a in args:
        if isinstance(a, tuple):
            planos += a[:2]
            vivos.append(a[2])
        else:
            planos.append(a)
    r = f(*planos)
    if r == 0:
        warnings.warn(f"Blood se detuvo en {f.__name__}; se usa Python", RuntimeWarning, stacklevel=3)
    return r


def remuestreo(x: np.ndarray, rng: np.random.Generator, n_rep: int, p: float) -> np.ndarray | None:
    """Repetición × columna: suma de `x` (sesión × columna) en las sesiones que sortea el bootstrap por bloques.
    Usa el mismo sorteo que daría `rng` recién creado, pero no lo mueve."""
    lib, (n, k), e = biblioteca(), x.shape, rng.bit_generator.state
    if lib is None or n < 2 or e["bit_generator"] != "PCG64" or e["has_uint32"]:
        return None
    grupos, mitad = -(-k // ANCHO), 2**64 - 1
    y = np.zeros((n, grupos * ANCHO))
    y[:, :k] = x
    s = e["state"]
    estado = np.array([v for w in (s["state"], s["inc"]) for v in (w >> 64, w & mitad)], np.uint64)
    out = np.empty((n_rep, grupos * ANCHO))
    r = _llamar(lib.probable_remuestreo, _tira(y.reshape(n, grupos, ANCHO).transpose(1, 0, 2), np.float64), _tira(estado, np.uint64),
                ctypes.c_uint64(n), ctypes.c_uint64(n_rep), ctypes.c_double(p), _tira(out, np.float64))
    return out[:, :k] if r > 0 else None


def sesion(dim: list[int], cuenta: np.ndarray, lote: np.ndarray, mio: np.ndarray, mira: np.ndarray, vela: np.ndarray, spy: np.ndarray,
           neto: np.ndarray, bruto: np.ndarray, sale: np.ndarray, traidas: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray] | None:
    """Las cuentas de `miles.sesion`. El formato de cada arreglo está en `blood/probable.blood`. Devuelve (enteros, dólares, duermen)."""
    lib = biblioteca()
    if lib is None:
        return None
    n = len(cuenta)
    cupos = 1 << 18
    while True:
        ent, usd, duermen = np.zeros((n, 5), np.int64), np.zeros((n, 5)), np.empty((cupos, 4), np.int64)
        r = _llamar(lib.probable_sesion, _tira(np.array(dim), np.int64), _tira(cuenta, np.int64), _tira(lote, np.float64), _tira(mio, np.uint8),
                    _tira(mira, np.int8), _tira(vela, np.uint8), _tira(spy, np.int8), _tira(neto, np.float32), _tira(bruto, np.float32),
                    _tira(sale, np.int16), _tira(traidas, np.int64), _tira(ent, np.int64), _tira(usd, np.float64), _tira(duermen, np.int64))
        if r == -1:  # no cupieron las que duermen
            cupos *= 8
            continue
        if r == 0:
            return None
        q = duermen[: r - 1]
        return ent, usd, q[np.argsort(q[:, 0], kind="stable")]  # en el orden de NumPy: por vela, cuenta y activo
