"""Cuánta confianza merece cada pronóstico, y por qué (reglas fijas, sin ajustar a datos).

Combina lo que se sabe de la validación histórica de cada mercado con su historial en vivo:
cuántos pronósticos ya se calificaron, si su rango acierta lo prometido, si el freno por colas
está actuando y si la escala tuvo que corregirse mucho."""

NIVELES = ("baja", "media", "alta")
MIN_VIVO = 20  # calificaciones en vivo para opinar sobre un mercado
DEBILIDADES = {  # de coordinacion/contexto/pronostico_validacion.md (2010–2024)
    "QQQ": "en la historia su riesgo de caída se exageró ≈ 2 veces",
    "XLK": "en la historia su rango acertó ≈ 86 %, algo estrecho",
    "XLV": "en la historia su rango acertó ≈ 86 %, algo estrecho",
    "TLT": "su escala (volatilidad propia) se eligió viendo 2010–2024",
    "GLD": "su escala (volatilidad propia) se eligió viendo 2010–2024",
}


def evaluar(p: dict, diario: list[dict]) -> tuple[str, list[str]]:
    """Nivel de confianza ('alta', 'media', 'baja') y razones para el pronóstico p, con el diario completo."""
    nivel, razones = 2, []

    def bajar(a: int, razon: str) -> None:
        nonlocal nivel
        nivel = min(nivel, a)
        razones.append(razon)

    vivos = [q for q in diario if q["activo"] == p["activo"] and q.get("h") == p.get("h") and "resultado" in q]
    if len(vivos) < MIN_VIVO:
        bajar(1, (f"solo {len(vivos)} pronósticos calificados en vivo" if vivos else "aún ningún pronóstico calificado en vivo")
             + f" (hacen falta {MIN_VIVO})")
    else:
        cob = sum(q["resultado"]["dentro"] for q in vivos) / len(vivos)
        if not 0.80 <= cob <= 0.97:
            bajar(0, f"en vivo su rango acierta {100 * cob:.0f} % (prometido 90 %)")
    if p.get("freno", 1.0) < 1.0:
        bajar(0, "el freno por colas está actuando: los peores errores superan lo prometido")
    if not 0.9 <= p.get("ajuste", 1.0) <= 1.1:
        bajar(1, f"tuvo que corregir su escala ×{p['ajuste']:.2f} por sus errores en vivo")
    if p["activo"] in DEBILIDADES:
        bajar(1, DEBILIDADES[p["activo"]])
    return NIVELES[nivel], razones
