"""Convierte operaciones del laboratorio en jornadas para probable.comparador (de Codex).

Cada estrategia es una cartera con el mismo capital por ETF. Cada operación compra
`capital / precio de entrada` participaciones (fraccionarias, sin reinvertir) y se valora al
cierre de cada sesión mientras está abierta. Los costos van aparte, en la sesión de entrada y
en la de salida, para no cobrar dos veces el diferencial (coordinacion/Comparador.md §2).

Si una posición abierta no tiene cierre en una sesión del calendario, se lanza ValueError:
la comparación queda pendiente (Comparador.md §3).
"""

from __future__ import annotations

from collections import defaultdict
from datetime import date
from decimal import Decimal

import pandas as pd
import pandas_market_calendars as mcal

from probable import laboratorio as lab
from probable.comparador import Jornada

ET = "America/New_York"


def calendario_nyse(inicio: date, fin: date) -> list[date]:
    """Sesiones NYSE entre dos fechas inclusive, de una fuente independiente de las operaciones."""
    cal = mcal.get_calendar("NYSE").schedule(start_date=inicio, end_date=fin)
    return [d.date() for d in cal.index]


def _d(x: float) -> Decimal:
    return Decimal(repr(float(x)))


def _fecha(t: pd.Timestamp) -> date:
    return pd.Timestamp(t).tz_convert(ET).date()


class Precios:
    """Cierres diarios por activo, con consulta del cierre previo dentro del calendario."""

    def __init__(self, cierres: dict[str, pd.Series], calendario: list[date]):
        self.cal = calendario
        self.pos = {d: k for k, d in enumerate(calendario)}
        self.c = {a: {d: _d(v) for d, v in s.items()} for a, s in cierres.items()}

    def cierre(self, activo: str, d: date) -> Decimal:
        try:
            return self.c[activo][d]
        except KeyError:
            raise ValueError(f"{activo} sin cierre el {d}: comparación pendiente") from None


def flujos_operacion(op: pd.Series, precios: Precios, capital: Decimal) -> tuple[
        dict[date, Decimal], dict[date, Decimal]]:
    """Variación bruta al cierre y costos por sesión de una operación larga."""
    a, c = op["activo"], Decimal(repr(lab.costo_lado(op["activo"])))
    ent, sal = _d(op["entrada"]), _d(op["salida"])
    q = capital / ent
    d0, d1 = _fecha(op["entrada_t"]), _fecha(op["salida_t"])
    if d0 not in precios.pos or d1 not in precios.pos:
        raise ValueError(f"operación fuera del calendario: {d0} a {d1}")
    bruto: dict[date, Decimal] = {}
    if d0 == d1:
        bruto[d0] = q * (sal - ent)
    else:
        previo = ent
        for k in range(precios.pos[d0], precios.pos[d1]):
            d = precios.cal[k]
            cierre = precios.cierre(a, d)
            bruto[d] = q * (cierre - previo)
            previo = cierre
        bruto[d1] = q * (sal - previo)
    costos = defaultdict(Decimal)
    costos[d0] += q * ent * c
    costos[d1] += q * sal * c
    return bruto, dict(costos)


def jornadas(ops: pd.DataFrame, precios: Precios, capital: Decimal) -> list[Jornada]:
    """Una jornada por sesión del calendario. Cero solo donde no hubo posición ni costos."""
    bruto, costos = defaultdict(Decimal), defaultdict(Decimal)
    for _, op in ops.iterrows():
        b, c = flujos_operacion(op, precios, capital)
        for d, v in b.items():
            bruto[d] += v
        for d, v in c.items():
            costos[d] += v
    return [Jornada(d, bruto[d], costos[d]) for d in precios.cal]


def neto_por_operaciones(ops: pd.DataFrame, capital: Decimal) -> Decimal:
    """Resultado neto calculado operación por operación, para cuadrar con las jornadas."""
    total = Decimal(0)
    for _, op in ops.iterrows():
        c = Decimal(repr(lab.costo_lado(op["activo"])))
        ent, sal = _d(op["entrada"]), _d(op["salida"])
        q = capital / ent
        total += q * (sal - ent) - q * c * (ent + sal)
    return total


def jornadas_referencia(activos: list[str], aperturas: dict[str, pd.Series],
                        precios: Precios, capital: Decimal) -> list[Jornada]:
    """Referencia B: comprar cada ETF en la apertura de la primera sesión y mantenerlo,
    valorado al cierre. Paga el costo de entrada; sin venta dentro del periodo."""
    bruto, costos = defaultdict(Decimal), defaultdict(Decimal)
    d0 = precios.cal[0]
    for a in activos:
        try:
            ap = _d(aperturas[a][d0])
        except KeyError:
            raise ValueError(f"{a} sin apertura el {d0}: comparación pendiente") from None
        q = capital / ap
        costos[d0] += q * ap * Decimal(repr(lab.costo_lado(a)))
        previo = ap
        for d in precios.cal:
            cierre = precios.cierre(a, d)
            bruto[d] += q * (cierre - previo)
            previo = cierre
    return [Jornada(d, bruto[d], costos[d]) for d in precios.cal]
