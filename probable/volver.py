"""Salirse sin miedo cuando el gráfico se pone en contra y volver a entrar cuando vuelve a apoyar la idea (LAB-SV1). Funciones puras.

Rivera, 31-dic-2026: «Q no tenga miedo a salirse de las operaciones y volver a meterse».

La idea conserva su objetivo y su plazo de partida: salir no la termina, la deja en espera. Cada vuelta estrena freno, porque el anterior
pertenecía a otro precio, y solo se hace si lo que falta hasta el objetivo paga varias veces la ida y vuelta."""

from __future__ import annotations

import zlib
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


REGLAS = tuple(Regla(*x) for x in product((1, 2), (4,), (True, False), (True, False)))


def se_sale(r: Regla, fuerza: int, precio: float, entrada: float) -> bool:
    return fuerza <= r.sale and (precio < entrada or not r.perdiendo)


def vuelve(r: Regla, fuerza: int, precio: float, objetivo: float, rota: bool, lado: float) -> bool:
    return fuerza >= r.vuelve and not rota and float(np.log(objetivo / precio)) >= mk.VECES_COSTO * 2 * lado


def freno(precio: float, normal: float) -> float:
    return mk.niveles(precio, normal)[1]


# ---------------------------------------------------------------- en vivo: otro tercio de las operaciones nuevas de bolsa de la cuenta simulada
DUDA = "se puso en contra y preferí salirme"
DEL_PLAN = ("tocó su freno", "el gráfico dejó de darle la razón")


def le_toca(ident: str, simbolo: str, lectura: str) -> bool:
    """Sorteo fijo al nacer, distinto del de `opciones.py`. Solo bolsa: es lo que se estudió."""
    return not mk.es_cripto(simbolo) and lectura in mk.LECTURAS and zlib.crc32(ident.encode()) % 3 == 1


def decidir(o: dict, precio: float, velas: int, de_idea: int, rota: bool, fuerza: int | None, r: Regla, spy: float | None, hora: str) -> str | None:
    """Por qué se vende ahora, o None si sigue. `velas`: desde que entró este tramo; `de_idea`: desde la primera entrada.
    `fuerza` None: no se ve bien el gráfico, y entonces manda el plan."""
    if o.get("vender"):
        return o["vender"]  # ya lo decidió y la orden no se llenó
    motivo = mk.salida(o, precio, velas, rota)
    if not motivo and fuerza is not None and velas > 0 and se_sale(r, fuerza, precio, o["precio"]):
        motivo = f"{DUDA}: le quedaban {fuerza} de 6 señales a favor"
    if motivo:
        o |= {"vender": motivo, "precio_vela": precio, "spy_sale": spy, "salio_en": de_idea}
    return motivo


def _tramos(ops: list[dict], raiz: dict) -> list[dict]:
    return [raiz, *sorted((o for o in ops if o.get("idea") == raiz["id"] and not o.get("anulada")), key=lambda o: o["vuelta"])]


def volver(ops: list[dict], raiz: dict, precio: float, de_idea: int, rota: bool, fuerza: int | None, r: Regla, lado: float) -> dict | None:
    """Con qué vuelve a entrar una idea que está fuera, o None si todavía no toca."""
    x = _tramos(ops, raiz)
    ult, queda = x[-1], raiz["vence"] - de_idea
    razon = ult.get("por_que_cerro") or ""
    if any(not o.get("cerrada") for o in x) or len(x) > VUELTAS or not (razon.startswith(DUDA) or (r.siempre and razon in DEL_PLAN)):
        return None
    if fuerza is None or queda <= 0 or de_idea <= ult.get("salio_en", de_idea) or not vuelve(r, fuerza, precio, raiz["objetivo"], rota, lado):
        return None
    normal = float(np.log(raiz["objetivo"] / raiz["precio"])) / mk.OBJETIVO
    return {"objetivo": raiz["objetivo"], "freno": freno(precio, normal), "vence": queda, "idea": raiz["id"], "vuelta": len(x), "maneja": "volver"}


def marcador(ops: list[dict]) -> dict:
    """Ideas que ya terminaron de las dos formas. Positivo: salirse y volver dejó más que el plan. Vela contra vela, lo libre en SPY
    y cada vuelta pagada, como en el estudio."""
    mas, volvio = [], 0
    for raiz in ops:
        p = raiz.get("segun_plan")
        if raiz.get("maneja") != "volver" or raiz.get("idea") or raiz.get("anulada") or not p:
            continue
        x = _tramos(ops, raiz)
        if not all(o.get("cerrada") and o.get("precio_vela") and o.get("entra_vela") and o.get("spy_entra") and o.get("spy_sale") for o in x) or not p.get("spy"):
            continue
        suyo = sum(np.log(o["precio_vela"] / o["entra_vela"]) - np.log(o["spy_sale"] / o["spy_entra"]) for o in x) - (len(x) - 1) * raiz.get("costo_vuelta", 0.0)
        mas.append(1e4 * float(suyo - np.log(p["precio"] / raiz["entra_vela"]) + np.log(p["spy"] / raiz["spy_entra"])))
        volvio += len(x) > 1
    return {"casos": len(mas), "volvio": volvio, "contra_plan": round(float(np.mean(mas)), 1) if mas else None}


def contar(ops: list[dict]) -> list[str]:
    mias = [o for o in ops if o.get("maneja") == "volver" and not o.get("anulada")]
    if not mias:
        return []
    ideas, vueltas, m = [o for o in mias if not o.get("idea")], [o for o in mias if o.get("idea")], marcador(mias)
    fuera = [o for o in mias if o.get("cerrada") and (o.get("por_que_cerro") or "").startswith(DUDA)]
    L = [(f"En otra de cada tres operaciones nuevas de bolsa no me da miedo salirme y volver, con dinero simulado: llevo {len(ideas)} {'idea' if len(ideas) == 1 else 'ideas'}, "
          f"me salí {len(fuera)} {'vez' if len(fuera) == 1 else 'veces'} porque el gráfico se puso en contra y volví {len(vueltas)}.")]
    if vueltas:
        u = max(vueltas, key=lambda o: o["abierta"])
        L.append(f"La última vuelta fue en {u['simbolo']} ({u['lectura']} {u['plazo']}).")
    if m["casos"]:
        L.append(f"En {m['casos']} {'idea terminada' if m['casos'] == 1 else 'ideas terminadas'} de las dos formas, hacerlo así dejó {abs(m['contra_plan']):.1f} pb "
                 f"{'más' if m['contra_plan'] >= 0 else 'menos'} que el plan por operación, contando lo que cuesta cada vuelta.")
    return L
