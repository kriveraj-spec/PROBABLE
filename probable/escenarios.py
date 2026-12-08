"""Simulador de escenarios del cerebro (B2 de coordinacion/Plan_cerebro.md).

Miles de escenarios del exceso del mercado por bootstrap, con la **anchura** ajustada a la
volatilidad de hoy y el **centro** en la media histórica: el contexto anticipa el riesgo, no la
dirección (lección 21).

Método (solo pasado, últimos VENTANA meses): z_s = (y_s − μ) / vol_s^BETA, donde y_s es el exceso
que siguió al mes s y vol_s la volatilidad realizada de ese mes. Escenarios: μ + vol_hoy^BETA · z
remuestreado. BETA = 0,5 y VENTANA = 480 se eligieron entre 6 variantes (BETA 0, 0,5, 1; ventana
completa o 40 años) en la validación 1970–2024: cobertura 5–95 % de 91 % y el mejor Brier de
P(caída > 5 %). Esa elección usó la validación, así que su cobertura real puede ser algo peor."""

from __future__ import annotations

import numpy as np
import pandas as pd

N_SIM = 10_000
BETA = 0.5
VENTANA = 480


def simular(y: pd.Series, vol: pd.Series, vol_hoy: float | None, n: int = N_SIM, semilla: int = 20261208,
            beta: float = BETA, ventana: int | None = VENTANA) -> np.ndarray:
    """n escenarios del próximo exceso. `y` y `vol` van alineados por mes del pasado (y ya conocido);
    vol_hoy=None simula sin condicionar a la volatilidad."""
    h = pd.DataFrame({"y": y, "vol": vol}).dropna()
    if ventana:
        h = h.iloc[-ventana:]
    if len(h) < 24:
        raise ValueError("historia insuficiente")
    mu = float(h["y"].mean())
    b = beta if vol_hoy is not None else 0.0
    z = ((h["y"] - mu) / h["vol"] ** b).to_numpy()
    rng = np.random.default_rng(semilla)
    return mu + (vol_hoy ** b if vol_hoy is not None else 1.0) * z[rng.integers(0, len(z), n)]


def resumen(sim: np.ndarray, umbral_caida: float = -0.05) -> dict[str, float]:
    return {"media %": 100 * float(sim.mean()), "mediana %": 100 * float(np.median(sim)),
            "p5 %": 100 * float(np.quantile(sim, 0.05)), "p95 %": 100 * float(np.quantile(sim, 0.95)),
            "P(sube) %": 100 * float((sim > 0).mean()),
            "P(caída) %": 100 * float((sim < umbral_caida).mean())}
