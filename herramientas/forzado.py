"""Competidor «forzado-v1» de la liga (LAB-48, protocolo en investigacion/LAB48.md): dice sube o baja en TODAS las
decisiones, sin opción de esperar, con una probabilidad de subida congelada que junta lo ya trabajado:

  base 0,52 (deriva) · +0,05 el día FOMC antes del anuncio (LAB-44 H2) · +0,03 por punto de noticias-v1 (tope ±0,12).

Se mide con acierto, rendimiento y Brier (frente a 0,25 de una moneda) por franja de confianza. No opera."""

from __future__ import annotations

import numpy as np
import pandas as pd

from herramientas.noticias import INDICES, VENTANA
from probable import calendario, intradia

BASE, FOMC_EXTRA, POR_PUNTO, TOPE = 0.52, 0.05, 0.03, 0.12


def puntaje_noticias(t: pd.DataFrame, rasgos: list[dict]) -> pd.Series:
    out = pd.Series(0.0, index=t.index)
    if not rasgos or t.empty:
        return out
    r = pd.DataFrame(rasgos)
    r["publicado"] = pd.to_datetime(r.publicado, utc=True)
    r["leido_en"] = pd.to_datetime(r.leido_en, utc=True)
    r["v"] = r.signo.astype(float) * r.intensidad.astype(float)
    for k, (a, i) in enumerate(zip(t.activo, t.inicio)):
        d = pd.Timestamp(i).tz_convert("UTC") + intradia.VELA
        sel = r.loc[((r.activo == a) | ((r.activo == "mercado") & (a in INDICES)))
                    & (r.publicado > d - VENTANA) & (r.publicado <= d) & (r.leido_en <= d)]
        out.iloc[k] = sel.v.sum()
    return out


def probabilidad(t: pd.DataFrame, rasgos: list[dict], fomc: set | None = None) -> pd.Series:
    fomc = fomc if fomc is not None else set(calendario.FOMC) | set(calendario.proximas())
    p = pd.Series(BASE, index=t.index)
    antes_anuncio = [pd.Timestamp(i).date() in fomc and (pd.Timestamp(i) + intradia.VELA).hour < 14 for i in t.inicio]
    p[np.array(antes_anuncio, dtype=bool)] += FOMC_EXTRA
    p += np.clip(POR_PUNTO * puntaje_noticias(t, rasgos), -TOPE, TOPE)
    return p.clip(0.05, 0.95)


def votos(p: pd.Series) -> pd.Series:
    return pd.Series(np.where(p >= 0.5, 1.0, -1.0), index=p.index)


def brier(t: pd.DataFrame, p: pd.Series) -> dict:
    m = t.r.notna()
    if not m.any():
        return {}
    y = (t.r[m] > 0).astype(float)
    pr = p[m]
    out = {"brier": float(((pr - y) ** 2).mean()), "brier_moneda": 0.25}
    conf = (pr - 0.5).abs()
    for nombre, lo, hi in (("baja (<55 %)", 0, 0.05), ("media (55–60 %)", 0.05, 0.10), ("alta (≥60 %)", 0.10, 1)):
        s = (conf >= lo) & (conf < hi)
        if s.any():
            acierto = ((pr[s] >= 0.5) == (y[s] == 1)).mean()
            out[f"acierto_confianza_{nombre}"] = f"{100 * acierto:.0f} % en {int(s.sum())}"
    return out
