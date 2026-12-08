"""LAB-2/3 exploratorio. Una decisión por sesión completa de NYSE. Solo diseño."""

from datetime import date

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal

from probable.g01 import ET
from probable.laboratorio import costo_lado

DESDE = date(2016, 1, 4)
HASTA = date(2021, 12, 31)
PASO = pd.Timedelta(minutes=15)
CALENTAMIENTO = 20


def calendario(inicio: date, fin: date) -> pd.DatetimeIndex:
    if not DESDE <= inicio <= fin <= HASTA:
        raise ValueError("solo se permite el periodo de diseño de 2016 a 2021")
    cal = mcal.get_calendar("NYSE").schedule(inicio, fin)
    completas = cal.market_close - cal.market_open == 26 * PASO
    return pd.DatetimeIndex(cal.loc[completas, "market_open"])


def preparar(barras, activo, inicio, fin, omitir_incompletas=False):
    """Exige las 9 velas de formación y los tres precios de ejecución por sesión.

    Con omitir_incompletas, una sesión a la que le falta alguna de esas barras se excluye
    entera (no se inventan precios) y queda anotada en preparar.omitidas."""
    aperturas = calendario(inicio, fin)
    if len(aperturas) <= CALENTAMIENTO:
        raise ValueError("faltan sesiones para el calentamiento")
    if "symbol" in barras and not barras.symbol.eq(activo).fillna(False).all():
        raise ValueError("activo incorrecto")
    if not isinstance(barras.timestamp.dtype, pd.DatetimeTZDtype):
        raise TypeError("timestamp requiere zona horaria")
    ts = barras.timestamp.dt.tz_convert("UTC")
    if ts.isna().any() or not ts.dt.tz_convert(ET).dt.date.between(inicio, fin).all():
        raise ValueError("fecha fuera del intervalo solicitado")
    if ts.duplicated().any():
        raise ValueError("timestamp duplicado")
    b = barras.set_index(ts)
    requeridas = [*range(9), 10, 14, 18]
    incompletas = pd.DatetimeIndex([])
    for i in requeridas:
        incompletas = incompletas.union((aperturas + i * PASO).difference(b.index) - i * PASO)
    preparar.omitidas = list(incompletas.tz_convert(ET).date)
    if omitir_incompletas and len(incompletas):
        aperturas = aperturas.difference(incompletas)
    sesiones = pd.Index(aperturas.tz_convert(ET).date, name="sesion")
    bloques = []
    for i in requeridas:
        marcas = aperturas + i * PASO
        faltan = marcas.difference(b.index)
        if len(faltan):
            raise ValueError(f"{activo}: falta barra requerida {faltan[0]}")
        campos = ["open", "high", "low", "close", "volume"] if i < 9 else ["open"]
        parte = b.loc[marcas, campos].astype(float).set_axis(sesiones)
        if not np.isfinite(parte.values).all() or (parte.open <= 0).any():
            raise ValueError("precio o volumen no válido")
        if (
            i < 9
            and (
                (parte.low <= 0)
                | (parte.volume <= 0)
                | (parte.low > parte[["open", "close"]].min(axis=1))
                | (parte.high < parte[["open", "close"]].max(axis=1))
            ).any()
        ):
            raise ValueError("vela inconsistente o sin volumen")
        bloques.append(parte)
    return aperturas, bloques


def senales(formacion):
    """Recibe exclusivamente las nueve barras cerradas hasta las 11:45 ET."""
    if len(formacion) != 9:
        raise ValueError("se necesitan nueve barras cerradas")
    actual = formacion[-1]
    c = actual.close
    volumen = actual.volume / actual.volume.shift(1).rolling(CALENTAMIENTO).median()
    cuerpo = (c - actual.open) >= 0.6 * (actual.high - actual.low)
    fuerte = cuerpo & (c > actual.open)
    salida = {}
    for n in (4, 8):
        previas = formacion[-n - 1 : -1]
        maximo = pd.concat([b.high for b in previas], axis=1).max(axis=1)
        cierres = pd.concat([b.close for b in previas] + [c], axis=1)
        cambios = cierres.diff(axis=1).iloc[:, 1:]
        avance = c - previas[0].close
        persistente = (avance > 0) & (cambios.gt(0).sum(axis=1) >= 0.75 * n)
        media = cierres.iloc[:, 1:].mean(axis=1)
        tendencia = (c > media) & (media > cierres.iloc[:, :-1].mean(axis=1))
        for regla, senal in (("persistencia", persistente), ("media", tendencia)):
            salida[f"L2_{regla}_{n}"] = senal
            salida[f"L2_{regla}_{n}_vol"] = senal & (volumen >= 1.5)
        ruptura = c > maximo
        for nombre, condicion in {
            "cierre": ruptura,
            "cuerpo": ruptura & fuerte,
            "vol": ruptura & (volumen >= 1.5),
            "ambos": ruptura & fuerte & (volumen >= 1.5),
            "recuperacion": (actual.low < previas[-1].low)
            & (c > previas[-1].high)
            & (c > cierres.iloc[:, :-1].max(axis=1))
            & fuerte,
        }.items():
            salida[f"L3_{nombre}_{n}"] = condicion
    return pd.DataFrame(salida), volumen


def simular(barras, activo, inicio=DESDE, fin=HASTA, omitir_incompletas=False):
    costo = costo_lado(activo)
    aperturas, bloques = preparar(barras, activo, inicio, fin, omitir_incompletas)
    reglas, volumen = senales(bloques[:9])
    entrada = bloques[9].open
    tablas = []
    for horas, salida in enumerate(bloques[10:], start=1):
        bruto = salida.open / entrada - 1
        neto = (1 + bruto) * (1 - costo) / (1 + costo) - 1
        for nombre, activa in reglas.items():
            tabla = pd.DataFrame(
                {
                    "activo": activo,
                    "estrategia": f"{nombre}_{horas}h",
                    "decision_t": aperturas + 9 * PASO,
                    "entrada_t": aperturas + 10 * PASO,
                    "salida_t": aperturas + (10 + 4 * horas) * PASO,
                    "vol_rel": volumen,
                    "operar": activa,
                    "referencia": neto,
                    "neto_todos_los_dias": neto,
                    "bruto_todos_los_dias": bruto,
                    "r": neto.where(activa, 0.0),
                    "r_doble": ((1 + bruto) * (1 - 2 * costo) / (1 + 2 * costo) - 1).where(
                        activa, 0.0
                    ),
                },
                index=reglas.index,
            )
            tablas.append(tabla.iloc[CALENTAMIENTO:])
    return pd.concat(tablas).reset_index()


def informe(detalle):
    """Días sin operación cuentan como cero. Referencia de igual frecuencia por activo."""
    g = detalle.groupby(["activo", "estrategia"], sort=True)
    tabla = g.agg(
        sesiones=("r", "size"),
        operaciones=("operar", "sum"),
        neto_diario=("r", "mean"),
        doble_costo=("r_doble", "mean"),
        todas=("referencia", "mean"),
    )
    tabla["control"] = tabla.todas * tabla.operaciones / tabla.sesiones
    tabla["exceso"] = tabla.neto_diario - tabla.control
    tabla["sin_mejor_dia"] = (g.r.sum() - g.r.max()) / (tabla.sesiones - 1).replace(0, np.nan)
    tabla["estado"] = np.where(tabla.operaciones == 0, "sin operaciones", "exploratorio")
    return tabla.reset_index()
