"""Rasgos de días a semanas para muchos activos a la vez (LAB-65): lo que se sabe al cierre de cada día, y el resultado
de entrar en la apertura siguiente y salir al cierre de 1, 5, 10 o 20 sesiones después. Alimenta al gimnasio
(`probable.gimnasio`) con la misma forma de datos que el cerebro intradía.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from probable import gimnasio as gm
from probable import intradia

PLAZOS = {"1 día": 1, "1 semana": 5, "2 semanas": 10, "1 mes": 20}
UNIVERSO = [
    # Índices, sectores, bonos, materias primas y otros países
    "SPY", "QQQ", "IWM", "DIA", "XLE", "XLF", "XLK", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB", "TLT", "IEF", "HYG",
    "LQD", "GLD", "SLV", "USO", "UNG", "CPER", "GDX", "SMH", "KRE", "XBI", "VNQ", "EEM", "EFA", "FXI", "EWZ",
    # Empresas grandes y líquidas de varios sectores (listadas antes de 2016)
    "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "TSLA", "NFLX", "INTC", "AMD", "CSCO", "ORCL", "IBM", "JPM", "BAC",
    "WFC", "GS", "MS", "C", "V", "MA", "XOM", "CVX", "JNJ", "PFE", "UNH", "MRK", "PG", "KO", "PEP", "WMT", "HD",
    "COST", "MCD", "NKE", "SBUX", "DIS", "T", "VZ", "CAT", "DE", "BA", "GE", "MMM", "F", "GM", "FCX", "SCCO", "NEM",
]
EMPRESAS = UNIVERSO[UNIVERSO.index("AAPL"):]  # las que publican resultados cada trimestre
IMPULSO = ["r20", "r60", "mom12", "dist_max52", "tendencia50", "rank_r20", "rank_r60", "rel_spy20"]
REVERSION = ["r1", "r5", "hueco", "cierre_extremo", "rank_r1"]
RIESGO = ["volumen", "vol_regimen", "cierre_extremo", "amplitud"]
MERCADO = ["amplitud", "spy_r5", "rel_spy20"]
RASGOS = list(dict.fromkeys([*IMPULSO, *REVERSION, *RIESGO, *MERCADO]))
CONJUNTOS = {"todo": RASGOS, "impulso": IMPULSO, "reversión": REVERSION, "volumen y riesgo": RIESGO,
             "mercado": MERCADO}


def tabla(barras: pd.DataFrame) -> pd.DataFrame:
    """barras diarias (symbol, timestamp, open, high, low, close, volume) → una fila por activo y día con los rasgos
    al cierre de ese día y los resultados R_<plazo> (de la apertura siguiente al cierre h sesiones después)."""
    b = barras.assign(fecha=pd.to_datetime(barras.timestamp, utc=True).dt.tz_convert(intradia.ZONA).dt.normalize()
                      .dt.tz_localize(None))
    piv = {c: b.pivot_table(index="fecha", columns="symbol", values=c) for c in ("open", "high", "low", "close", "volume")}
    o, h, lo, c, v = (piv[k] for k in ("open", "high", "low", "close", "volume"))
    r1 = c.pct_change(fill_method=None)
    vol = r1.rolling(20, min_periods=15).std()

    def n(x, dias):
        return x / (vol * np.sqrt(dias))

    def rango(x):
        return x.rank(axis=1, pct=True) - 0.5

    r5, r20, r60 = (c.pct_change(k, fill_method=None) for k in (5, 20, 60))
    spy5 = r5["SPY"] / (vol["SPY"] * np.sqrt(5))
    sube = r1.gt(0).sum(axis=1) / r1.notna().sum(axis=1).replace(0, np.nan) - 0.5
    f = {
        "r1": n(r1, 1), "r5": n(r5, 5), "r20": n(r20, 20), "r60": n(r60, 60),
        "mom12": n(c.shift(20) / c.shift(250) - 1, 230),
        "dist_max52": (c / c.rolling(250, min_periods=120).max() - 1) / vol,
        "tendencia50": (c / c.rolling(50, min_periods=40).mean() - 1) / vol,
        "rank_r1": rango(r1), "rank_r20": rango(r20), "rank_r60": rango(r60),
        "rel_spy20": n(r20.sub(r20["SPY"], axis=0), 20),
        "hueco": (o / c.shift(1) - 1) / vol,
        "cierre_extremo": ((c - lo) / (h - lo).replace(0, np.nan) - 0.5) * 2,
        "volumen": np.log(v / v.rolling(20, min_periods=15).mean()),
        "vol_regimen": np.log(vol.rolling(250, min_periods=60).median() / vol),
        "amplitud": pd.DataFrame({k: sube for k in c.columns}),
        "spy_r5": pd.DataFrame({k: spy5 for k in c.columns}),
        "sigma": vol,
        "cierre": c,
    }
    for nombre, k in PLAZOS.items():
        f[f"R_{nombre}"] = c.shift(-k) / o.shift(-1) - 1
    largo = pd.concat(f, axis=1).stack(future_stack=True)
    largo.index.names = ["fecha", "activo"]
    x = largo.reset_index()
    x = x.loc[x.cierre.notna()].drop(columns="cierre")
    x[RASGOS] = x[RASGOS].astype(float).replace([np.inf, -np.inf], np.nan).clip(-gm.TOPE, gm.TOPE).fillna(0.0)
    return x.loc[np.isfinite(x.sigma) & (x.sigma > 0)].reset_index(drop=True)


def datos(x: pd.DataFrame) -> gm.Datos:
    """La tabla en la forma del gimnasio. Media y desvío de los rasgos solo con el tramo de aprendizaje."""
    x = x.sort_values(["fecha", "activo"]).reset_index(drop=True)
    fecha = pd.to_datetime(x.fecha)
    m = x[RASGOS].to_numpy(float)
    aprende = (fecha < gm.CORTE).to_numpy()
    mu, sd = m[aprende].mean(0), m[aprende].std(0)
    sd = np.where(sd > 0, sd, 1.0)
    F = np.clip((m - mu) / sd, -gm.TOPE, gm.TOPE).astype(np.float32)
    sigma = x.sigma.to_numpy(float)
    R = np.column_stack([x[f"R_{k}"].to_numpy(float) for k in PLAZOS])
    E = np.column_stack([sigma * np.sqrt(k) for k in PLAZOS.values()])
    Y = np.clip(R / E, -gm.TOPE, gm.TOPE)
    Y[~np.isfinite(Y)] = np.nan
    fechas, sesion = np.unique(fecha.to_numpy(), return_inverse=True)
    activos, activo = np.unique(x.activo.to_numpy(), return_inverse=True)
    costo = x.activo.map(intradia.costo_ida_vuelta).to_numpy(float)
    orden = np.argsort(sesion, kind="stable")
    cortes = np.searchsorted(sesion[orden], np.arange(len(fechas) + 1))
    filas = [orden[cortes[i]:cortes[i + 1]] for i in range(len(fechas))]
    return gm.Datos(F, Y, R, E, costo, sesion, activo, fechas, list(activos), list(RASGOS), filas,
                    list(PLAZOS), np.array(list(PLAZOS.values())), CONJUNTOS)
