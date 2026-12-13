"""Selección experimental de una posición larga o efectivo por turno NYSE."""

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

from probable.g01 import DURACION, ET, sesion_regular

TURNOS = ("10:00", "13:00")
RASGOS = ["impulso", "rango", "ubicacion", "vol_rel", "tarde"]
COSTO_POR_LADO = 0.0005
PLAZO = pd.Timedelta(hours=2)


def muestras(barras):
    """Las dos velas conocidas determinan la elegibilidad, incluso sin precios futuros."""
    b = sesion_regular(barras)
    if b.timestamp.duplicated().any():
        raise ValueError("Barras duplicadas dentro de una sesión")
    precio = b[["open", "high", "low", "close"]].to_numpy()
    if (
        not np.isfinite(precio).all()
        or (precio <= 0).any()
        or (b.low > b[["open", "close", "high"]].min(axis=1)).any()
        or (b.high < b[["open", "close"]].max(axis=1)).any()
        or not np.isfinite(b.volume).all()
        or (b.volume < 0).any()
    ):
        raise ValueError("Precio o volumen inválido")
    p = b.set_index("timestamp")
    partes = []
    for turno in TURNOS:
        actual = p.loc[p.disponible_desde.dt.tz_convert(ET).dt.strftime("%H:%M") == turno].copy()
        anterior = p.reindex(actual.index - DURACION).set_axis(actual.index)
        alto = np.maximum(anterior.high, actual.high)
        bajo = np.minimum(anterior.low, actual.low)
        volumen = anterior.volume + actual.volume
        base = volumen.shift().rolling(20, min_periods=20).median()
        x = pd.DataFrame(index=actual.index)
        x["impulso"] = actual.close / anterior.open - 1
        x["rango"] = alto / bajo - 1
        x["ubicacion"] = (actual.close - bajo) / (alto - bajo).where(alto > bajo)
        x["ubicacion"] = x.ubicacion.mask(alto == bajo, 0.5)
        x["vol_rel"] = np.log1p(volumen / base.where(base > 0))
        x["tarde"] = float(turno == "13:00")
        x["decision"] = actual.disponible_desde
        x["entrada"] = x.decision + DURACION
        x["salida"] = x.entrada + PLAZO
        x = x.loc[x.salida < actual.cierre_sesion].dropna(subset=RASGOS)
        compra, venta = (p.open.reindex(x[k]).to_numpy() for k in ("entrada", "salida"))
        x["bruto"] = venta / compra - 1
        x["neto"] = venta * (1 - COSTO_POR_LADO) / (compra * (1 + COSTO_POR_LADO)) - 1
        partes.append(x)
    return pd.concat(partes).set_index("decision").sort_index()


def entrenar(historial, objetivo="neto", variables=None):
    """Ajuste fijo por activo, con objetivo configurable y estandarización del pasado."""
    campos = RASGOS if variables is None else list(variables)
    modelos = {}
    for activo, filas in historial.groupby("activo", sort=True):
        f = filas.dropna(subset=[objetivo])
        if len(f) < 250:
            continue
        escala = StandardScaler().fit(f[campos])
        ajuste = Ridge(alpha=100).fit(escala.transform(f[campos]), f[objetivo])
        modelos[activo] = {
            "media": escala.mean_.tolist(),
            "escala": escala.scale_.tolist(),
            "pesos": ajuste.coef_.tolist(),
            "constante": float(ajuste.intercept_),
            "ventanas": len(f),
        }
        if variables is not None:
            modelos[activo]["variables"] = campos
    return modelos


def puntuar(filas, modelos):
    partes = []
    for activo, f in filas.groupby("activo", sort=True):
        if activo not in modelos:
            continue
        m = modelos[activo]
        z = (f[m.get("variables", RASGOS)].to_numpy() - m["media"]) / m["escala"]
        partes.append(f.assign(estimado=z @ m["pesos"] + m["constante"]))
    if not partes:
        return filas.iloc[:0].assign(estimado=np.nan)
    return pd.concat(partes).sort_index()


def seleccionar(puntuadas):
    """Una decisión por turno. Los empates favorecen al primer símbolo alfabético."""
    orden = puntuadas.reset_index().sort_values(
        ["decision", "estimado", "activo"], ascending=[True, False, True]
    )
    mejor = orden.drop_duplicates("decision").set_index("decision").copy()
    mejor["accion"] = np.where(mejor.estimado > 0, "abrir_simulado", "esperar")
    return mejor
