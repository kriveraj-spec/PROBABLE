"""LAB-7: predicción del rendimiento mensual del mercado con información que no sale del precio
(investigacion/LAB7.md). Regresiones predictivas recursivas, evaluadas fuera de muestra contra
la media histórica (Goyal y Welch 2008; Campbell y Thompson 2008) con la prueba de Clark y West
(2007). Toda la información de un predictor es conocida al cierre del mes t; el objetivo es el
exceso del mercado en t+1."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from probable import french

FRED = Path(__file__).resolve().parents[1] / "datos" / "fred"
CORTE = pd.Timestamp("2024-12-31")
MIN_ESTIMACION = 60
MIN_ESTIMACION_CORTA = 36  # solo SLOPE (VIX/VIX3M existe desde dic 2007)
SIMPLES = ["VIX", "VRP", "TERM", "CREDIT", "SLOPE"]
COMBINA = ["VIX", "VRP", "TERM", "CREDIT"]


def fred(serie: str, directorio: Path = FRED) -> pd.Series:
    df = pd.read_csv(directorio / f"{serie}.csv", parse_dates=["observation_date"], index_col="observation_date")
    s = pd.to_numeric(df.iloc[:, 0], errors="coerce").dropna()
    return s.loc[s.index <= CORTE]


def mensual(diario_mercado: pd.DataFrame, vix: pd.Series, vxv: pd.Series,
            mensuales: dict[str, pd.Series]) -> pd.DataFrame:
    """Una fila por mes t con los predictores conocidos al cierre de t y el exceso del mercado
    en t+1 ('y'). diario_mercado: columnas mkt (total) y rf, diarias. Las series mensuales de
    FRED son promedios del mes que se publican después: se retrasan un mes."""
    m = diario_mercado.loc[diario_mercado.index <= CORTE]
    g = m.groupby(m.index.to_period("M"))
    exceso = g["mkt"].apply(lambda r: np.prod(1 + r) - 1) - g["rf"].apply(lambda r: np.prod(1 + r) - 1)
    rv = g["mkt"].apply(lambda r: float(np.sum(r ** 2)))
    df = pd.DataFrame({"exceso": exceso, "rv": rv})
    ultimo = lambda s: s.groupby(s.index.to_period("M")).last()
    df["VIX"] = ultimo(vix)
    df["VRP"] = (df["VIX"] ** 2 / 12) / 1e4 - df["rv"]
    df["SLOPE"] = df["VIX"] / ultimo(vxv)
    prom = {k: v.groupby(v.index.to_period("M")).mean() for k, v in mensuales.items()}
    df["TERM"] = (prom["GS10"] - prom["TB3MS"]).shift(1)
    df["CREDIT"] = (prom["BAA"] - prom["AAA"]).shift(1)
    df["y"] = df["exceso"].shift(-1)
    return df


def pronosticos(df: pd.DataFrame, inicio: pd.Period) -> pd.DataFrame:
    """Pronósticos recursivos (ventana creciente) de y[t] = exceso en t+1 para t ≥ inicio − 1.
    Para pronosticar desde el mes t solo se usan pares (x_s, y_s) con s < t: y_s ya se conoce."""
    filas = []
    meses = df.index[df.index >= inicio - 1]
    for t in meses:
        if pd.isna(df.at[t, "y"]):
            continue
        pasado = df.loc[df.index < t]
        fila = {"mes_objetivo": t + 1, "y": df.at[t, "y"], "media": pasado["y"].mean()}
        for p in SIMPLES:
            datos = pasado[[p, "y"]].dropna()
            minimo = MIN_ESTIMACION_CORTA if p == "SLOPE" else MIN_ESTIMACION
            if len(datos) < minimo or pd.isna(df.at[t, p]):
                fila[p] = np.nan
                continue
            b, a = np.polyfit(datos[p], datos["y"], 1)
            fila[p] = a + b * df.at[t, p]
        disponibles = [fila[p] for p in COMBINA if not pd.isna(fila[p])]
        fila["COMB"] = np.mean(disponibles) if len(disponibles) == len(COMBINA) else np.nan
        filas.append(fila)
    return pd.DataFrame(filas).set_index("mes_objetivo")


def clark_west(pr: pd.DataFrame, modelo: str) -> pd.Series:
    """f_t de Clark y West: e_media² − (e_modelo² − (ŷ_media − ŷ_modelo)²). Media > 0 indica que
    el modelo mejora a la media histórica (prueba unilateral)."""
    d = pr[["y", "media", modelo]].dropna()
    em, eb = d["y"] - d[modelo], d["y"] - d["media"]
    return eb ** 2 - (em ** 2 - (d["media"] - d[modelo]) ** 2)


def r2_oos(pr: pd.DataFrame, modelo: str) -> float:
    d = pr[["y", "media", modelo]].dropna()
    return 1 - ((d["y"] - d[modelo]) ** 2).sum() / ((d["y"] - d["media"]) ** 2).sum()


def valor_economico(pr: pd.DataFrame, modelo: str, rf: pd.Series, costo: float,
                    gamma: float = 3.0) -> float:
    """Ganancia anualizada de equivalente cierto frente a usar la media histórica, para un
    inversor media-varianza (γ = 3) con peso en acciones entre 0 y 1,5 y costo por cambio de peso.
    rf: tasa libre de riesgo del mes objetivo. La varianza se estima con los 60 meses previos."""
    d = pr[["y", "media", modelo]].dropna().join(rf.rename("rf"), how="inner")
    var = pr["y"].shift(1).rolling(60, min_periods=60).var().reindex(d.index)
    d = d.assign(var=var).dropna()

    def cer(prediccion: pd.Series) -> float:
        w = (prediccion / (gamma * d["var"])).clip(0, 1.5)
        r = d["rf"] + w * d["y"] - costo * w.diff().abs().fillna(w.iloc[0])
        return 12 * (r.mean() - gamma / 2 * r.var())

    return cer(d[modelo]) - cer(d["media"])


def datos_mercado() -> pd.DataFrame:
    f = french.leer("F-F_Research_Data_Factors_daily_CSV.zip", None)
    return pd.DataFrame({"mkt": f["Mkt-RF"] + f["RF"], "rf": f["RF"]})
