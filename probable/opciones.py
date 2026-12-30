"""En cada revisión PROBABLE compara lo que puede hacer con una operación abierta y escoge lo mejor (LAB-CR2). Funciones puras.

Rivera, 29-dic-2026: «que siempre mire […] y si probable con su criterio decide sacarla o como ps», «osea que escoja la mejor opcion ps».

LAB-CR1 enseñó que decidir por señales sueltas hace salir de más. Aquí cada opción vale lo que dejó en miles de operaciones que estaban
igual: mismo plazo, mismo avance, misma fuerza en el gráfico y mismo tiempo gastado. Todas las opciones acaban en una venta, así que el
costo de vender es el mismo, y lo que se libera pasa a SPY, como en la cuenta. Solo se aparta del plan cuando otra opción fue claramente
mejor (`CLARO` errores estándar). El freno solo se acerca."""

from __future__ import annotations

import zlib

import numpy as np

from probable import mercados as mk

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


# ---------------------------------------------------------------- en vivo: una de cada tres operaciones nuevas de bolsa de la cuenta simulada
def le_toca(ident: str, simbolo: str, lectura: str) -> bool:
    """Sorteo fijo al nacer. Solo bolsa: es lo que se estudió. La moneda de control nunca."""
    return not mk.es_cripto(simbolo) and lectura in mk.LECTURAS and zlib.crc32(ident.encode()) % 3 == 0


def _plan(o: dict) -> dict:
    return o.setdefault("plan", {"objetivo": o["objetivo"], "freno": o["freno"]})


def situacion(o: dict, precio: float, velas: int, fuerza: int) -> int:
    camino = np.log(precio / o["precio"]) / np.log((o.get("plan") or o)["objetivo"] / o["precio"])
    return int(celda(camino, fuerza, velas / o["vence"]))


def segun_plan(o: dict, precio: float, velas: int, rota: bool, spy: float | None, hora: str) -> None:
    """Anota una sola vez cuándo y a cuánto habría salido con su plan de partida, aunque ya se haya vendido."""
    if "segun_plan" not in o and (m := mk.salida(o | _plan(o), precio, velas, rota)):
        o["segun_plan"] = {"precio": precio, "hora": hora, "motivo": m, "spy": spy}


def decidir(o: dict, precio: float, velas: int, rota: bool, fuerza: int | None, tabla: dict, spy: float | None, hora: str) -> str | None:
    """Por qué se vende ahora, o None si sigue. `fuerza` None: no se ve bien el gráfico, y entonces manda el plan."""
    segun_plan(o, precio, velas, rota, spy, hora)
    if o.get("vender"):
        return o["vender"]  # ya lo decidió y la orden no se llenó
    motivo, llego = mk.salida(o, precio, velas, rota), precio >= o["objetivo"] and velas < o["vence"] and not rota
    if fuerza is not None and velas > 0 and (llego or not motivo):
        c = situacion(o, precio, velas, fuerza)
        if c not in o.setdefault("vistas", []):
            o["vistas"].append(c)
            que, v = escoger(tabla, o["plazo"], c)
            if que == "sacar" or (que == "correr" and llego) or (que != "dejar" and not motivo):
                o.setdefault("opciones", []).append({"hora": hora, "precio": precio, "que": que, "por": porque(que, v)})
                if que == "sacar":
                    motivo = f"PROBABLE escogió sacarla: {porque(que, v)}"
                else:
                    normal = float(np.log(_plan(o)["objetivo"] / o["precio"])) / mk.OBJETIVO
                    o["objetivo"], o["freno"] = cambiar(que, precio, normal, o["objetivo"], o["freno"])
                    motivo = None
    if motivo:
        o |= {"vender": motivo, "precio_vela": precio, "spy_sale": spy}
    return motivo


def marcador(ops: list[dict]) -> dict:
    """Las que ya terminaron de las dos formas. Positivo: escoger dejó más que el plan.
    Vela contra vela: así el llenado no carga solo a un lado y, si no se apartó del plan, da 0."""
    x = [o for o in ops if o.get("maneja") == "opciones" and o.get("cerrada") and not o.get("anulada") and o.get("segun_plan") and o.get("precio_vela")]
    mas = [1e4 * float(np.log(o["precio_vela"] / o["segun_plan"]["precio"]) - (np.log(o["spy_sale"] / o["segun_plan"]["spy"])
           if o.get("spy_sale") and o["segun_plan"].get("spy") else 0.0)) for o in x]
    return {"casos": len(x), "cambio": sum(bool(o.get("opciones")) for o in x), "contra_plan": round(float(np.mean(mas)), 1) if x else None}


def contar(ops: list[dict]) -> list[str]:
    mias = [o for o in ops if o.get("maneja") == "opciones" and not o.get("anulada")]
    if not mias:
        return []
    abiertas, m = [o for o in mias if not o.get("cerrada")], marcador(mias)
    L = [(f"En una de cada tres operaciones nuevas de bolsa decido yo de verdad, con dinero simulado: llevo {len(mias)} y {len(abiertas)} siguen abiertas. "
         "En cada revisión comparo dejarla, sacarla, cuidarla o dejarla correr, y solo dejo el plan si otra opción fue claramente mejor.")]
    ult = sorted((x | {"s": o["simbolo"]} for o in mias for x in o.get("opciones", [])), key=lambda x: x["hora"])[-3:]
    L += [f"{x['s']}: escogí {DICE[x['que']]}, porque {x['por']}." for x in reversed(ult)]
    if not ult:
        L.append("Hasta hoy siempre seguí el plan: con lo que aprendí de la historia, ninguna otra opción era claramente mejor.")
    if not m["casos"]:
        return [*L, "Todavía no hay ninguna terminada de las dos formas para comparar."]
    return [*L, (f"En {m['casos']} {'operación terminada' if m['casos'] == 1 else 'operaciones terminadas'} de las dos formas, escoger dejó "
            f"{abs(m['contra_plan']):.1f} pb {'más' if m['contra_plan'] >= 0 else 'menos'} que el plan por operación; me aparté en {m['cambio']}.")]
