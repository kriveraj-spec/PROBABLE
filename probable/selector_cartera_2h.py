"""Selección antes de abrir, con resultados de carteras simuladas al cierre previo."""

import numpy as np
import pandas as pd

VENTANA = 126
MINIMO_ACTIVAS = 12


def seleccionar(netos, activas):
    """Las columnas siguen simulándose aunque el selector prefiera efectivo."""
    if (
        netos.empty
        or not netos.index.is_unique
        or not netos.index.is_monotonic_increasing
        or not netos.columns.is_unique
        or "efectivo" in netos
        or not netos.index.equals(activas.index)
        or not netos.columns.equals(activas.columns)
        or not np.isfinite(netos).all().all()
        or activas.isna().any().any()
        or not activas.isin([False, True]).all().all()
    ):
        raise ValueError(
            "Se requieren diarios finitos, ordenados y con el mismo calendario"
        )
    anteriores = netos.shift().rolling(VENTANA)
    cantidad = activas.shift().rolling(VENTANA).sum()
    # Reemplazar el mejor beneficio por cero conserva el denominador del período.
    prudente = anteriores.mean() - anteriores.max().clip(lower=0) / VENTANA
    puntajes = prudente - anteriores.std() / np.sqrt(VENTANA)
    elegible = puntajes.where(cantidad >= MINIMO_ACTIVAS)
    ranking = elegible.copy()
    ranking.insert(0, "efectivo", 0.0)
    eleccion = ranking.idxmax(axis=1)
    motivo = np.select(
        [
            np.arange(len(netos)) < VENTANA,
            elegible.isna().all(axis=1),
            eleccion.eq("efectivo"),
        ],
        ["calentamiento", "pocas_sesiones_activas", "sin_ventaja_reciente"],
        default="puntuacion_positiva",
    )
    diario = pd.DataFrame({"elegida": eleccion, "motivo": motivo}, index=netos.index)
    return diario.join(puntajes.add_prefix("puntaje_")).join(
        cantidad.add_prefix("activas_")
    )


def aplicar(diario, resultados):
    """Liquida la elección ya registrada, incluida la alternativa de efectivo."""
    if (
        not diario.index.equals(resultados.index)
        or not diario.elegida.isin(["efectivo", *resultados.columns]).all()
    ):
        raise ValueError("Falta el resultado de alguna estrategia")
    salida = pd.Series(0.0, index=diario.index)
    for nombre in resultados:
        usa = diario.elegida.eq(nombre)
        salida.loc[usa] = resultados.loc[usa, nombre]
    return salida
