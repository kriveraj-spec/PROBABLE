"""En cada revisión PROBABLE compara lo que puede hacer con una operación abierta y escoge lo mejor (LAB-CR2). Funciones puras.

Rivera, 29-dic-2026: «que siempre mire […] y si probable con su criterio decide sacarla o como ps», «osea que escoja la mejor opcion ps».

LAB-CR1 enseñó que decidir por señales sueltas hace salir de más. Aquí cada opción vale lo que dejó en miles de operaciones que estaban
igual: mismo plazo, mismo avance, misma fuerza en el gráfico y mismo tiempo gastado. Todas las opciones acaban en una venta, así que el
costo de vender es el mismo, y lo que se libera pasa a SPY, como en la cuenta. Solo se aparta del plan cuando otra opción fue claramente
mejor (`CLARO` errores estándar). El freno solo se acerca."""

from __future__ import annotations

import numpy as np

OPCIONES = ("dejar", "sacar", "cuidar", "correr")
DICE = {"dejar": "seguir con su plan", "sacar": "sacarla y pasar el dinero a SPY", "cuidar": "acercarle el freno", "correr": "quitarle el tope y dejarla correr"}
AVANCES = (-0.5, 0.0, 1 / 3, 2 / 3, 1.0)  # cortes de camino recorrido hacia el objetivo
FUERZAS = (2, 3, 4, 5)  # cortes de señales a favor, de seis
TIEMPOS = (1 / 3, 2 / 3)  # cortes de plazo gastado
CELDAS = (len(AVANCES) + 1) * (len(FUERZAS) + 1) * (len(TIEMPOS) + 1)
CUIDA, CORRE, ESTIRA = 0.5, 1.0, 1.0  # en movimientos normales: freno al cuidar, freno al dejar correr y cuánto se aleja el tope
CLARO, CASOS = 3.0, 100


def celda(avance, fuerza, gastado) -> np.ndarray:
    """Número de la situación. Vale para un número o para muchas velas a la vez."""
    a, f, t = np.searchsorted(AVANCES, avance, "right"), np.searchsorted(FUERZAS, fuerza, "right"), np.searchsorted(TIEMPOS, gastado, "right")
    return (a * (len(FUERZAS) + 1) + f) * (len(TIEMPOS) + 1) + t


def cambiar(opcion: str, precio: float, normal: float, objetivo: float, freno: float) -> tuple[float, float]:
    """(objetivo, freno) después de escoger «cuidar» o «correr»."""
    if opcion == "cuidar":
        return objetivo, max(freno, precio * float(np.exp(-CUIDA * normal)))
    if opcion == "correr":
        return max(objetivo, precio) * float(np.exp(ESTIRA * normal)), max(freno, precio * float(np.exp(-CORRE * normal)))
    return objetivo, freno


def escoger(tabla: dict, plazo: str, c: int) -> tuple[str, dict]:
    """La mejor opción en esa situación y lo que dejó frente al plan. Sin casos o sin diferencia clara, el plan."""
    x = tabla.get(plazo, {}).get(str(int(c)), {})
    buenas = {o: v for o, v in x.items() if v["pb"] > 0 and v["t"] >= CLARO and v["n"] >= CASOS}
    mejor = max(buenas, key=lambda o: buenas[o]["pb"], default="dejar")
    return mejor, buenas.get(mejor, {})


def porque(opcion: str, v: dict) -> str:
    if opcion == "dejar":
        return "ninguna otra opción fue claramente mejor que su plan en operaciones que estaban igual"
    return f"en {v['n']:,} operaciones que estaban igual, {DICE[opcion]} dejó {v['pb']:.0f} pb más que seguir con el plan".replace(",", ".")
