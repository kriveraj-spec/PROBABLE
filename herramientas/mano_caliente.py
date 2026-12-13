"""Competidor «mano-caliente-v1» de la liga de dirección (LAB-T1, protocolo en investigacion/LAB_T1.md).

Idea tomada de la evidencia sobre traders (Barber, Lee, Liu y Odean 2014; Jagannathan, Malakhov y Novikov 2010):
la habilidad casi nunca existe, pero cuando existe **persiste** entre los mejores. La regla no predice el mercado:
cada sesión copia los votos del competidor de la liga con mejor neto en las 20 sesiones anteriores, solo si ese
registro es positivo y claramente distinto de cero; si nadie lo cumple, pasa. Usa solo sesiones ya cerradas.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

VENTANA = 20  # sesiones previas que se miran
MIN_SESIONES = 10  # el líder debe haber apostado en al menos 10 de ellas
MIN_APUESTAS = 50
T_MIN = 1.645  # t de la media por sesión del neto (≈ p < 0,05 unilateral)
EXCLUIDOS = ("moneda",)  # el control al azar no puede ser líder


def registro(t: pd.DataFrame, d: pd.Series, fechas: list[str]) -> tuple[float, float, int, int]:
    """Neto medio por sesión, su t, sesiones y apuestas de un competidor en las fechas dadas."""
    m = (d != 0) & t.r.notna() & t.fecha.isin(fechas)
    if not m.any():
        return 0.0, 0.0, 0, 0
    x = t.loc[m]
    neto = d[m] * x.r - x.costo
    por = neto.groupby(x.fecha).mean()
    n = len(por)
    sd = float(por.std(ddof=1)) if n > 1 else 0.0
    if sd > 0:
        tt = float(por.mean() / (sd / np.sqrt(n)))
    else:  # todas las sesiones iguales: el signo de la media manda
        tt = float(np.sign(por.mean()) * np.inf) if n > 1 else 0.0
    return float(por.mean()), tt, n, int(m.sum())


def lider(t: pd.DataFrame, votos: dict[str, pd.Series], fecha: str) -> str | None:
    previas = sorted(f for f in t.fecha.unique() if f < fecha)[-VENTANA:]
    if len(previas) < MIN_SESIONES:
        return None
    mejor, mejor_media = None, 0.0
    for nombre, d in votos.items():
        if any(e in nombre for e in EXCLUIDOS):
            continue
        media, tt, ses, ap = registro(t, d, previas)
        if ses >= MIN_SESIONES and ap >= MIN_APUESTAS and tt >= T_MIN and media > mejor_media:
            mejor, mejor_media = nombre, media
    return mejor


def votos(t: pd.DataFrame, otros: dict[str, pd.Series]) -> tuple[pd.Series, dict[str, str]]:
    """Votos de mano-caliente-v1 y a quién copió cada sesión (para el informe)."""
    out, copiado = pd.Series(0.0, index=t.index), {}
    for fecha in sorted(t.fecha.unique()):
        quien = lider(t, otros, fecha)
        if quien is None:
            continue
        sel = t.fecha == fecha
        out[sel] = otros[quien][sel]
        copiado[fecha] = quien
    return out, copiado
