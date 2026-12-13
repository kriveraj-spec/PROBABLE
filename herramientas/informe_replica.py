"""Formato del informe de réplica, sin dependencias de entrenamiento."""

import json


def texto(informe):
    activos = ", ".join(sorted(informe["barras"]))
    faltan = ", ".join(informe["faltan"]) or "ninguno"
    lineas = [
        "# Réplica de carteras de dos horas",
        "",
        f"Activos incluidos en la simulación — {activos}.",
        f"Activos pendientes — {faltan}.",
        f"Evaluación de 2018 a 2021 sobre {informe['sesiones']} sesiones. Una posición simultánea.",
        "Los promedios incluyen el efectivo. Los importes se expresan en puntos básicos sobre nominal fijo.",
        "",
        "| Cartera | Operaciones | Meses activos | Neto/sesión | Costo doble/sesión | Sin mejor mes/sesión | Caída máxima |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in informe["carteras"]:
        lineas.append(
            f"| {r['modelo']} | {r['operaciones']} | {r['meses_activos']} | {r['neto_pb']:.4f} | "
            f"{r['doble_pb']:.4f} | {r['sin_mejor_mes_pb']:.4f} | {r['caida_maxima_pb']:.4f} |"
        )
    if informe.get("excluidos_por_cobertura"):
        lineas.extend(
            ["", "Réplica parcial. Faltan barras regulares en estos activos.", ""]
        )
        for simbolo, detalle in sorted(informe["excluidos_por_cobertura"].items()):
            lineas.append(
                f"- {simbolo} con {detalle['velas_ausentes']} velas ausentes "
                f"en {detalle['sesiones_afectadas']} sesiones."
            )
    t = informe["transferencia"]
    lineas.append("")
    if t is None:
        lineas.append(
            "Con un solo activo queda pendiente medir el efecto de compartir experiencias."
        )
    else:
        bajo, alto = t["ic95_pb"]
        lineas.append(
            f"Memoria compartida menos individual por sesión, {t['delta_pb']:+.4f} pb "
            f"(intervalo descriptivo del 95 % de {bajo:+.4f} a {alto:+.4f})."
        )
    motivos = informe["motivos_selector"]
    lineas.append(
        f"El selector asignó una estrategia en {motivos.get('puntuacion_positiva', 0)} sesiones. "
        f"Hubo {motivos.get('calentamiento', 0)} de calentamiento, "
        f"{motivos.get('pocas_sesiones_activas', 0)} con actividad insuficiente y "
        f"{motivos.get('sin_ventaja_reciente', 0)} sin ventaja reciente."
    )
    pausas = informe["esperas"]
    lineas.extend(
        [
            "",
            "## Revisión posterior de las esperas",
            "",
            (
                f"En {pausas['total']} jornadas de espera después del calentamiento, los resultados "
                "netos de las demás estrategias se distribuyeron así."
            ),
            "",
            f"- Solo pérdidas o efectivo, con alguna pérdida en {pausas['solo_perdidas']} jornadas.",
            f"- Solo ganancias o efectivo, con alguna ganancia en {pausas['solo_ganancias']} jornadas.",
            f"- Ganancias y pérdidas simultáneas en {pausas['mixtas']} jornadas.",
            f"- Ninguna variación en {pausas['sin_cambio']} jornadas.",
            "",
            (
                "Estas cifras describen alternativas conocidas al cierre. Contar una oportunidad "
                "omitida no implica que se pudiera anticipar la dirección."
            ),
        ]
    )
    lineas.extend(
        [
            "",
            "Las variantes con sufijo `_base` mantienen las dos horas y omiten el filtro de autocrítica.",
            "El selector permanece en efectivo durante las primeras 126 sesiones de evaluación.",
            "El archivo JSON adjunto permite cotejar las huellas, versiones y resultados de la réplica.",
            "",
        ]
    )
    return "\n".join(lineas)


def serializar(informe):
    return (
        json.dumps(
            informe, allow_nan=False, ensure_ascii=False, indent=2, sort_keys=True
        )
        + "\n"
    )
