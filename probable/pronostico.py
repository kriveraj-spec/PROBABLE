"""Pronóstico diario a h sesiones por mercado: rango probable, P(sube), riesgo de caída y tamaño.

Método (histórico filtrado por el VIX): el rendimiento a h sesiones se estandariza con la
volatilidad que el VIX implicaba ese día, s_t = VIX_t/100 · √(h/252). La distribución empírica de
z = r/s se aprende con datos hasta 2024 y se reescala con el VIX de hoy. No predice la dirección:
P(sube) es la frecuencia histórica de z > 0 (lección 20). Su valor está en el rango, el riesgo y el
tamaño (lecciones 21, 23 y L12)."""

from __future__ import annotations

import itertools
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


def calificar(p: dict, cierre_final: float, cierre_inicial: float | None = None) -> dict:
    """`cierre_inicial`: el cierre de partida leído hoy de la misma serie que el final. Hace falta porque la serie se
    reajusta: tras un dividendo o una división, el guardado en el pronóstico ya no es comparable."""
    r = cierre_final / (cierre_inicial or p["cierre"]) - 1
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


def vol_propia(cierre: pd.Series, lam: float = 0.94, minimo: int = 20) -> pd.Series:
    """Volatilidad anual (en %, como el VIX) por media móvil exponencial de los rendimientos
    diarios, para activos cuyo riesgo no sigue al VIX (bonos, oro). NaN antes de `minimo` datos."""
    r = np.log(cierre).diff()
    return np.sqrt((r**2).ewm(alpha=1 - lam, min_periods=minimo).mean() * 252) * 100


REGIMENES = ("calma", "normal", "tensión")


def cortes_vix(vix: pd.Series) -> tuple[float, float]:
    """Terciles fijos del VIX histórico (datos hasta 2024): separan calma, normal y tensión."""
    return float(vix.quantile(1 / 3)), float(vix.quantile(2 / 3))


def regimen(vix: float, cortes: tuple[float, float]) -> str:
    return REGIMENES[0] if vix <= cortes[0] else REGIMENES[1] if vix <= cortes[1] else REGIMENES[2]


def sorpresas_por_regimen(diario: list[dict], cortes: tuple[float, float], minimo: int = 20) -> tuple[dict, list[str]]:
    """Cobertura del rango 5–95 % y lado de las sorpresas por régimen de VIX, con avisos cuando
    un régimen se aleja del 90 % esperado con datos suficientes."""
    tabla, avisos = {}, []
    for g in REGIMENES:
        ps = [p for p in diario if "resultado" in p and regimen(p["vix"], cortes) == g]
        abajo = sum(p["resultado"]["r"] < p["p05"] for p in ps)
        arriba = sum(p["resultado"]["r"] > p["p95"] for p in ps)
        cob = 1 - (abajo + arriba) / len(ps) if ps else None
        tabla[g] = {"calificados": len(ps), "cobertura": cob, "sorpresas_abajo": abajo, "sorpresas_arriba": arriba}
        if cob is not None and len(ps) >= minimo:
            if cob < 0.80:
                avisos.append(f"En {g} el rango acierta {100 * cob:.0f} % ({len(ps)} casos): se queda corto; "
                              f"{abajo} sorpresas abajo y {arriba} arriba.")
            elif cob > 0.97:
                avisos.append(f"En {g} el rango acierta {100 * cob:.0f} % ({len(ps)} casos): es demasiado ancho y "
                              "recorta el tamaño de más.")
    return tabla, avisos


TRAMOS = (0.0, 0.05, 0.10, 0.20, 1.0001)


def calibracion(prob: np.ndarray, ocurrio: np.ndarray, tramos=TRAMOS) -> list[dict]:
    """Por tramo de probabilidad anunciada: casos, probabilidad media anunciada y frecuencia real.
    Un agente confiable tiene ambas columnas parecidas."""
    prob, ocurrio = np.asarray(prob, float), np.asarray(ocurrio, float)
    filas = []
    for lo, hi in itertools.pairwise(tramos):
        m = (prob >= lo) & (prob < hi)
        if m.any():
            filas.append({"tramo": f"{100 * lo:.0f}–{min(100, 100 * hi):.0f} %", "casos": int(m.sum()),
                          "anunciada": float(prob[m].mean()), "real": float(ocurrio[m].mean())})
    return filas
