"""Diagnóstico de decisiones (guía de Codex, PR #39): separa predicción, decisión simulada y resultado
económico. Mide el acierto **de las posiciones que de verdad tomó la cartera**, no el de todas las
predicciones ni el de un percentil recalculado.

Entradas:
- `pr`: predicciones con columnas fecha, activo, futuro (rendimiento de los h días siguientes,
  NaN si aún no se conoce), bloque y la probabilidad del modelo.
- `w`: pesos por fecha de decisión y activo, tal como los produjo `lab11.posiciones`.

No recalcula la selección, no reemplaza un activo pendiente por otro y no toca los pesos."""

from __future__ import annotations

import numpy as np
import pandas as pd


def posiciones_tomadas(pr: pd.DataFrame, w: pd.DataFrame, modelo: str) -> tuple[pd.DataFrame, list]:
    """Una fila por posición con peso finito y no nulo, unida a su resultado. Devuelve también las
    fechas con algún peso inválido (NaN o infinito), que se informan aparte."""
    if pr.duplicated(["fecha", "activo"]).any():
        raise ValueError("predicciones duplicadas por fecha y activo")
    largo = w.stack(future_stack=True).rename("peso").reset_index()
    largo.columns = ["fecha", "activo", "peso"]
    invalidas = sorted(largo.loc[~np.isfinite(largo["peso"]), "fecha"].unique())
    largo = largo.loc[np.isfinite(largo["peso"]) & (largo["peso"] != 0)]
    pos = largo.merge(pr[["fecha", "activo", "futuro", "bloque", modelo]], on=["fecha", "activo"],
                      how="left", validate="one_to_one")
    pos = pos.rename(columns={modelo: "p_subida"})
    s = np.sign(pos["peso"] * pos["futuro"])
    pos["resultado"] = np.select([pos["futuro"].isna(), s > 0, s < 0], ["pendiente", "acierto", "fallo"], "plano")
    return pos, invalidas


def _tasa(aciertos: float, total: float) -> float | str:
    return 100 * aciertos / total if total > 0 else "sin evidencia"


def resumen(pos: pd.DataFrame, base_activo: pd.DataFrame | None = None) -> pd.DataFrame:
    """Por bloque: posiciones, pendientes, subidas, bajadas, planos, acierto por posición y ponderado
    por |peso|, y los controles sobre las mismas filas:
    - siempre sube (acierto si el activo subió);
    - frecuencia histórica por activo (`base_activo`: bloque × activo con la probabilidad de subida
      estimada solo con etiquetas maduras de entrenamiento). Se usa para el Brier del control."""
    filas = {}
    for bloque, g in pos.groupby("bloque", sort=True):
        ev = g.loc[g["resultado"].isin(["acierto", "fallo"])]
        sube = g["futuro"] > 0
        conocidas = g.loc[g["futuro"].notna() & (g["futuro"] != 0)]
        y = (conocidas["futuro"] > 0).astype(float)
        fila = {"fechas de decisión": g["fecha"].nunique(), "posiciones": len(g),
                "pendientes": int((g["resultado"] == "pendiente").sum()),
                "subidas": int(sube.sum()), "bajadas": int((g["futuro"] < 0).sum()),
                "planos": int((g["resultado"] == "plano").sum()),
                "acierto %": _tasa((ev["resultado"] == "acierto").sum(), len(ev)),
                "acierto ponderado %": _tasa(ev.loc[ev["resultado"] == "acierto", "peso"].abs().sum(),
                                             ev["peso"].abs().sum()),
                "control siempre sube %": _tasa(y.sum(), len(y)),
                "Brier modelo": float(((conocidas["p_subida"] - y) ** 2).mean()) if len(y) else "sin evidencia"}
        if base_activo is not None and bloque in base_activo.index:
            b = base_activo.loc[bloque].reindex(conocidas["activo"]).to_numpy()
            ok = ~np.isnan(b)
            fila["Brier frecuencia histórica"] = float(((b[ok] - y.to_numpy()[ok]) ** 2).mean()) if ok.any() \
                else "sin evidencia"
            fila["cobertura frecuencia %"] = 100 * ok.mean() if len(ok) else 0.0
        filas[str(bloque)] = fila
    return pd.DataFrame(filas).T


def calendario(c: pd.DataFrame, r: pd.DataFrame, mercado: pd.Series) -> dict[str, int]:
    """Auditoría del calendario común: días de la cartera sin cotización del mercado de EE. UU.,
    días sin ningún activo con dato (rellenados con cero) y días con neto exactamente cero."""
    dias = c.index
    sin_mercado = ~dias.isin(mercado.dropna().index)
    sin_datos = r.reindex(dias).isna().all(axis=1).to_numpy()
    return {"días de la cartera": len(dias), "sin cotización del mercado de EE. UU.": int(sin_mercado.sum()),
            "sin ningún dato (rellenados con cero)": int(sin_datos.sum()),
            "neto exactamente cero": int((c["neto"] == 0).sum())}
