"""En qué momento está cada operación abierta: junta el tiempo gastado, el camino recorrido y la fuerza del gráfico. Funciones puras.

Rivera, 31-dic-2026: «necesito saber si probable concoce el factor tiempo y cuando retirarse respesto a las perdidas o objetivos a corto
plazo», «que sepa diferencias y saber lo del criterio con el factor tiempo y todo ello».

Describe y explica; no decide. LAB-TT2, LAB-CR1 y LAB-CR2 mostraron que salir antes del plan por el tiempo o por dudas no deja más. Los
cortes están fijados de antemano y no se mueven al ver resultados. Lo que suele pasar en cada momento se aprende en `herramientas/casos.py`."""

from __future__ import annotations

import numpy as np

MOMENTOS = {
    "en camino": "todavía tiene tiempo y no hay nada raro",
    "demorada pero sana": "ya gastó el tiempo en que suelen llegar, pero el gráfico la sigue empujando",
    "estancada": "ya gastó el tiempo en que suelen llegar, avanzó poco y el gráfico no la empuja",
    "llegando": "está cerca de su objetivo y le queda tiempo",
    "llegando justo": "está cerca de su objetivo, pero le queda poco plazo",
    "sin tiempo": "se le acaba el plazo y está lejos de su objetivo",
    "en contra pero viva": "va perdiendo, pero el gráfico todavía le da la razón",
    "fallando": "va perdiendo y el gráfico ya casi no la apoya",
    "por retirarse": "está más cerca de su freno que de su entrada",
}
CERCA, TARDE, FINAL, FRENO = 2 / 3, 0.4, 2 / 3, -0.5  # camino al objetivo / parte del plazo en que suelen llegar / poco plazo / camino al freno
DEBIL, SANA = 2, 4  # señales a favor, de seis
CLARO = 3.0  # errores estándar para decir que quedarse o salir dejó más
ORDEN = ("por retirarse", "fallando", "sin tiempo", "llegando justo", "llegando", "estancada", "demorada pero sana", "en contra pero viva", "en camino")


def camino(precio, entrada: float, objetivo: float, freno: float):
    """De 0 a 1 hacia el objetivo; de 0 a -1 hacia el freno."""
    a = np.log(np.asarray(precio, float) / entrada)
    return np.where(a >= 0, a / np.log(objetivo / entrada), -a / np.log(freno / entrada))


def paso(o: dict, precio: float, velas: int) -> str | None:
    """Qué límite de su plan ya cruzó, con el precio sin redondear."""
    return "su objetivo" if precio >= o["objetivo"] else "su freno" if precio <= o["freno"] else "su plazo" if velas >= o["vence"] else None


def momento(camino: float, fuerza: int, gastado: float) -> str:
    if camino >= CERCA:
        return "llegando justo" if gastado >= FINAL else "llegando"
    if camino <= FRENO:
        return "por retirarse"
    if gastado >= FINAL:
        return "sin tiempo"
    if camino < 0:
        return "fallando" if fuerza <= DEBIL else "en contra pero viva"
    if gastado >= TARDE:
        return "demorada pero sana" if fuerza >= SANA else "estancada"
    return "en camino"


def tiempo(velas: float, cripto: bool) -> str:
    dia, cola = (48, "") if cripto else (13, " de mercado")
    if velas >= dia:
        d = round(velas / dia)
        return f"{d} día{'s' if d > 1 else ''}{cola}"
    h, media = divmod(round(velas), 2)
    if not h:
        return f"media hora{cola}"
    return f"{h} hora{'s' if h > 1 else ''}{' y media' if media else ''}{cola}"


def explicar(que: str, plazo: str, tabla: dict, cripto: bool) -> str:
    """Qué momento es, qué suele pasar desde ahí y por qué se queda."""
    t = f"{que}: {MOMENTOS[que]}."
    plan = "Me quedo con mi plan: salgo si llega al objetivo, toca el freno, se rompe el gráfico o se acaba el plazo."
    x = tabla.get(f"{que}|{plazo}")
    if cripto:
        return f"{t} En coins todavía no medí qué suele pasar desde ahí. {plan}"
    if not x or not x["confirma"]:
        return f"{t} No tengo una medida confiable de qué suele pasar desde ahí. {plan}"
    p = {k: round(100 * v) for k, v in x["p"].items()}
    t += (f" De cada 100 que estuvieron así, {p['objetivo']} llegaron a su objetivo, {p['freno']} tocaron su freno y "
          f"{100 - p['objetivo'] - p['freno']} salieron por el gráfico o el plazo; la mitad terminó en {tiempo(x['quedan'], False)} o menos.")
    if x["t"] <= -CLARO:
        return f"{t} Ojo: quedarse dejó {abs(x['pb']):.0f} pb menos que salir ahí. Sigo mi plan, pero esto hay que examinarlo."
    if x["t"] >= CLARO:
        return f"{t} Por eso me quedo: aguantar dejó {x['pb']:.0f} pb más que salir ahí."
    return f"{t} Quedarse o salir ahí dio casi lo mismo, así que me quedo con mi plan y no adelanto la salida."


def contar(ops: list[dict], tabla: dict, k: int = 3) -> list[str]:
    """En simple, para el chat y el informe: cuántas hay en cada momento y las que más atención piden."""
    if not ops:
        return []
    n = {q: sum(o["momento"] == q for o in ops) for q in ORDEN}
    L = [f"Sé cuánto tiempo lleva cada operación y cuánto le queda. De {len(ops)} abiertas: " + ", ".join(f"{q} {v}" for q, v in n.items() if v) + "."]
    ya = [(o, o["paso"]) for o in ops if o.get("paso")]
    if ya:
        L.append("Les toca salir en la próxima revisión con su mercado abierto: " + "; ".join(f"{o['simbolo']} ya pasó {que}" for o, que in ya) + ".")
    ops = [o for o in ops if not o.get("paso")]
    vistas = set()
    for o in sorted(ops, key=lambda o: (ORDEN.index(o["momento"]), o["camino"])):
        if len(vistas) == k:
            break
        if (o["momento"], o["plazo"]) in vistas:
            continue  # un ejemplo de cada momento basta
        vistas.add((o["momento"], o["plazo"]))
        cripto = "/" in o["simbolo"]
        L.append(f"{o['simbolo']} ({o['lectura']} {o['plazo']}), {explicar(o['momento'], o['plazo'], tabla, cripto)} Lleva {tiempo(max(o['velas'], 1), cripto)} "
                 f"y le quedan como mucho {tiempo(max(o['vence'] - o['velas'], 1), cripto)}; su freno está a {o['al_freno_pct']:+.1f} % y su objetivo a {o['al_objetivo_pct']:+.1f} %.")
    return L
