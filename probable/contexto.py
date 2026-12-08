"""Capa de contexto del cerebro (B1 de coordinacion/Plan_cerebro.md).

Clasifica cada mes (1927–2024) en un régimen de mercado con información conocida al cierre del
mes, y guarda qué pasó después en cada régimen. Es la memoria de "situaciones parecidas" que usan
el simulador de escenarios y el decisor. Corta en 2024-12: la prueba final sigue sellada.

Dimensiones del régimen (todas con umbrales que solo usan el pasado):
- volatilidad: calma, normal o tensión, según los terciles históricos (ventana creciente, mínimo
  60 meses) de la volatilidad realizada del mes;
- tendencia: alcista si el índice del mercado está sobre su media de 10 meses, bajista si no;
- curva: normal si el diferencial 10 años − 3 meses del mes anterior es positivo, invertida si no
  (desde 1953; antes queda sin dato).
Además se guardan, como rasgos para analogías, el diferencial de crédito BAA − AAA, el momentum
de 12 meses y la caída desde el máximo."""

from __future__ import annotations

import numpy as np
import pandas as pd

from probable import lab7

MIN_HISTORIA = 60
RASGOS = ["vol", "tendencia_dist", "term", "credito", "mom12", "caida"]


def indicadores(diario: pd.DataFrame | None = None, mensuales: dict[str, pd.Series] | None = None) -> pd.DataFrame:
    """Una fila por mes t con indicadores conocidos al cierre de t y los excesos de t+1 y t+1..t+3."""
    d = lab7.datos_mercado() if diario is None else diario
    d = d.loc[d.index <= lab7.CORTE]
    if mensuales is None:
        mensuales = {k: lab7.fred(k) for k in ("GS10", "TB3MS", "BAA", "AAA")}
    g = d.groupby(d.index.to_period("M"))
    total = g["mkt"].apply(lambda r: np.prod(1 + r) - 1)
    rf = g["rf"].apply(lambda r: np.prod(1 + r) - 1)
    vol = g["mkt"].std() * np.sqrt(252)
    precio = (1 + total).cumprod()
    df = pd.DataFrame({"exceso": total - rf, "vol": vol})
    df["tendencia_dist"] = precio / precio.rolling(10).mean() - 1
    df["mom12"] = precio / precio.shift(12) - 1
    df["caida"] = precio / precio.cummax() - 1
    prom = {k: v.groupby(v.index.to_period("M")).mean() for k, v in mensuales.items()}
    df["term"] = (prom["GS10"] - prom["TB3MS"]).reindex(df.index).shift(1)  # se publica después del mes
    df["credito"] = (prom["BAA"] - prom["AAA"]).reindex(df.index).shift(1)
    df["sig_1m"] = df["exceso"].shift(-1)
    df["sig_3m"] = (1 + df["exceso"]).rolling(3).apply(np.prod, raw=True).shift(-3) - 1
    return df


def _tercil(x: pd.Series) -> pd.Series:
    """0, 1 o 2 según los terciles de la historia hasta t inclusive (ventana creciente)."""
    bajo = x.expanding(MIN_HISTORIA).quantile(1 / 3)
    alto = x.expanding(MIN_HISTORIA).quantile(2 / 3)
    t = pd.Series(np.where(x <= bajo, 0, np.where(x <= alto, 1, 2)), index=x.index, dtype=float)
    return t.where(bajo.notna())


def regimenes(ind: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame(index=ind.index)
    out["volatilidad"] = _tercil(ind["vol"]).map({0: "calma", 1: "normal", 2: "tension"})
    out["tendencia"] = np.where(ind["tendencia_dist"].isna(), None,
                                np.where(ind["tendencia_dist"] > 0, "alcista", "bajista"))
    out["curva"] = np.where(ind["term"].isna(), None, np.where(ind["term"] > 0, "normal", "invertida"))
    ok = out.notna().all(axis=1)
    out["regimen"] = (out["volatilidad"] + "|" + out["tendencia"] + "|" + out["curva"]).where(ok)
    return out


def tabla_siguientes(ind: pd.DataFrame, reg: pd.DataFrame, columna: str = "sig_1m") -> pd.DataFrame:
    """Por régimen: meses, media y desviación del exceso siguiente, % de meses positivos y peor mes."""
    x = ind[columna].groupby(reg["regimen"])
    return pd.DataFrame({"meses": x.count(), "media %": 100 * x.mean(), "desv %": 100 * x.std(),
                         "positivos %": 100 * x.apply(lambda s: (s > 0).mean()), "peor %": 100 * x.min()})


def analogos(ind: pd.DataFrame, t: pd.Period, k: int = 24) -> pd.Index:
    """Los k meses anteriores a t (con resultado ya conocido en t) más parecidos a t en los rasgos,
    estandarizados con la media y desviación del pasado. No usa nada posterior a t."""
    pasado = ind.loc[(ind.index < t - 1)].dropna(subset=[*RASGOS, "sig_1m"])  # sig_1m de s < t−1 ya se conoce en t
    if len(pasado) < k:
        raise ValueError("historia insuficiente para analogías")
    mu, sd = pasado[RASGOS].mean(), pasado[RASGOS].std()
    z = (pasado[RASGOS] - mu) / sd
    hoy = (ind.loc[t, RASGOS] - mu) / sd
    if hoy.isna().any():
        raise ValueError("el mes actual no tiene todos los rasgos")
    distancia = np.sqrt(((z - hoy) ** 2).sum(axis=1))
    return distancia.nsmallest(k).index
