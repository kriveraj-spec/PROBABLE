"""Salirse sin miedo cuando el gráfico se pone en contra y volver a entrar cuando vuelve a apoyar la idea (LAB-SV1). Funciones puras.

Rivera, 31-dic-2026: «Q no tenga miedo a salirse de las operaciones y volver a meterse».

La idea conserva su objetivo y su plazo de partida: salir no la termina, la deja en espera. Cada vuelta estrena freno, porque el anterior
pertenecía a otro precio, y solo se hace si lo que falta hasta el objetivo paga varias veces la ida y vuelta."""

from __future__ import annotations

from itertools import product
from typing import NamedTuple

import numpy as np

from probable import mercados as mk

VUELTAS = 3  # cuántas veces puede volver una misma idea


class Regla(NamedTuple):
    sale: int  # se sale con tantas señales a favor o menos, de seis
    vuelve: int  # vuelve con tantas o más
    perdiendo: bool  # solo se sale si va bajo su precio de entrada
    siempre: bool  # también vuelve cuando la sacó su freno o su gráfico


REGLAS = tuple(Regla(*x) for x in product((1, 2), (4, 5), (True, False), (True, False)))


def se_sale(r: Regla, fuerza: int, precio: float, entrada: float) -> bool:
    return fuerza <= r.sale and (precio < entrada or not r.perdiendo)


def vuelve(r: Regla, fuerza: int, precio: float, objetivo: float, rota: bool, lado: float) -> bool:
    return fuerza >= r.vuelve and not rota and float(np.log(objetivo / precio)) >= mk.VECES_COSTO * 2 * lado


def freno(precio: float, normal: float) -> float:
    return mk.niveles(precio, normal)[1]
