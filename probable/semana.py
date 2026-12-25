"""Informe de la semana en una página: ¿el sistema está funcionando y está acertando?

Función pura sobre lo que la nube ya guarda (sin red): fiabilidad (revisiones por sesión y salidas tardías),
rangos a 2 h y a 1 día (cobertura frente al 90 % prometido), marcador de ENTRAR/ESPERAR a 2 h, la liga de
dirección y la cuenta paper frente a los controles. Mira las últimas `n` fechas con datos."""

from __future__ import annotations

from datetime import datetime

PROMESA = 0.90  # cobertura prometida del rango 5–95 %


def _cobertura(pronos: list[dict], fechas: set[str]) -> tuple[int, float | None]:
    g = [p for p in pronos if p.get("fecha") in fechas and "resultado" in p and "excluido" not in p
         and "bloqueado_desde" not in p]
    return len(g), (sum(p["resultado"]["dentro"] for p in g) / len(g) if g else None)


def _juicio_cobertura(n: int, c: float | None) -> str:
    if c is None:
        return "sin pronósticos calificados"
    if n < 40:
        return f"{100 * c:.0f} % en {n} (muestra chica: aún no dice mucho)"
    estado = ("demasiado estrecho" if c < PROMESA - 0.03 else
              "más ancho de lo necesario" if c > PROMESA + 0.03 else "cumple")
    return f"{100 * c:.0f} % en {n} ({estado} frente al {100 * PROMESA:.0f} % prometido)"


def redactar(ahora: datetime, sesiones: list[str], latidos: dict[str, list[str]], esperadas,
             ops_horas: list[dict], tardia, diario_2h: list[dict], diario_1d: list[dict], libros: dict, liga: dict,
             n: int = 5) -> str:
    """`sesiones`: fechas de sesión NYSE ya terminadas o en curso (ISO), en orden. `esperadas(fecha)`: revisiones que
    tocaban ese día (menos en los cierres de las 13:00)."""
    fechas = sesiones[-n:]
    f = set(fechas)
    lineas = [f"# La semana en una página ({fechas[0] if fechas else '—'} a {fechas[-1] if fechas else '—'})", "",
              f"Generado por `herramientas/informe_semanal.py` el {ahora:%Y-%m-%d %H:%M} UTC. Todo es simulación.", "",
              "## 1. ¿Funcionó? (fiabilidad)", ""]
    medidas = [d for d in fechas if latidos and d >= min(latidos)]  # antes del primer registro no se sabe
    if medidas:
        malas = [d for d in medidas if len(set(latidos.get(d, []))) < esperadas(d) - 3]
        lineas.append("- Revisiones de horas por sesión: " + ", ".join(
            f"{d}: {len(set(latidos.get(d, [])))}/{esperadas(d)}" for d in medidas) + ".")
        lineas.append(f"- Sesiones con el despertador fallando: {len(malas)}." if malas else "- El despertador funcionó todas las sesiones.")
    else:
        lineas.append("- Aún no hay registro de revisiones (empieza con la primera sesión tras el 13-dic).")
    semana = [o for o in ops_horas if o.get("fecha") in f]
    tard = [o for o in semana if tardia(o)]
    lineas += [f"- Operaciones de horas: {len(semana)}; con salida tardía (no cuentan): {len(tard)}.", "",
               "## 2. ¿Acierta el riesgo? (rangos 5–95 %)", ""]
    n2, c2 = _cobertura(diario_2h, f)
    d1 = [p for p in diario_1d if p.get("h") == 1]
    n1, c1 = _cobertura(d1, f)
    lineas += [f"- A 2 horas: {_juicio_cobertura(n2, c2)}.",
               f"- A 1 día: {_juicio_cobertura(n1, c1)}. Los activos se mueven juntos: un solo día malo cuenta muchas veces.", "",
               "## 3. ¿Acierta al decir entrar o esperar? (2 h)", ""]
    for nombre, entrar in (("ENTRAR", True), ("ESPERAR", False)):
        g = [p for p in diario_2h if p.get("fecha") in f and "resultado" in p and "excluido" not in p
             and "bloqueado_desde" not in p and bool(p.get("entrar")) == entrar and p.get("costo") is not None]
        if not g:
            lineas.append(f"- {nombre}: ningún caso.")
            continue
        cubre = sum(p["resultado"]["r"] > p["costo"] for p in g) / len(g)
        acierto = cubre if entrar else 1 - cubre
        lineas.append(f"- {nombre}: {len(g)} casos, acierto {100 * acierto:.0f} %.")
    lineas += ["", "## 4. ¿Hay dirección? (liga LAB-42)", ""]
    cand = [k for k, v in liga.items() if v.get("candidato")]
    con = {k: v for k, v in liga.items() if v.get("apuestas")}
    if not con:
        lineas.append("- Sin apuestas calificadas todavía.")
    for k, v in con.items():
        lineas.append(f"- {k}: {v['apuestas']} apuestas, {v.get('acierto_%', 0):.0f} % de acierto, "
                      f"{v.get('sobre_deriva_pb', 0):+.1f} pb sobre «siempre sube».")
    lineas.append(f"- Candidatos a revisión: {', '.join(cand)}." if cand else "- Ningún candidato: no se apuesta a la dirección.")
    lineas += ["", "## 5. Cuenta paper frente a los controles", ""]
    def cambio(lb):
        h = [x for x in lb.get("historia", []) if x[0] in f]
        prev = [x for x in lb.get("historia", []) if fechas and x[0] < fechas[0]]
        base = prev[-1][1] if prev else (h[0][1] if h else None)
        return (h[-1][1] / base - 1) if h and base else None
    ref_h = [x[0] for x in libros.get("mantener_spy", {}).get("historia", [])]
    previos = [d for d in ref_h if fechas and d < fechas[0]]
    if previos:
        antes = [d for d in sesiones if previos[-1] < d < fechas[0]]
        lineas += [f"Cambio desde el cierre del {previos[-1]}" + (
            f" (los libros no se actualizaron el {', '.join(antes)}: incluye también {'esa sesión' if len(antes) == 1 else 'esas sesiones'})."
            if antes else "."), ""]
    filas = sorted(((k, cambio(v)) for k, v in libros.items()), key=lambda x: 9 if x[1] is None else -x[1])
    ref = {k: c for k, c in filas}
    for k, c in filas:
        if c is None:
            continue
        marca = " (control)" if k in ("mantener_spy", "aleatorio", "azar_1d") else ""
        lineas.append(f"- {k}{marca}: {100 * c:+.2f} %")
    if ref.get("agente") is not None and ref.get("aleatorio") is not None:
        verbo = "superó" if ref["agente"] > ref["aleatorio"] else "no superó"
        lineas += ["", (f"El agente {verbo} al azar esta semana ({100 * (ref['agente'] - ref['aleatorio']):+.2f} pp). "
                        "Una semana es ruido: importa la tendencia de muchas.")]
    return "\n".join(lineas) + "\n"
