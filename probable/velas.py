"""Rasgos de gráfico y volumen para el autoaprendiz (LAB-54, protocolo en investigacion/LAB54.md).

Funciones puras sobre barras de 15 minutos de UN activo (columnas de Alpaca: timestamp, open, high, low, close,
volume, trade_count, vwap). Una fila por (sesión, franja de decisión) con rasgos calculados SOLO con velas ya cerradas
al cierre de la vela de decisión, y el resultado a 2 horas (8 velas) si ya maduró. Lo mismo sirve para el
laboratorio (SIP 2016–2024) y para el vivo (desde el 2026-12-09), para que el modelo vea lo mismo en los dos.

Escalas: los rendimientos se dividen por la desviación típica de los rendimientos de 15 min de las sesiones
previas (hasta 20, mínimo 3), y el volumen se compara con la mediana de la misma franja en esas sesiones."""

from __future__ import annotations

import numpy as np
import pandas as pd

from probable import intradia

# Velas de decisión: cierran a :15 o :45 de Nueva York, que es lo que la nube ya tiene en sus corridas de :35 y :05
# (Alpaca entrega SIP con 15–20 min de retraso). La ventana de 2 h de la franja 16 termina a las 15:45.
FRANJAS = (2, 4, 6, 8, 10, 12, 14, 16)
PREVIAS, MIN_PREVIAS = 20, 3
TOPE = 5.0

PRECIO = ["r1", "r4", "ap", "gap", "pos", "dvwap"]
VELA_VOL = ["cuerpo", "mecha_sup", "mecha_inf", "cuerpo4", "vrel", "vrel_dia", "flujo", "rango", "tamano", "cuerpo_x_vol"]
MERCADO = ["spy_ap", "amplitud", "rel_spy"]
CONTEXTO = [f"f{k}" for k in FRANJAS[1:]] + ["fed", "noticias"]
TODOS = PRECIO + VELA_VOL + MERCADO + CONTEXTO

NOMBRES = {
    "r1": "lo que se movió la última vela", "r4": "lo que se movió la última hora", "ap": "lo que va del día",
    "gap": "el salto de la apertura", "pos": "dónde está dentro del rango del día", "dvwap": "distancia al precio medio del día (VWAP)",
    "cuerpo": "cuerpo de la última vela (verde +, roja −)", "mecha_sup": "mecha de arriba (rechazo arriba)",
    "mecha_inf": "mecha de abajo (rechazo abajo)", "cuerpo4": "vela de la última hora", "vrel": "volumen de la vela frente a lo normal",
    "vrel_dia": "volumen acumulado del día frente a lo normal", "flujo": "presión compradora/vendedora pesada por volumen",
    "rango": "tamaño de la vela frente a lo normal", "tamano": "tamaño medio de cada operación (manos grandes)",
    "cuerpo_x_vol": "vela confirmada por volumen", "spy_ap": "lo que va del día del mercado (SPY)",
    "amplitud": "cuántos activos suben hoy", "rel_spy": "fuerza frente al mercado", "fed": "día de la Fed antes del anuncio",
    "noticias": "puntaje de noticias leídas", **{f"f{k}": f"hora de la vela {k}" for k in FRANJAS[1:]},
}


def _sesion(barras: pd.DataFrame) -> pd.DataFrame:
    d = barras.copy()
    t = pd.to_datetime(d["timestamp"], utc=True).dt.tz_convert(intradia.ZONA)
    m = t.dt.hour * 60 + t.dt.minute - (9 * 60 + 30)
    d = d.assign(inicio=t, fecha=t.dt.normalize().dt.tz_localize(None), franja=m // 15)
    d = d.loc[(m >= 0) & (m < 390) & (m % 15 == 0)].sort_values("inicio").drop_duplicates("inicio")
    for c in ("vwap", "trade_count"):
        if c not in d:
            d[c] = np.nan
    return d.reset_index(drop=True)


def _mediana_previa(d: pd.DataFrame, col: str) -> pd.Series:
    """Mediana de `col` en la misma franja de las sesiones previas (hasta PREVIAS, mínimo MIN_PREVIAS)."""
    p = d.pivot_table(index="fecha", columns="franja", values=col, aggfunc="last")
    med = p.shift(1).rolling(PREVIAS, min_periods=MIN_PREVIAS).median()
    s = med.stack()
    return pd.Series(s.reindex(pd.MultiIndex.from_arrays([d.fecha, d.franja])).to_numpy(), index=d.index)


def rasgos_activo(barras: pd.DataFrame, activo: str) -> pd.DataFrame:
    """Rasgos propios del activo en las franjas de decisión, con el resultado a 2 h (NaN si no maduró)."""
    d = _sesion(barras)
    if d.empty:
        return pd.DataFrame(columns=["activo", "fecha", "franja", "inicio", "decision", "fin", "close", "r"] + PRECIO + VELA_VOL)
    g = d.groupby("fecha")
    d["o0"] = g["open"].transform("first")
    d["hi"] = g["high"].cummax()
    d["lo"] = g["low"].cummin()
    vw = d["vwap"].where(d["vwap"] > 0, (d.high + d.low + d.close) / 3)
    d["cumvol"] = g["volume"].cumsum()
    d["vwap_ses"] = (vw * d.volume).groupby(d.fecha).cumsum() / d.cumvol.replace(0, np.nan)
    cierre_dia = g["close"].last()
    d["previo"] = d.fecha.map(cierre_dia.shift(1))
    d["c1"] = g["close"].shift(1)
    d["c4"] = g["close"].shift(4)
    d["o4"] = g["open"].shift(3)
    d["h4"] = g["high"].transform(lambda s: s.rolling(4, min_periods=1).max())
    d["l4"] = g["low"].transform(lambda s: s.rolling(4, min_periods=1).min())
    # Escala: desviación de los rendimientos de 15 min de las sesiones previas.
    ret = np.log(d.close / d.c1.fillna(d.open))
    ss = (ret ** 2).groupby(d.fecha).sum()
    n = ret.groupby(d.fecha).count()
    esc = np.sqrt(ss.shift(1).rolling(PREVIAS, min_periods=MIN_PREVIAS).sum() / n.shift(1).rolling(PREVIAS, min_periods=MIN_PREVIAS).sum())
    d["esc"] = d.fecha.map(esc)
    amplitud = (d.high - d.low)
    d["cuerpo"] = ((d.close - d.open) / amplitud.replace(0, np.nan)).fillna(0.0)
    d["mecha_sup"] = ((d.high - d[["open", "close"]].max(axis=1)) / amplitud.replace(0, np.nan)).fillna(0.0)
    d["mecha_inf"] = ((d[["open", "close"]].min(axis=1) - d.low) / amplitud.replace(0, np.nan)).fillna(0.0)
    d["flujo"] = (d.cuerpo * d.volume).groupby(d.fecha).cumsum() / d.cumvol.replace(0, np.nan)
    d["rango_abs"] = amplitud
    d["tam_abs"] = d.volume / d.trade_count.replace(0, np.nan)
    med_vol, med_cum = _mediana_previa(d, "volume"), _mediana_previa(d, "cumvol")
    med_rango, med_tam = _mediana_previa(d, "rango_abs"), _mediana_previa(d, "tam_abs")
    with np.errstate(divide="ignore", invalid="ignore"):
        d["vrel"] = np.log(d.volume / med_vol)
        d["vrel_dia"] = np.log(d.cumvol / med_cum)
        d["rango"] = np.log(amplitud / med_rango)
        d["tamano"] = np.log(d.tam_abs / med_tam)
    # Resultado: cierre 8 velas después, en la misma sesión y sin huecos.
    d["futuro"] = g["close"].shift(-intradia.BARRAS)
    d["franja_fin"] = g["franja"].shift(-intradia.BARRAS)
    x = d.loc[d.franja.isin(FRANJAS)].copy()
    k = x.franja + 1
    x["r1"] = np.log(x.close / x.c1) / x.esc
    x["r4"] = np.log(x.close / x.c4.fillna(x.o0)) / (2 * x.esc)
    x["ap"] = np.log(x.close / x.o0) / (x.esc * np.sqrt(k))
    x["gap"] = np.log(x.o0 / x.previo) / (x.esc * np.sqrt(26))
    x["pos"] = ((x.close - x.lo) / (x.hi - x.lo).replace(0, np.nan)).fillna(0.5) - 0.5
    x["dvwap"] = np.log(x.close / x.vwap_ses) / (x.esc * np.sqrt(k))
    x["cuerpo4"] = ((x.close - x.o4.fillna(x.o0)) / (x.h4 - x.l4).replace(0, np.nan)).fillna(0.0)
    x["cuerpo_x_vol"] = x.cuerpo * x.vrel.clip(-2, 2).fillna(0.0)
    maduro = (x.franja_fin - x.franja) == intradia.BARRAS
    x["r"] = np.where(maduro, x.futuro / x.close - 1, np.nan)
    x["decision"] = x.inicio + intradia.VELA
    x["fin"] = x.decision + intradia.HORIZONTE
    x["activo"] = activo
    cols = PRECIO + VELA_VOL
    x[cols] = x[cols].replace([np.inf, -np.inf], np.nan).fillna(0.0).clip(-TOPE, TOPE)
    x = x.loc[x.esc.notna() & (x.esc > 0)]
    return x[["activo", "fecha", "franja", "inicio", "decision", "fin", "close", "r"] + cols].reset_index(drop=True)


def con_mercado(x: pd.DataFrame, fed: set | None = None) -> pd.DataFrame:
    """Rasgos del conjunto en el mismo instante (todos con velas cerradas a la misma hora) y contexto.
    `noticias` queda en 0: solo el vivo la llena (con lo leído antes de cada decisión)."""
    if x.empty:
        return x.assign(**{c: pd.Series(dtype=float) for c in MERCADO + CONTEXTO})
    clave = ["fecha", "franja"]
    spy = x.loc[x.activo == "SPY", clave + ["ap"]].rename(columns={"ap": "spy_ap"})
    amp = x.groupby(clave)["ap"].apply(lambda s: float(np.sign(s).mean())).rename("amplitud").reset_index()
    x = x.merge(spy, on=clave, how="left").merge(amp, on=clave, how="left")
    x["spy_ap"] = x.spy_ap.fillna(0.0)
    x["rel_spy"] = (x.ap - x.spy_ap).clip(-TOPE, TOPE)
    for k in FRANJAS[1:]:
        x[f"f{k}"] = (x.franja == k).astype(float)
    fed = fed or set()
    x["fed"] = [float(i.date() in fed and (i + intradia.VELA).hour < 14) for i in x.inicio]
    x["noticias"] = 0.0
    return x
