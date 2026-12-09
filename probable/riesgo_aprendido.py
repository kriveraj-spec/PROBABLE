"""Pronóstico mensual experimental. Actualiza una regresión logística al madurar cada etiqueta."""

from math import exp, isfinite, log, sqrt

import pandas as pd


def entrenar(ind: pd.DataFrame, corte: pd.Period) -> pd.DataFrame:
    """Usa volatilidad al cierre y el retorno del mes siguiente. Produce pronósticos por mes."""
    if not isinstance(ind.index, pd.PeriodIndex) or ind.index.freqstr != "M":
        raise ValueError("se requiere un índice mensual")
    datos = ind.loc[ind.index <= corte, ["vol", "exceso"]].sort_index()
    if datos.index.has_duplicates:
        raise ValueError("mes duplicado")
    # Dos parámetros: nivel de riesgo y sensibilidad a la volatilidad anual.
    intercepto, pendiente = log(0.1 / 0.9), 0.0
    entrenados = caidas = 0
    anterior = None
    filas = []
    for mes, vol, retorno in datos.itertuples():
        if (
            anterior is not None
            and mes == anterior[0] + 1
            and pd.notna(retorno)
            and isfinite(retorno)
        ):
            _, x, p, base = anterior
            y = int(retorno < -0.05)
            filas[-1]["caida"] = y
            filas[-1]["brier_modelo"] = (p - y) ** 2
            filas[-1]["brier_base"] = (base - y) ** 2
            entrenados += 1
            caidas += y
            paso = 0.3 / sqrt(1 + entrenados / 24)
            intercepto += paso * (y - p)
            pendiente += paso * ((y - p) * x - 0.01 * pendiente)
        anterior = None
        if pd.isna(vol) or not isfinite(vol) or vol <= 0:
            continue
        x = max(-3.0, min(3.0, log(vol / 0.15)))
        z = max(-30.0, min(30.0, intercepto + pendiente * x))
        p = 1 / (1 + exp(-z))
        base = (caidas + 1) / (entrenados + 10)
        anterior = (mes, x, p, base)
        filas.append(
            {
                "mes": mes,
                "objetivo": mes + 1,
                "meses_aprendidos": entrenados,
                "p_modelo": p,
                "p_base": base,
                "caida": None,
                "brier_modelo": None,
                "brier_base": None,
            }
        )
    return pd.DataFrame(
        filas,
        columns=[
            "mes",
            "objetivo",
            "meses_aprendidos",
            "p_modelo",
            "p_base",
            "caida",
            "brier_modelo",
            "brier_base",
        ],
    )


def evidencia(ind: pd.DataFrame, corte: pd.Period) -> dict:
    detalle = entrenar(ind, corte)
    if detalle.empty or detalle.iloc[-1].mes != corte:
        return {"estado": "pendiente de volatilidad válida al cierre"}
    ultimo = detalle.iloc[-1]
    evaluados = detalle.loc[detalle.meses_aprendidos.ge(24)].dropna(subset=["caida"])
    return {
        "estado": "experimental",
        "mes objetivo": str(ultimo.objetivo),
        "meses aprendidos": int(ultimo.meses_aprendidos),
        "meses evaluados": len(evaluados),
        "probabilidad de caída": float(ultimo.p_modelo),
        "frecuencia histórica suavizada": float(ultimo.p_base),
        "Brier progresivo": float(evaluados.brier_modelo.mean()) if len(evaluados) else None,
        "Brier de referencia": float(evaluados.brier_base.mean()) if len(evaluados) else None,
    }
