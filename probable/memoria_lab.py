"""Memoria local de investigación LAB-1. Solo aprende de operaciones cerradas de diseño."""

import math
import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from probable.g01 import ET

INICIO = date(2016, 1, 4)
VALIDACION = date(2022, 1, 1)
FINAL = date(2025, 1, 2)


def contextos(cierres: pd.Series, calendario: list[date]) -> pd.DataFrame:
    """Contexto previo por sesión. Una fecha ausente rompe la ventana hasta recuperar 41 cierres."""
    indice = pd.Index(calendario)
    if not indice.is_unique or not indice.is_monotonic_increasing or not len(indice):
        raise ValueError("calendario vacío, desordenado o duplicado")
    if not cierres.index.is_unique or not cierres.index.isin(indice).all():
        raise ValueError("cierre duplicado o fuera del calendario")
    prev = cierres.reindex(indice).astype(float).shift(1)
    prev = prev.where(np.isfinite(prev) & (prev > 0))
    retorno = np.log(prev).diff()
    recorrido = retorno.abs().rolling(20).sum()
    eficiencia = retorno.rolling(20).sum() / recorrido.where(recorrido != 0, 1)
    sigma = retorno.rolling(20).std()
    base = sigma.shift(20)
    direccion = np.select(
        [eficiencia > 0.30, eficiencia < -0.30], ["alcista", "bajista"], default="lateral"
    )
    vol = np.where(sigma > base, "mayor", "igual_o_menor")
    resultado = pd.DataFrame({"direccion": direccion, "volatilidad": vol}, index=indice)
    return resultado.where(base.notna() & sigma.notna(), "sin_historia")


def _utc(valor) -> pd.Timestamp:
    t = pd.Timestamp(valor)
    if pd.isna(t) or t.tzinfo is None:
        raise ValueError("se requiere una hora válida con zona")
    return t.tz_convert("UTC")


def _texto(valor) -> str:
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError("identificador vacío")
    return valor


_TABLA = """
CREATE TABLE IF NOT EXISTS memoria_v1 (
    version TEXT, activo TEXT, estrategia TEXT, sesion TEXT,
    entrada INTEGER, salida INTEGER, r REAL, direccion TEXT, volatilidad TEXT,
    PRIMARY KEY(version, activo, estrategia, sesion)
)
"""


def registrar(
    ruta: Path,
    version: str,
    activo: str,
    operaciones: pd.DataFrame,
    cierres: pd.Series,
    calendario: list[date],
) -> dict[str, int]:
    """Un activo por lote. Cada versión identifica código, datos y costos. Todo o nada."""
    _texto(version)
    _texto(activo)
    if any(type(s) is not date or s < INICIO or s >= FINAL for s in calendario):
        raise ValueError("calendario fuera de LAB-1")
    entorno = contextos(cierres, calendario)
    conteo = {"nuevas": 0, "repetidas": 0, "cruces": 0, "validacion": 0}
    if not {"sesion", "activo", "estrategia", "entrada_t", "salida_t", "r"} <= set(operaciones):
        raise ValueError("faltan columnas de operaciones LAB-1")
    with closing(sqlite3.connect(ruta)) as db, db:
        db.execute(_TABLA)
        for op in operaciones.itertuples(index=False):
            dia = op.sesion
            if op.activo != activo or type(dia) is not date or dia not in entorno.index:
                raise ValueError("activo o sesión incompatible")
            entrada, salida = _utc(op.entrada_t), _utc(op.salida_t)
            ini, fin = entrada.tz_convert(ET).date(), salida.tz_convert(ET).date()
            if not dia <= ini or salida <= entrada or fin >= FINAL:
                raise ValueError("cronología inválida o prueba final")
            if ini not in entorno.index or fin not in entorno.index:
                raise ValueError("ejecución fuera del calendario")
            if dia >= VALIDACION:
                conteo["validacion"] += 1
                continue
            if fin >= VALIDACION:
                conteo["cruces"] += 1
                continue
            r = float(op.r)
            if not math.isfinite(r) or r < -1:
                raise ValueError("rendimiento neto inválido")
            clave = (version, activo, _texto(op.estrategia), dia.isoformat())
            valores = (entrada.value, salida.value, r, *entorno.loc[dia])
            cur = db.execute(
                "INSERT INTO memoria_v1 VALUES (?,?,?,?,?,?,?,?,?) ON CONFLICT DO NOTHING",
                (*clave, *valores),
            )
            if cur.rowcount:
                conteo["nuevas"] += 1
            else:
                previo = db.execute(
                    """SELECT entrada,salida,r,direccion,volatilidad FROM memoria_v1
                    WHERE version=? AND activo=? AND estrategia=? AND sesion=?""",
                    clave,
                ).fetchone()
                if previo != valores:
                    raise ValueError("resultado incompatible con la versión registrada")
                conteo["repetidas"] += 1
    return conteo


def resumen(ruta: Path, version: str, corte) -> pd.DataFrame:
    """Consulta temporal estricta. Excluye incluso los cierres simultáneos al corte."""
    instante = _utc(corte)
    with closing(sqlite3.connect(Path(ruta).resolve().as_uri() + "?mode=ro", uri=True)) as db:
        return pd.read_sql_query(
            """SELECT activo, estrategia, direccion, volatilidad, COUNT(*) AS operaciones,
                      SUM(r > 0) AS positivas, AVG(r) AS media_neta, MIN(r) AS peor
               FROM memoria_v1 WHERE version=? AND salida < ?
               GROUP BY activo, estrategia, direccion, volatilidad
               ORDER BY activo, estrategia, direccion, volatilidad""",
            db,
            params=(_texto(version), instante.value),
        )
