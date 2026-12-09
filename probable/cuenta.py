"""Cuentas simuladas que operan con las decisiones del agente y se comparan con solo mantener.

Se reconstruyen desde cero en cada corrida a partir de los cierres y del diario de pronósticos,
así que el resultado es reproducible. La decisión tomada al cierre de d se ejecuta al cierre de
la sesión siguiente (sin mirar el futuro), con costo por unidad negociada. Sin dinero real ni órdenes."""

from __future__ import annotations

import numpy as np
import pandas as pd

CAPITAL = 10_000.0
COSTO = 0.0005  # comisión + deslizamiento por unidad de valor negociado
BANDA = 0.10  # no se rebalancea si el peso cambia menos que esto (ahorra costos)


def politica_mantener(pronos: dict[str, dict], activos: list[str]) -> dict[str, float]:
    return {"SPY": 1.0}


def politica_tamano(pronos: dict[str, dict], activos: list[str]) -> dict[str, float]:
    """SPY con el tamaño máximo del pronóstico: controla la pérdida, no busca ganar más (L12)."""
    p = pronos.get("SPY")
    return {"SPY": p["tamano"]} if p else {}


POLITICAS = {"mantener SPY": politica_mantener, "SPY con tamaño por riesgo": politica_tamano}


def simular(cierres: pd.DataFrame, diario: list[dict], politica, capital: float = CAPITAL,
            costo: float = COSTO, banda: float = BANDA, ejecucion: pd.DataFrame | None = None,
            horizonte: int = 5) -> pd.DataFrame:
    """Una fila por sesión: valor de la cuenta (al cierre), exposición y costo pagado.
    `ejecucion`: precios a los que se ejecuta lo decidido el día anterior (p. ej., la apertura);
    por defecto, el cierre de la sesión siguiente."""
    por_fecha: dict[str, dict[str, dict]] = {}
    for p in diario:  # solo los pronósticos del horizonte con que decide esta cuenta
        if p.get("h", horizonte) == horizonte:
            por_fecha.setdefault(p["fecha"], {})[p["activo"]] = p
    activos = list(cierres.columns)
    unidades = dict.fromkeys(activos, 0.0)
    efectivo, pendiente, filas = capital, None, []
    for d, precios in cierres.iterrows():
        px = precios if ejecucion is None else ejecucion.loc[d].reindex(activos).fillna(precios)
        valor = efectivo + sum(unidades[a] * px[a] for a in activos if pd.notna(px[a]))
        pagado = 0.0
        if pendiente is not None:  # ejecuta hoy (al cierre, o al precio de `ejecucion`) lo decidido ayer
            for a in activos:
                if pd.isna(px[a]):
                    continue
                if abs(pendiente.get(a, 0.0) - unidades[a] * px[a] / valor) < banda and pendiente.get(a, 0.0) > 0:
                    continue
                objetivo = pendiente.get(a, 0.0) * valor / px[a]
                delta = objetivo - unidades[a]
                pagado += abs(delta) * px[a] * costo
                efectivo -= delta * px[a]
                unidades[a] = objetivo
            efectivo -= pagado
        valor = efectivo + sum(unidades[a] * precios[a] for a in activos if pd.notna(precios[a]))
        expo = sum(unidades[a] * precios[a] for a in activos if pd.notna(precios[a])) / valor if valor else 0.0
        filas.append({"sesion": d, "valor": valor, "exposicion": expo, "costo": pagado})
        decisiones = por_fecha.get(str(pd.Timestamp(d).date()))
        pendiente = politica(decisiones, activos) if decisiones else None
    return pd.DataFrame(filas).set_index("sesion")


def resumen(c: pd.DataFrame) -> dict:
    r = c["valor"].pct_change().dropna()
    pico = c["valor"].cummax()
    return {"sesiones": len(c), "valor_final": float(c["valor"].iloc[-1]),
            "rendimiento": float(c["valor"].iloc[-1] / c["valor"].iloc[0] - 1),
            "volatilidad_anual": float(r.std() * np.sqrt(252)) if len(r) > 1 else None,
            "caida_maxima": float((c["valor"] / pico - 1).min()), "costos": float(c["costo"].sum()),
            "exposicion_media": float(c["exposicion"].mean())}
