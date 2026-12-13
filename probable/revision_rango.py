"""Autocrítica descriptiva de F1 con las probabilidades originales de apertura.

El llamador aporta la historia completa de un activo y una versión desde el inicio
del diario. Solo incluye sesiones cerradas y disponibles antes de la consulta.
La revisión no modifica pronósticos, aprende parámetros ni decide entradas.
"""

from datetime import date
from math import fsum, isfinite

BLOQUE = 20
CONTROLES = ("nominal", "acumulada")
MODELOS = ("reciente", *CONTROLES)


def _observar(fila, anterior):
    requeridos = {"dia", "reciente", "acumulada", "fallos", "ventanas"}
    if not isinstance(fila, dict) or not requeridos.issubset(fila):
        raise ValueError("Se requiere una sesión cerrada con ambos pronósticos")
    dia = fila["dia"]
    if not isinstance(dia, str) or date.fromisoformat(dia).isoformat() != dia or dia <= anterior:
        raise ValueError("Se requiere una fecha ISO por sesión en orden estricto")
    n, k = fila["ventanas"], fila["fallos"]
    if type(n) is not int or n not in (6, 18) or type(k) is not int or not 0 <= k <= n:
        raise ValueError("Se requieren conteos enteros de una sesión completa")
    p = {"nominal": 0.1, "reciente": fila["reciente"], "acumulada": fila["acumulada"]}
    if any(type(v) not in (int, float) or not 0 <= v <= 1 or not isfinite(v) for v in p.values()):
        raise ValueError("Probabilidad inválida")
    y = k / n
    # Promedio de los Brier de eventos individuales dentro de la sesión.
    brier = {m: y * (1 - v) ** 2 + (1 - y) * v**2 for m, v in p.items()}
    return {"dia": dia, "ventanas": n, "y": y, "p": p["reciente"], "brier": brier}


def _diferencias(filas, control):
    return [f["brier"]["reciente"] - f["brier"][control] for f in filas]


def _resumen(filas):
    n = len(filas)

    def media(valores):
        return fsum(valores) / n if n else None

    tasa = media(f["y"] for f in filas)
    estimada = media(f["p"] for f in filas)
    delta = {c: media(_diferencias(filas, c)) for c in CONTROLES}
    return {
        "sesiones": n,
        "ventanas": sum(f["ventanas"] for f in filas),
        "tasa_fallos": tasa,
        "probabilidad_media": estimada,
        "sesgo": estimada - tasa if n else None,
        "brier": {m: media(f["brier"][m] for f in filas) for m in MODELOS},
        "delta_brier": delta,
        "mejora_ambos": all(v < 0 for v in delta.values()) if n else None,
    }


def _sin_bloque(filas, mejora):
    """Omitir puntuaciones consecutivas sin reconstruir las predicciones posteriores."""
    n = len(filas)
    salida = {
        "sesiones_por_bloque": BLOQUE,
        "bloques": 0,
        "mejora_ambos": 0,
        "depende_de_un_tramo": None,
        "peor_delta": dict.fromkeys(CONTROLES),
        "primer_reves": None,
    }
    if n < 2 * BLOQUE:
        return salida
    diferencias = {c: _diferencias(filas, c) for c in CONTROLES}
    totales = {c: fsum(d) for c, d in diferencias.items()}
    for i in range(n - BLOQUE + 1):
        fin = i + BLOQUE
        delta = {c: (totales[c] - fsum(d[i:fin])) / (n - BLOQUE) for c, d in diferencias.items()}
        for c, v in delta.items():
            if i == 0 or v > salida["peor_delta"][c]:
                salida["peor_delta"][c] = v
        salida["bloques"] += 1
        if all(v < 0 for v in delta.values()):
            salida["mejora_ambos"] += 1
        elif mejora and salida["primer_reves"] is None:
            salida["primer_reves"] = {"desde": filas[i]["dia"], "hasta": filas[fin - 1]["dia"]}
    if mejora:
        salida["depende_de_un_tramo"] = salida["primer_reves"] is not None
    return salida


def revisar(historia):
    """Evaluar sesiones en orden con dia ISO, reciente, acumulada, fallos y ventanas.

    Cada sesión pesa un voto, incluso la corta. Sesgo positivo indica sobreestimación
    de fallos. Delta Brier negativo favorece a reciente frente al control indicado.
    Las primeras 20 sesiones cuentan en el total y se identifican como calentamiento.
    Grupos vacíos conservan sus conteos a cero y sus métricas en None.

    En sin_bloque, bloques cuenta todas las omisiones móviles de 20 sesiones al
    disponer de al menos 40. mejora_ambos cuenta cuántas dejan dos deltas negativos.
    peor_delta muestra el máximo por control. Solo si ya había mejora conjunta y
    pudo revisarse, depende_de_un_tramo indica si se pierde al omitir algún bloque.
    primer_reves delimita la primera omisión que la elimina, incluidos los empates.
    Las omisiones se solapan y no proporcionan evidencia independiente.
    """
    filas = []
    grupos = {"calentamiento": [], "cautela": [], "seguimiento": []}
    for i, sesion in enumerate(historia):
        fila = _observar(sesion, filas[-1]["dia"] if filas else "")
        estado = (
            "calentamiento" if i < BLOQUE else "cautela" if fila["p"] >= 0.15 else "seguimiento"
        )
        grupos[estado].append(fila)
        filas.append(fila)
    total = _resumen(filas)
    return {
        **total,
        "por_estado": {k: _resumen(g) for k, g in grupos.items()},
        "sin_bloque": _sin_bloque(filas, total["mejora_ambos"]),
    }
