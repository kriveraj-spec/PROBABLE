"""LAB-9: aprendizaje automático con validación walk-forward estricta sobre el universo de 16
mercados de LAB-8 (investigacion/LAB9.md). Gu, Kelly y Xiu (2020) para la idea; López de Prado
(2018) y Bailey et al. (2014) para la disciplina contra el sobreajuste.

Para cada mercado i y mes t, con información conocida al cierre de t, se pronostica el rendimiento
en exceso de t+1 dividido por la volatilidad estimada (objetivo homogéneo entre mercados). Los
modelos se reentrenan cada 12 meses con todos los pares cuyo objetivo ya se conocía; los
hiperparámetros se fijan aquí, antes de mirar resultados, y no se ajustan."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from probable import lab8

PLAZOS = (1, 3, 6, 12, 36)
SEMILLA = 20261208
MIN_ENTRENAMIENTO = 120  # meses de historia antes del primer pronóstico
CADA = 12  # reentrenar cada 12 meses


def modelos() -> dict[str, Callable[[], object]]:
    return {
        "RIDGE": lambda: make_pipeline(StandardScaler(), Ridge(alpha=10.0)),
        "GBM": lambda: HistGradientBoostingRegressor(max_depth=3, learning_rate=0.05, max_iter=200,
                                                     min_samples_leaf=50, l2_regularization=1.0,
                                                     random_state=SEMILLA),
        "BOSQUE": lambda: RandomForestRegressor(n_estimators=300, max_depth=4, min_samples_leaf=50,
                                                max_features=0.5, random_state=SEMILLA, n_jobs=-1),
    }


VARIANTES = [*modelos(), "ENSAMBLE"]


def clase(mercado: str) -> str:
    if mercado.startswith("ACC_"):
        return "acciones"
    if mercado in lab8.DIVISAS:
        return "divisas"
    if mercado in lab8.BONOS:
        return "bonos"
    return "materias"


def rasgos(r: pd.DataFrame, macro: pd.DataFrame) -> pd.DataFrame:
    """Tabla larga (mes, mercado) con rasgos conocidos al cierre del mes y el objetivo y = r[t+1]/σ.
    macro: columnas TERM y CREDIT por mes, ya retrasadas a su fecha de publicación."""
    vol_m = r.rolling(lab8.VENTANA_VOL, min_periods=lab8.VENTANA_VOL).std()
    lr = np.log1p(r)
    partes = []
    for m in r.columns:
        d = pd.DataFrame(index=r.index)
        for p in PLAZOS:
            d[f"mom_{p}"] = lr[m].rolling(p, min_periods=p).sum() / (vol_m[m] * np.sqrt(p))
        d["vol"] = np.log(vol_m[m] * np.sqrt(12))
        d = d.join(macro[["TERM", "CREDIT"]], how="left")
        for c in ("acciones", "divisas", "bonos", "materias"):
            d[f"es_{c}"] = float(clase(m) == c)
        d["sigma"] = vol_m[m]
        d["y"] = r[m].shift(-1) / vol_m[m]
        d["mercado"] = m
        partes.append(d)
    t = pd.concat(partes).rename_axis("mes").reset_index()
    return t.dropna(subset=[c for c in t.columns if c != "y"])


COLUMNAS = [*(f"mom_{p}" for p in PLAZOS), "vol", "TERM", "CREDIT",
            "es_acciones", "es_divisas", "es_bonos", "es_materias"]


def walk_forward(t: pd.DataFrame, inicio: pd.Period, fin: pd.Period) -> pd.DataFrame:
    """Pronósticos fuera de muestra para los meses de decisión inicio−1 … fin−1 (objetivos inicio …
    fin). Cada modelo se entrena solo con pares cuyo objetivo (mes+1) es ≤ el mes de decisión."""
    meses = sorted(m for m in t["mes"].unique() if inicio - 1 <= m <= fin - 1)
    salida, modelos_vivos, ultimo = [], {}, None
    for k, mes in enumerate(meses):
        if ultimo is None or k % CADA == 0:
            entreno = t.loc[(t["mes"] + 1 <= mes) & t["y"].notna()]
            if entreno["mes"].nunique() < MIN_ENTRENAMIENTO:
                raise ValueError(f"historia insuficiente para entrenar en {mes}")
            for nombre, crear in modelos().items():
                modelos_vivos[nombre] = crear().fit(entreno[COLUMNAS], entreno["y"])
            ultimo = mes
        hoy = t.loc[t["mes"] == mes]
        p = pd.DataFrame({"mes": mes, "mercado": hoy["mercado"].to_numpy(),
                          "sigma": hoy["sigma"].to_numpy(), "entrenado": ultimo})
        for nombre, mod in modelos_vivos.items():
            p[nombre] = mod.predict(hoy[COLUMNAS])
        p["ENSAMBLE"] = p[list(modelos_vivos)].mean(axis=1)
        salida.append(p)
    return pd.concat(salida, ignore_index=True)


def pesos(pr: pd.DataFrame, variante: str) -> pd.DataFrame:
    """Signo del pronóstico con el mismo escalado por volatilidad que LAB-8 (mes × mercado)."""
    s = np.sign(pr.pivot(index="mes", columns="mercado", values=variante))
    vol = pr.pivot(index="mes", columns="mercado", values="sigma") * np.sqrt(12)
    return s * (lab8.VOL_OBJETIVO / vol).clip(upper=lab8.APALANCAMIENTO_MAX)
