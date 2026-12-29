"""Laboratorio de simulaciones: muchas estrategias simples sobre los mismos datos y costos.

Reglas en investigacion/Laboratorio.md. Funciones puras: reciben barras de 15 minutos ya
filtradas a la sesión regular (g01.sesion_regular) y nunca leen la red ni la prueba final.

Convención anti-futuro: una señal solo usa barras cerradas antes de la decisión. La entrada es
la apertura de la barra siguiente y la salida, la apertura (o el cierre de sesión) indicada.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from probable import blood

# Costo por lado en fracción: medio diferencial SIP p90 medido en la caché de G01 v2 + 0,5 pb de
# deslizamiento. Conservador a propósito: la mediana es la mitad o menos.
DIFERENCIAL_P90_PB = {"SPY": 0.53, "QQQ": 0.90, "IWM": 1.02, "DIA": 1.30, "XLF": 4.26,
                      "XLK": 2.11, "XLE": 2.33, "XLV": 1.39, "TLT": 1.09, "GLD": 1.04}
DESLIZAMIENTO_PB = 0.5
FRANJAS_INTRADIA = tuple(f"{h:02d}:{m:02d}" for h in range(9, 14) for m in (0, 15, 30, 45)
                         if "09:45" <= f"{h:02d}:{m:02d}" <= "13:45")  # decisiones 10:00–14:00 ET


def costo_lado(activo: str) -> float:
    return (DIFERENCIAL_P90_PB[activo] / 2 + DESLIZAMIENTO_PB) / 1e4


def diario(b: pd.DataFrame) -> pd.DataFrame:
    """Una fila por sesión: apertura, cierre, índices de la primera y última barra, e
    indicadores calculados solo con datos hasta esa sesión inclusive."""
    if "sintetica" in b and b.sintetica.fillna(True).any():
        raise ValueError("LAB-1 no admite velas sintéticas")
    if "volume" in b and "trade_count" in b and ((b.volume == 0) & (b.trade_count == 0)).any():
        raise ValueError("Posible relleno antiguo de LAB-1")
    if "timestamp" in b:
        if b.timestamp.duplicated().any() or not b.timestamp.is_monotonic_increasing:
            raise ValueError("Barras desordenadas o duplicadas")
        if "cierre_sesion" in b:
            salto = b.groupby("sesion").timestamp.diff().dropna()
            fin = b.groupby("sesion").tail(1)
            apertura = b.groupby("sesion").head(1)
            if (not salto.eq(pd.Timedelta(minutes=15)).all()
                    or not (fin.timestamp + pd.Timedelta(minutes=15)).eq(fin.cierre_sesion).all()
                    or not apertura.franja.eq("09:30").all()):
                raise ValueError("Sesión incompleta de LAB-1. Auditar el archivo antes de simular")
    b = b.reset_index(drop=True)
    g = b.assign(i=b.index).groupby("sesion", sort=True)
    d = pd.DataFrame({"apertura": g["open"].first(), "cierre": g["close"].last(),
                      "maximo": g["high"].max(), "minimo": g["low"].min(),
                      "i_ini": g["i"].first(), "i_fin": g["i"].last()})
    r = d["cierre"].pct_change()
    d["r"] = r
    d["sigma20"] = r.rolling(20, min_periods=20).std()
    d["z"] = r / d["sigma20"].shift(1)
    d["sma200"] = d["cierre"].rolling(200, min_periods=200).mean()
    d["tendencia"] = d["cierre"] > d["sma200"]
    d["vol_baja"] = d["sigma20"] <= d["sigma20"].rolling(252, min_periods=126).median()
    sube = r.clip(lower=0).rolling(2).mean()
    baja = (-r.clip(upper=0)).rolling(2).mean()
    d["rsi2"] = 100 * sube / (sube + baja)
    d["rango20"] = ((d["maximo"] - d["minimo"]) / d["cierre"]).rolling(20, min_periods=20).mean()
    return d


@dataclass(frozen=True)
class Estrategia:
    """Definición declarativa.

    familia 'diaria': señal al cierre de la sesión, entra en la apertura siguiente y sale en la
    apertura `dias` sesiones después. familia 'intradia': compra cuando la caída desde la
    apertura supera k veces el rango diario medio previo; sale al cierre de la sesión."""
    nombre: str
    familia: str
    senal: str  # 'z' (z < -k), 'rsi2' (rsi2 < k) o 'caida' (intradía)
    k: float
    dias: int = 1
    filtro: str = "ninguno"  # 'ninguno', 'tendencia' o 'vol_baja'


def catalogo() -> list[Estrategia]:
    """Primera tanda, fijada antes de ver resultados: 24 estrategias."""
    out = []
    for f in ("ninguno", "tendencia", "vol_baja"):
        for k in (1.5, 2.0):
            for dias in (1, 3):
                out.append(Estrategia(f"rev_z{k}_d{dias}_{f}", "diaria", "z", k, dias, f))
        for dias in (1, 3):
            out.append(Estrategia(f"rsi2_10_d{dias}_{f}", "diaria", "rsi2", 10, dias, f))
        for k in (0.5, 0.75):
            out.append(Estrategia(f"intra_caida{k}_{f}", "intradia", "caida", k, 0, f))
    return out


def operaciones(est: Estrategia, b: pd.DataFrame, d: pd.DataFrame, activo: str) -> pd.DataFrame:
    """Simula la estrategia en un activo. Devuelve una fila por operación con r neto."""
    b = b.reset_index(drop=True)
    c = costo_lado(activo)
    filas = []
    filtro = (pd.Series(True, index=d.index) if est.filtro == "ninguno"
              else d[est.filtro].astype("boolean").fillna(False).astype(bool))

    if est.familia == "diaria":
        senal = (d["z"] < -est.k) if est.senal == "z" else (d["rsi2"] < est.k)
        senal = (senal.fillna(False) & filtro).to_numpy()
        libre_desde = -1
        for k in np.flatnonzero(senal):
            if k <= libre_desde or k + 1 + est.dias >= len(d):
                continue
            ent, sal = d.iloc[k + 1], d.iloc[k + 1 + est.dias]
            filas.append((d.index[k], b.at[int(ent["i_ini"]), "timestamp"],
                          b.at[int(sal["i_ini"]), "timestamp"], ent["apertura"], sal["apertura"]))
            libre_desde = k + est.dias
    else:
        rango_prev = d["rango20"].shift(1)
        filtro_prev = filtro.shift(1, fill_value=False)
        for s in d.index:
            if not filtro_prev.at[s] or pd.isna(rango_prev.at[s]):
                continue
            ses = b.loc[int(d.at[s, "i_ini"]):int(d.at[s, "i_fin"])]
            umbral = ses["open"].iloc[0] * (1 - est.k * rango_prev.at[s])
            disparo = ses.iloc[:-1]
            disparo = disparo[disparo["franja"].isin(FRANJAS_INTRADIA)
                              & (disparo["close"] < umbral)]
            if disparo.empty:
                continue
            i = disparo.index[0]
            filas.append((s, b.at[i + 1, "timestamp"],
                          ses["timestamp"].iloc[-1] + pd.Timedelta("15min"),
                          b.at[i + 1, "open"], ses["close"].iloc[-1]))
    op = pd.DataFrame(filas, columns=["sesion", "entrada_t", "salida_t", "entrada", "salida"])
    op["activo"], op["estrategia"] = activo, est.nombre
    op["r"] = op["salida"] * (1 - c) / (op["entrada"] * (1 + c)) - 1
    return op


def referencia(est: Estrategia, d: pd.DataFrame) -> float:
    """Rendimiento medio bruto de mantener el activo en la misma ventana en todas las sesiones
    del periodo: la deriva que la estrategia debe superar."""
    if est.familia == "diaria":
        a = d["apertura"].to_numpy()
        return float(np.nanmean(a[est.dias:] / a[:-est.dias] - 1))
    return float((d["cierre"] / d["apertura"] - 1).mean())


LOTE_REMUESTREO = 250  # repeticiones por producto de matrices: acota la memoria


def _remuestrear(x: np.ndarray, rng: np.random.Generator, n_rep: int, p: float) -> np.ndarray:
    """Repetición × columna: suma de `x` (sesión × columna) en las sesiones que sortea el bootstrap por bloques.

    Cada repetición se resume en cuántas veces sale cada sesión; así las sumas de un lote son un producto de matrices.
    Con Blood compilado lo hace Blood, con el mismo sorteo."""
    rapido = blood.remuestreo(x, rng, n_rep, p)
    if rapido is not None:
        return rapido
    n, out = len(x), np.empty((n_rep, x.shape[1]))
    for desde in range(0, n_rep, LOTE_REMUESTREO):
        veces = np.empty((min(LOTE_REMUESTREO, n_rep - desde), n))
        for fila in veces:
            nuevo = rng.random(n) < p
            nuevo[0] = True
            inicio = np.where(nuevo, rng.integers(n, size=n), 0)
            tramo = np.maximum.accumulate(np.where(nuevo, np.arange(n), 0))
            fila[:] = np.bincount((inicio[tramo] + np.arange(n) - tramo) % n, minlength=n)
        out[desde:desde + len(veces)] = veces @ x
    return out


def bootstrap_max_t(excesos: pd.DataFrame, n_rep: int = 2000, bloque: float = 5.0,
                    semilla: int = 20261208) -> pd.DataFrame:
    """Control de comparaciones múltiples: Reality Check de White con max-t, en un paso.

    excesos: columnas estrategia, sesion, x (exceso por operación). Remuestrea sesiones con
    bootstrap estacionario (bloques de media `bloque` sesiones), centra cada estrategia y
    compara su t con la distribución del t máximo de todas. Devuelve t, p bruto, p ajustado
    (Reality Check) y p_spa (SPA consistente de Hansen, 2005)."""
    sesiones = np.sort(excesos["sesion"].unique())
    nombres = sorted(excesos["estrategia"].unique())
    idx = {s: k for k, s in enumerate(sesiones)}
    suma = np.zeros((len(sesiones), len(nombres)))
    cuenta = np.zeros_like(suma)
    for j, (_, g) in enumerate(excesos.groupby("estrategia", sort=True)):
        k = g["sesion"].map(idx).to_numpy()
        np.add.at(suma[:, j], k, g["x"].to_numpy())
        np.add.at(cuenta[:, j], k, 1)
    media = suma.sum(0) / cuenta.sum(0)

    rng = np.random.default_rng(semilla)
    n = len(sesiones)
    sumas = _remuestrear(np.hstack([suma, cuenta]), rng, n_rep, 1 / bloque)
    sb, cb = sumas[:, :len(nombres)], sumas[:, len(nombres):]
    medias_b = sb / np.where(cb > 0, cb, np.nan)
    ee = np.nanstd(medias_b, axis=0)
    t = media / ee
    t_b = (medias_b - media) / ee
    max_b = np.nanmax(t_b, axis=1)
    p_aj = np.array([(max_b >= tj).mean() for tj in t])
    p_bruto = np.array([(t_b[:, j] >= t[j]).mean() for j in range(len(nombres))])
    # SPA consistente de Hansen (2005): las estrategias claramente malas (t < −√(2·ln ln n)) no
    # se recentran, así que no inflan el máximo. Es menos conservador que el Reality Check
    # cuando el catálogo incluye muchas variantes pésimas, y sigue controlando el error global.
    umbral = -np.sqrt(2 * np.log(np.log(max(n, 16))))
    centro = np.where(t >= umbral, media, 0.0)
    max_spa = np.nanmax((medias_b - centro) / ee, axis=1)
    p_spa = np.array([(np.maximum(max_spa, 0) >= max(tj, 0)).mean() for tj in t])
    return pd.DataFrame({"estrategia": nombres, "media": media, "t": t, "p_bruto": p_bruto,
                         "p_ajustado": p_aj, "p_spa": p_spa, "operaciones": cuenta.sum(0).astype(int)})
