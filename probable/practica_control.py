"""Controles de aprendizaje y evaluación prospectiva de LAB-PR1."""

from collections import defaultdict
from math import isfinite

from probable import practica as pr


def validar(filas):
    """Una predicción por activo y turno. Rechazar corrupción antes de tocar la memoria."""
    vistos = set()
    for fila in filas:
        clave = fila["fecha"], fila["hora"], fila["activo"]
        if clave in vistos or fila["hora"] not in pr.MOMENTOS.values():
            raise ValueError(f"Predicción duplicada o con hora desconocida: {clave}")
        vistos.add(clave)
        if "base_gana" in fila and (
            set(fila["base_gana"]) != set(pr.PLAZOS)
            or any(v not in (-1, 1) for v in fila["base_gana"].values())
        ):
            raise ValueError(f"Referencia inválida: {clave}")
        if not isfinite(fila["precio"]) or fila["precio"] <= 0:
            raise ValueError(f"Precio inválido: {clave}")
        if len(fila["p"]) != len(pr.PLAZOS) or any(
            len(par) != 2 or any(not 0 <= p <= 1 for p in par) for par in fila["p"]
        ):
            raise ValueError(f"Probabilidades inválidas: {clave}")
        if len(fila["x"]) != len(pr.RASGOS) or not all(map(isfinite, fila["x"])):
            raise ValueError(f"Rasgos inválidos: {clave}")
        for plazo, par in fila["real"].items():
            if plazo not in pr.PLAZOS or len(par) != 2 or any(y not in (-1, 1, None) for y in par):
                raise ValueError(f"Resultado inválido: {clave}")


def referencia(filas, hoy):
    """La mayoría se fija al emitir. Usar solo resultados ya disponibles y de días previos."""
    saldo = dict.fromkeys(pr.PLAZOS, 0)
    for r in filas:
        if r["fecha"] >= hoy:
            continue
        for plazo, (_, y) in r["real"].items():
            # Las filas antiguas carecen de fecha de vencimiento verificable.
            vence = r.get("vencimiento", {}).get(plazo)
            if vence and r["fecha"] <= vence < hoy and y is not None:
                saldo[plazo] += y
    return {p: 1 if n >= 0 else -1 for p, n in saldo.items()}


def diagnostico(filas):
    """Brier y acierto con un voto por día de emisión. Solo cohortes completas con referencia."""
    grupos = defaultdict(list)
    for r in filas:
        grupos[r["fecha"]].append(r)
    salida = {}
    for i, plazo in enumerate(pr.PLAZOS):
        for q, pregunta in enumerate(pr.PREGUNTAS):
            dias = []
            for tanda in grupos.values():
                if any("base_gana" not in r or plazo not in r["real"] for r in tanda):
                    continue
                pares = [
                    (r["p"][i][q], r["real"][plazo][q], r["base_gana"][plazo] if q else 1)
                    for r in tanda
                    if r["real"][plazo][q] is not None
                ]
                if not pares:
                    continue
                n = len(pares)
                brier = sum((p - (y > 0)) ** 2 for p, y, _ in pares) / n
                # Al igual que en medir(), un empate del modelo no recibe acierto.
                acierto = sum((p > 0.5) - (p < 0.5) == y for p, y, _ in pares) / n
                base = sum(fija == y for _, y, fija in pares) / n
                dias.append((brier, acierto, base))
            if dias:
                salida[pregunta, plazo] = (
                    len(dias),
                    *(sum(col) / len(dias) for col in zip(*dias, strict=True)),
                )
    return salida


def tabla(filas):
    cabecera = [
        "## Comparación fijada al emitir",
        "",
        ("Cada sesión de emisión pesa igual. Solo se incluyen días con todas sus tandas "
        "calificadas para ese plazo y con referencia registrada. Se excluyen resultados "
        "ausentes y empates de precio. La referencia dice que sube o usa la mayoría "
        "anterior frente al grupo (sí en empate). Brier menor es mejor. Dar siempre "
        "50 % obtiene 0,25. Un pronóstico de 50 % no suma acierto."),
        "",
        "| pregunta | plazo | sesiones | acierto | referencia | diferencia (pp) | Brier |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    valores = diagnostico(filas)
    if not valores:
        return [
            "## Comparación fijada al emitir",
            "",
            "Aún no hay sesiones completas con referencia registrada.",
            "",
        ]
    return (
        cabecera
        + [
            f"| {q} | {p} | {n} | {ok:.2%} | {base:.2%} | {100 * (ok - base):+.2f} | {brier:.5f} |"
            for (q, p), (n, brier, ok, base) in valores.items()
        ]
        + [""]
    )
