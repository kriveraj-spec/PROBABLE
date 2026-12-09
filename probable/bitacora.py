"""Bitácora de decisiones: qué decidió el agente, con qué confianza, y qué pasó después.

Cada pronóstico diario ya guarda el tamaño decidido, el freno, la escala aprendida y la confianza
del momento. Al vencer, se califica también la **decisión**: cuánto habría perdido o ganado la cuenta
con ese tamaño y si cumplió la promesa de no perder más de 2 % en la semana. Así el agente juzga sus
propias etiquetas de confianza: si las de confianza «alta» fallan tanto como las de «baja», no informan."""

from probable import confianza

PROMESA = -0.02  # pérdida máxima prometida por posición en una semana mala


def anotar(p: dict, diario: list[dict]) -> dict:
    """Guarda en el pronóstico la confianza con la que se decidió (solo con lo que se sabía ese día)."""
    nivel, razones = confianza.evaluar(p, diario)
    p["decision"] = {"tamano": p["tamano"], "confianza": nivel, "razones": razones}
    return p


def calificar(p: dict) -> dict:
    """Califica la decisión de un pronóstico ya vencido."""
    d = p["decision"]
    efecto = d["tamano"] * p["resultado"]["r"]
    d["efecto_cuenta"] = efecto
    d["promesa_cumplida"] = efecto >= PROMESA
    return p


def lecciones(diario: list[dict]) -> dict[str, dict]:
    """Por nivel de confianza: decisiones vencidas, rango acertado y promesas rotas."""
    salida = {}
    for nivel in confianza.NIVELES:
        g = [p for p in diario if "resultado" in p and p.get("decision", {}).get("confianza") == nivel]
        if g:
            salida[nivel] = {"decisiones": len(g),
                             "rango_acertado": sum(p["resultado"]["dentro"] for p in g) / len(g),
                             "promesas_rotas": sum(not p["decision"]["promesa_cumplida"] for p in g) / len(g)}
    return salida
