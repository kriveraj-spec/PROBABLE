"""Freno por colas: el agente aprende de sus peores errores.

Si las caídas por debajo del límite del 5 % (p05) ocurren en vivo más seguido de lo prometido,
el tamaño se reduce en proporción, para que «una semana mala» siga costando lo que se prometió.

Reglas fijadas a priori (9 dic 2026), sin ajustarlas a datos:
- Previa Beta(1, 19): la tasa prometida es 5 %.
- Los pronósticos a h sesiones se solapan; cada calificación pesa 1/h (muestra efectiva).
- Solo frena si P(tasa > 5 %) > 0,90. Entonces el factor es 0,05 / media posterior (mín. 0,5).
- Nunca agranda el tamaño: si los errores son menos de lo prometido, el factor es 1.
"""

from scipy.stats import beta

PROMESA, PREVIA_A, PREVIA_B, CONFIANZA, PISO = 0.05, 1.0, 19.0, 0.90, 0.5


def estado(calificados: list[dict]) -> dict:
    """Tasa de rupturas de la cola izquierda en pronósticos ya calificados (dicts con p05, h y resultado.r)."""
    n = sum(1 / p["h"] for p in calificados)
    b = sum(1 / p["h"] for p in calificados if p["resultado"]["r"] < p["p05"])
    a, c = PREVIA_A + b, PREVIA_B + n - b
    media = a / (a + c)
    prob_peor = float(beta.sf(PROMESA, a, c))
    factor = max(PISO, PROMESA / media) if prob_peor > CONFIANZA else 1.0
    return {"efectivos": n, "rupturas": b, "tasa": media, "prob_peor": prob_peor, "factor": min(1.0, factor)}
