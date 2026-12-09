"""Pronóstico diario a h sesiones por mercado: rango probable, P(sube), riesgo de caída y tamaño.

Método (histórico filtrado por el VIX): el rendimiento a h sesiones se estandariza con la
volatilidad que el VIX implicaba ese día, s_t = VIX_t/100 · √(h/252). La distribución empírica de
z = r/s se aprende con datos hasta 2024 y se reescala con el VIX de hoy. No predice la dirección:
P(sube) es la frecuencia histórica de z > 0 (lección 20). Su valor está en el rango, el riesgo y el
tamaño (lecciones 21, 23 y L12)."""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd

H = 5
CUANTILES = (0.05, 0.50, 0.95)
CAIDA = -0.03
PERDIDA_MAX = 0.02  # pérdida tolerada en el escenario malo (percentil 5), como fracción de la cuenta


def escala(vix: pd.Series | float, h: int = H):
    return vix / 100 * np.sqrt(h / 252)


def tabla_z(cierre: pd.Series, vix: pd.Series, h: int = H) -> pd.DataFrame:
    """Una fila por día t con datos de cierre y VIX: s_t (conocida en t), r = cierre_{t+h}/cierre_t − 1
    (futuro, solo para calibrar) y z = r/s."""
    d = pd.concat({"cierre": cierre, "vix": vix}, axis=1, join="inner").dropna()
    d["s"] = escala(d["vix"], h)
    d["r"] = d["cierre"].shift(-h) / d["cierre"] - 1
    d["z"] = d["r"] / d["s"]
    return d.dropna(subset=["z"])


@dataclass
class Pronostico:
    fecha: str
    activo: str
    h: int
    cierre: float
    vix: float
    p05: float
    p50: float
    p95: float
    p_sube: float
    p_caida: float
    tamano: float

    def dict(self) -> dict:
        return asdict(self)


def pronosticar(z: np.ndarray, vix_hoy: float, cierre_hoy: float, fecha: str, activo: str,
                h: int = H, perdida_max: float = PERDIDA_MAX) -> Pronostico:
    s = float(escala(vix_hoy, h))
    q05, q50, q95 = (float(np.quantile(z, q)) * s for q in CUANTILES)
    tamano = 1.0 if q05 >= 0 else min(1.0, perdida_max / -q05)
    return Pronostico(fecha, activo, h, float(cierre_hoy), float(vix_hoy), q05, q50, q95,
                      float(np.mean(z > 0)), float(np.mean(z * s < CAIDA)), tamano)


def validar(t: pd.DataFrame, fin_calibracion: str, inicio_prueba: str, fin_prueba: str) -> dict:
    """Calibra con z hasta fin_calibracion y prueba en [inicio_prueba, fin_prueba]: cobertura del
    rango 5–95 % (total y por tercil de VIX) y Brier de P(caída) frente a la frecuencia fija."""
    cal = t.loc[:fin_calibracion]
    pr = t.loc[inicio_prueba:fin_prueba]
    z = cal["z"].to_numpy()
    lo, hi = np.quantile(z, CUANTILES[0]), np.quantile(z, CUANTILES[2])
    dentro = (pr["z"] >= lo) & (pr["z"] <= hi)
    # Referencia sin VIX: el rango fijo de rendimientos crudos de la calibración
    rlo, rhi = np.quantile(cal["r"], CUANTILES[0]), np.quantile(cal["r"], CUANTILES[2])
    dentro_fijo = (pr["r"] >= rlo) & (pr["r"] <= rhi)
    tercil = pd.qcut(pr["vix"], 3, labels=["calma", "normal", "tensión"])
    y = (pr["r"] < CAIDA).astype(float)
    p_modelo = np.array([np.mean(z * s < CAIDA) for s in pr["s"]])
    p_fijo = float(np.mean(cal["r"] < CAIDA))
    return {
        "dias": len(pr),
        "cobertura": float(dentro.mean()),
        "cobertura_fija": float(dentro_fijo.mean()),
        "por_tercil": {k: float(dentro[tercil == k].mean()) for k in tercil.cat.categories},
        "por_tercil_fija": {k: float(dentro_fijo[tercil == k].mean()) for k in tercil.cat.categories},
        "frecuencia_caida": float(y.mean()),
        "brier_caida": float(np.mean((p_modelo - y) ** 2)),
        "brier_caida_fija": float(np.mean((p_fijo - y) ** 2)),
        "p_sube": float(np.mean(z > 0)),
        "acierto_sube_prueba": float((pr["r"] > 0).mean()),
    }


def calificar(p: dict, cierre_final: float) -> dict:
    r = cierre_final / p["cierre"] - 1
    return {"r": r, "dentro": p["p05"] <= r <= p["p95"], "subio": r > 0, "cayo": r < CAIDA,
            "brier_caida": (p["p_caida"] - float(r < CAIDA)) ** 2,
            "brier_sube": (p["p_sube"] - float(r > 0)) ** 2}


MIN_APRENDIZAJE = 40  # calificaciones en vivo antes de corregir la escala


def ajuste_aprendido(z_cal: np.ndarray, z_vivo: np.ndarray, minimo: int = MIN_APRENDIZAJE) -> float:
    """Aprende de los errores en vivo: si los movimientos reales (en unidades del VIX) son más
    grandes o más chicos que en la calibración, corrige la escala. 1.0 hasta tener `minimo` datos."""
    if len(z_vivo) < minimo:
        return 1.0
    k = np.quantile(np.abs(z_vivo), 0.9) / np.quantile(np.abs(z_cal), 0.9)
    return float(np.clip(k, 0.7, 1.5))
