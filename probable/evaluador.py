"""Evaluación progresiva y descriptiva sobre operaciones de diseño de memoria_v1."""

import sqlite3
from collections import defaultdict
from contextlib import closing
from dataclasses import dataclass
from heapq import heappop, heappush
from pathlib import Path

import pandas as pd

from probable.g01 import ET
from probable.memoria_lab import INICIO, VALIDACION, _texto, _utc

MINIMO = 10  # calentamiento exploratorio, no un umbral estadístico
PESO_BASE = 10
CLAVE = ["activo", "estrategia"]
CAMPOS = [
    *CLAVE,
    "sesion",
    "direccion",
    "volatilidad",
    "n_previo",
    "n_contexto",
    "estado",
    "p_base",
    "p_modelo",
    "positivo",
]


@dataclass
class _Cuenta:
    n: int = 0
    positivos: int = 0

    def agregar(self, positivo: int):
        self.n += 1
        self.positivos += positivo


def evaluar(ruta: Path, version: str, corte) -> pd.DataFrame:
    """Reconstruye pronósticos históricos. Solo puntúa salidas anteriores al corte."""
    instante = _utc(corte)
    uri = Path(ruta).resolve().as_uri() + "?mode=ro"
    inicio = pd.Timestamp(INICIO, tz=ET).value
    fin = pd.Timestamp(VALIDACION, tz=ET).value
    filas = []
    with closing(sqlite3.connect(uri, uri=True)) as db:
        registros = db.execute(
            """SELECT activo, estrategia, sesion, direccion, volatilidad, salida, r
               FROM memoria_v1 WHERE version=? AND salida >= ? AND salida < ?
               ORDER BY activo, estrategia, sesion""",
            (_texto(version), inicio, min(instante.value, fin)),
        )
        anterior = None
        for activo, estrategia, sesion, direccion, vol, salida, r in registros:
            clave = activo, estrategia
            if clave != anterior:
                general = _Cuenta()
                grupos = defaultdict(_Cuenta)
                pendientes = []
                anterior = clave
            # La memoria de LAB-1 registra fecha de señal, no su hora exacta.
            limite = pd.Timestamp(sesion, tz=ET).value
            if not inicio <= limite < salida:
                raise ValueError("cronología incompatible con LAB-1")
            while pendientes and pendientes[0][0] < limite:
                _, grupo, y = heappop(pendientes)
                general.agregar(y)
                grupos[grupo].agregar(y)
            contexto = direccion, vol
            local = grupos[contexto]
            base = (general.positivos + 1) / (general.n + 2)
            modelo = base
            if "sin_historia" in contexto:
                estado = "sin_historia"
            elif local.n < MINIMO:
                estado = "muestra_insuficiente"
            else:
                estado = "experimental"
                modelo = (local.positivos + PESO_BASE * base) / (local.n + PESO_BASE)
            positivo = int(r > 0)
            filas.append(
                (*clave, sesion, *contexto, general.n, local.n, estado, base, modelo, positivo)
            )
            heappush(pendientes, (salida, contexto, positivo))
    return pd.DataFrame(filas, columns=CAMPOS)


def informe(detalle: pd.DataFrame) -> pd.DataFrame:
    """Brier emparejado por activo y estrategia. Incluye el calentamiento de ambos métodos."""
    datos = detalle.assign(
        usa_contexto=detalle.estado.eq("experimental").astype(int),
        error_base=(detalle.p_base - detalle.positivo) ** 2,
        error_modelo=(detalle.p_modelo - detalle.positivo) ** 2,
    )
    tabla = datos.groupby(CLAVE, as_index=False).agg(
        operaciones=("positivo", "size"),
        con_contexto=("usa_contexto", "sum"),
        brier_base=("error_base", "mean"),
        brier_modelo=("error_modelo", "mean"),
    )
    tabla["mejora"] = tabla.brier_base - tabla.brier_modelo
    return tabla
