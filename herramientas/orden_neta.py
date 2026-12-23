"""Órdenes con signo en una cuenta de Alpaca compartida por varios libros (solo paper).

Alpaca ve UNA posición por símbolo, no una por libro. Rechaza (23-dic-2026, 3 de 10 órdenes del rebalanceo):
- una compra mientras haya viva una venta del mismo símbolo, y al revés («potential wash trade»);
- una venta mayor que lo que hay en largo («insufficient qty»): pasar de largo a corto exige dos órdenes, y el corto
  solo admite acciones enteras.
`enviar` parte la orden al cruzar cero y espera a que se llene la primera parte. Quien tenga varias patas en el mismo
símbolo debe sumarlas antes y mandar solo el neto."""

from __future__ import annotations

import math
import time
from collections.abc import Callable

INTENTOS, ESPERA = 15, 1.0  # segundos: una orden a mercado en paper se llena casi al instante
SIN_ORDEN = "neteada"       # patas que se anulan entre sí: no hay orden, el precio es el de la señal


def posicion(cli, simbolo: str) -> float:
    return next((float(p.qty) for p in cli.get_all_positions() if p.symbol == simbolo), 0.0)


def partes(pos: float, delta: float) -> list[float]:
    """Trozos con signo para mover `delta` desde `pos` sin cruzar cero en una sola orden."""
    if delta == 0:
        return []
    if pos * delta >= 0:  # abre o amplía: en corto, solo enteras
        q = delta if delta > 0 else -float(math.floor(-delta + 1e-9))
        return [q] if q else []
    if abs(delta) <= abs(pos) + 1e-9:
        return [delta]
    resto = round(delta + pos, 9)
    return [-pos, *partes(0.0, resto)]


def _llenada(cli, oid: str) -> bool:
    for i in range(INTENTOS):
        if cli.get_order_by_id(oid).filled_at:
            return True
        if i < INTENTOS - 1:
            time.sleep(ESPERA)
    return False


def _deshacer(cli, orden: Callable[[str, float, bool], str], simbolo: str, oid: str) -> str:
    """Anula lo que quede de `oid` y devuelve lo que se haya llenado. Texto de lo ocurrido para la bitácora."""
    try:
        if not cli.get_order_by_id(oid).filled_at:
            cli.cancel_order_by_id(oid)
            time.sleep(ESPERA)
        o = cli.get_order_by_id(oid)
        q = float(o.filled_qty or 0)
        if q:
            orden(simbolo, q, o.side.value == "sell")
        return f"deshecha la primera parte ({q:g})"
    except Exception as e:  # noqa: BLE001 — se informa: la conciliación diaria mostrará el descuadre
        return f"NO se pudo deshacer la primera parte {oid}: {str(e)[:120]}"


def enviar(cli, orden: Callable[[str, float, bool], str], simbolo: str, delta: float) -> tuple[str, float]:
    """Mueve la cuenta `delta` acciones (con signo). Devuelve (ids unidos por «+», cantidad con signo enviada).

    `orden(simbolo, cantidad, compra)` manda una orden a mercado y devuelve su id. Si la segunda parte falla, deshace la
    primera y lanza RuntimeError: el que llama no se queda con media posición."""
    trozos = partes(posicion(cli, simbolo), round(delta, 9))
    if not trozos:
        raise RuntimeError(f"{delta:g} {simbolo}: nada que se pueda enviar (el corto exige acciones enteras)")
    primero = orden(simbolo, abs(trozos[0]), trozos[0] > 0)
    if len(trozos) == 1:
        return primero, trozos[0]
    try:
        if not _llenada(cli, primero):
            raise RuntimeError("la primera parte no se llenó a tiempo")
        segundo = orden(simbolo, abs(trozos[1]), trozos[1] > 0)
    except Exception as e:
        raise RuntimeError(f"{str(e)[:160]}; {_deshacer(cli, orden, simbolo, primero)}") from e
    return f"{primero}+{segundo}", round(sum(trozos), 9)


def precio(cli, ids: str) -> float | None:
    """Precio medio de las órdenes de `ids`; None si alguna aún no se llenó."""
    ordenes = [cli.get_order_by_id(i) for i in ids.split("+")]
    if any(not o.filled_avg_price or not o.filled_at for o in ordenes):
        return None
    q = [float(o.filled_qty) for o in ordenes]
    return sum(float(o.filled_avg_price) * x for o, x in zip(ordenes, q, strict=True)) / sum(q)
