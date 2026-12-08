"""Comparación descriptiva de dos carteras simuladas con el mismo capital inicial."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class Jornada:
    """Variación monetaria antes de costos, valorada al cierre e incluyendo posiciones abiertas."""

    fecha: date
    bruto: Decimal
    costos: Decimal


@dataclass(frozen=True)
class Comparacion:
    sesiones: int
    neto_a: Decimal
    neto_b: Decimal
    diferencia: Decimal
    mejor_fecha_relativa_a: date
    diferencia_sin_mejor_fecha: Decimal
    caida_maxima_a: Decimal
    caida_maxima_b: Decimal


def _serie(filas: Iterable[Jornada], fechas: set[date], nombre: str) -> dict[date, Decimal]:
    serie = {}
    for fila in filas:
        if type(fila.fecha) is not date or fila.fecha not in fechas:
            raise ValueError(f"{nombre} tiene fecha fuera del calendario: {fila.fecha}")
        if fila.fecha in serie:
            raise ValueError(f"{nombre} repite la sesión {fila.fecha}")
        if not all(isinstance(x, Decimal) and x.is_finite() for x in (fila.bruto, fila.costos)):
            raise ValueError(f"{nombre} requiere importes Decimal finitos en {fila.fecha}")
        if fila.costos < 0:
            raise ValueError(f"{nombre} tiene costos negativos en {fila.fecha}")
        serie[fila.fecha] = fila.bruto - fila.costos
    faltan = fechas.difference(serie)
    if faltan:
        raise ValueError(f"{nombre} sin datos para {min(faltan)} ({len(faltan)} pendientes)")
    return serie


def _caida(cambios: Iterable[Decimal]) -> Decimal:
    acumulado = maximo = caida = Decimal(0)
    for cambio in cambios:
        acumulado += cambio
        maximo = max(maximo, acumulado)
        caida = max(caida, maximo - acumulado)
    return caida


def comparar(calendario: Iterable[date], a: Iterable[Jornada], b: Iterable[Jornada]) -> Comparacion:
    """Empareja por fecha. El calendario esperado debe venir de una fuente independiente."""
    dias = list(calendario)
    if len(dias) < 2 or any(type(d) is not date for d in dias):
        raise ValueError("se requieren al menos dos fechas de sesión válidas")
    fechas = set(dias)
    if dias != sorted(fechas):
        raise ValueError("calendario repetido o desordenado")
    x = _serie(a, fechas, "A")
    y = _serie(b, fechas, "B")
    mejor = max(dias, key=lambda d: x[d] - y[d])
    total_a = sum((x[d] for d in dias), Decimal(0))
    total_b = sum((y[d] for d in dias), Decimal(0))
    diferencia = total_a - total_b
    return Comparacion(
        sesiones=len(dias),
        neto_a=total_a,
        neto_b=total_b,
        diferencia=diferencia,
        mejor_fecha_relativa_a=mejor,
        diferencia_sin_mejor_fecha=diferencia - (x[mejor] - y[mejor]),
        caida_maxima_a=_caida(x[d] for d in dias),
        caida_maxima_b=_caida(y[d] for d in dias),
    )
