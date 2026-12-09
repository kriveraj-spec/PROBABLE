"""Informe diario del agente en lenguaje simple: qué ve, qué haría y por qué, cuánto arriesgar,
cómo van sus cuentas y qué aprendió de sus errores. Función pura: recibe los datos ya leídos."""

from __future__ import annotations

from probable import bitacora, confianza


def _pct(x: float, signo: bool = False) -> str:
    return f"{100 * x:+.1f} %" if signo else f"{100 * x:.0f} %"


VIX_ALTO = 25.0  # umbral fijo a priori: por encima de 25 el VIX se considera tensión (no ajustado a datos)


def revisar_coherencia(hoy: list[dict], riesgo: dict | None) -> str | None:
    """Compara la visión a 5 días (VIX del SPY) con la de 1 mes (simulador) y explica qué manda si se contradicen."""
    spy = next((p for p in hoy if p["activo"] == "SPY"), None)
    if spy is None or riesgo is None:
        return None
    corto = spy["vix"] >= VIX_ALTO
    mensual = riesgo["decision"].startswith("riesgo elevado")
    if corto and not mensual:
        return (f"el VIX ({spy['vix']:.1f}) ya anticipa tensión, pero la volatilidad del último mes aún no. El riesgo está "
                "subiendo rápido; manda el tamaño diario, que es el más prudente.")
    if mensual and not corto:
        return (f"el mes pasado fue agitado, pero el VIX ({spy['vix']:.1f}) ya se calmó. No amplío el tamaño hasta que "
                "la calma se vea también en el mes.")
    return "las visiones a 5 días y a 1 mes coinciden."


def redactar(diario: list[dict], decisiones: list[dict], cuentas: dict[str, dict] | None = None,
             esperados: list[str] | None = None, vol_propia: set[str] | frozenset[str] = frozenset()) -> str:
    """`esperados`: mercados que debería cubrir; los que hoy no tienen pronóstico se nombran como pendientes.
    `vol_propia`: mercados escalados con su propia volatilidad (no con el VIX)."""
    fechas = sorted({p["fecha"] for p in diario})
    hoy = [p for p in diario if fechas and p["fecha"] == fechas[-1] and p.get("h", 5) == 5]
    manana = [p for p in diario if fechas and p["fecha"] == fechas[-1] and p.get("h", 5) < 5]
    por_asunto = {d["asunto"]: d for d in decisiones}
    riesgo = por_asunto.get("Riesgo del mercado de EE. UU. el próximo mes")
    operar = por_asunto.get("¿Operar alguna señal propia (en simulación)?")
    t = [f"# Informe del agente · {fechas[-1] if fechas else 'sin datos en vivo aún'}", ""]

    t += ["## Qué veo", ""]
    if hoy:
        for p in sorted(hoy, key=lambda q: q["activo"]):
            escala = "volatilidad propia" if p["activo"] in vol_propia else "VIX"
            t.append(f"- **{p['activo']}** (cierre {p['cierre']:.2f}, {escala} {p['vix']:.1f}): en 5 sesiones lo razonable va de "
                     f"{_pct(p['p05'], True)} a {_pct(p['p95'], True)}; riesgo de caer más de 3 %: {_pct(p['p_caida'])}.")
    else:
        t.append("- Aún no tengo cierres posteriores al 2026-12-09; el pronóstico diario empieza con el primero.")
    faltan = sorted(set(esperados or []) - {p["activo"] for p in hoy})
    if hoy and faltan:
        t.append(f"- Aún sin pronóstico: {', '.join(faltan)} (necesitan 20 sesiones en vivo para medir su propia volatilidad"
                 " o les falta el cierre de hoy).")
    if riesgo:
        t.append(f"- Riesgo mensual: {riesgo['decision']}. {riesgo['razones'][0]}")
    coherencia = revisar_coherencia(hoy, riesgo)
    if coherencia:
        t.append(f"- Coherencia entre horizontes: {coherencia}")
    t.append("")

    if manana:
        t += ["## Corto plazo (1 y 2 sesiones)", ""]
        for p in sorted(manana, key=lambda q: (q["h"], q["activo"])):
            nivel, _ = confianza.evaluar(p, diario)
            t.append(f"- **{p['activo']} a {p['h']} sesión(es)**: lo razonable va de {_pct(p['p05'], True)} a {_pct(p['p95'], True)}; "
                     f"como máximo {_pct(p['tamano'])} de la cuenta para que el escenario malo no cueste más de "
                     f"{_pct(-0.02 * (p['h'] / 5) ** 0.5, True)}. Confianza {nivel}.")
        t.append("- A tan corto plazo el costo de entrar y salir pesa más: las cuentas a 1 y 2 días solo rebalancea si el tamaño "
                 "cambia más de 10 puntos, y su costo se reporta aparte.")
        t.append("")

    t += ["## Qué haría y por qué", ""]
    if operar:
        t.append(f"- {operar['decision'].capitalize()}. {' '.join(operar['razones'][:2])}")
    t.append("- No tengo ninguna señal de dirección validada: nada predijo subir o bajar mejor que la tendencia "
             "histórica (lecciones 20 y 21). Por eso no recomiendo entrar ni salir por dirección.")
    t.append("- Donde sí tengo ventaja demostrada es en el riesgo, así que decido el **tamaño**.")
    t.append("")

    t += ["## Cuánto arriesgar", ""]
    if hoy:
        for p in sorted(hoy, key=lambda q: q["activo"]):
            nivel, razones = confianza.evaluar(p, diario)
            t.append(f"- {p['activo']}: como máximo {_pct(p['tamano'])} de la cuenta, para que una semana mala "
                     f"(escenario del 5 %) no cueste más de 2 %. Confianza **{nivel}**"
                     + (f": {'; '.join(razones)}." if razones else "."))
    else:
        t.append("- Sin pronóstico vivo todavía.")
    t.append("")

    if cuentas:
        t += ["## Cómo van mis cuentas simuladas", ""]
        for nombre, r in cuentas.items():
            t.append(f"- {nombre}: {r['valor_final']:.0f} USD ({_pct(r['rendimiento'], True)}), "
                     f"peor caída {_pct(r['caida_maxima'], True)}, en {r['sesiones']} sesiones.")
        t.append("")

    t += ["## Qué aprendí de mis errores", ""]
    calificados = [p for p in diario if "resultado" in p]
    if calificados:
        fuera = [p for p in calificados if not p["resultado"]["dentro"]]
        cob = 1 - len(fuera) / len(calificados)
        t.append(f"- De {len(calificados)} pronósticos ya calificados, {_pct(cob)} cayeron dentro del rango (objetivo ≈ 90 %).")
        for p in fuera[-5:]:
            r = p["resultado"]["r"]
            lado = "más abajo" if r < p["p05"] else "más arriba"
            t.append(f"- Sorpresa: {p['activo']} del {p['fecha']} terminó en {_pct(r, True)}, {lado} de lo que esperaba.")
        for nivel, x in bitacora.lecciones(diario).items():
            t.append(f"- Decisiones con confianza {nivel}: {x['decisiones']}, rango acertado {_pct(x['rango_acertado'])}, "
                     f"semanas que rompieron la promesa de perder como máximo 2 %: {_pct(x['promesas_rotas'])}.")
        ajustes = {p["activo"]: p.get("ajuste", 1.0) for p in hoy}
        corregidos = {a: k for a, k in ajustes.items() if k != 1.0}
        t.append(f"- Escala corregida con mis errores: {corregidos}." if corregidos else
                 "- Aún no corrijo la escala: necesito 40 calificaciones por mercado.")
    else:
        t.append("- Todavía no hay pronósticos maduros para calificar (tardan 5 sesiones).")
    t.append("")
    return "\n".join(t)
