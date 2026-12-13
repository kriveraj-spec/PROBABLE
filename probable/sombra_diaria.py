"""Simulación local con diarios de fecha fiable. Se supone que el pronóstico y el cierre
estaban disponibles al terminar la sesión. No se reconstruye la hora de publicación.
"""

from collections import defaultdict
from datetime import date
from functools import lru_cache
from numbers import Real

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal

from probable import cuenta
from probable.direccion import Modelo

INICIO = "2026-12-14"


@lru_cache(maxsize=16)
def _sesiones(inicio, fin):
    return tuple(mcal.get_calendar("NYSE").valid_days(inicio, fin, tz=None))


def _panel(cierres, activos):
    if not isinstance(cierres.index, pd.DatetimeIndex) or cierres.index.tz is not None:
        raise ValueError("Se esperan fechas NYSE sin zona horaria")
    if cierres.index.hasnans or cierres.columns.has_duplicates or not activos <= set(cierres):
        raise ValueError("Faltan fechas o hay activos ausentes o duplicados")
    panel = cierres.loc[cierres.index >= INICIO, sorted(activos)]
    dias = panel.index
    if dias.empty:
        raise ValueError("No hay cierres para las decisiones del diario")
    if tuple(dias) != _sesiones(dias.min(), dias.max()):
        raise ValueError("Se requieren sesiones NYSE completas, únicas y en orden")
    if any(t.kind not in "iuf" for t in panel.dtypes):
        raise ValueError("Los cierres deben ser numéricos")
    precios = panel.to_numpy(dtype=float, na_value=np.nan)
    if not np.isfinite(precios).all() or (precios <= 0).any():
        raise ValueError("Cierre ausente o inválido")
    return panel


def _fraccion(x):
    if isinstance(x, bool) or not isinstance(x, Real) or not 0 <= x <= 1:
        raise ValueError("Tamaño o probabilidad fuera de rango")
    return float(x)


def reproducir(diario: list[dict], cierres: pd.DataFrame) -> list[dict]:
    """Reconstruye cada vencimiento desde los precios, sin confiar en resultados guardados.

    Por activo y horizonte aprende de la primera ventana con contexto y después de la
    primera que empiece al vencer la anterior o más tarde. Califica también las solapadas.
    """
    grupos = defaultdict(dict)
    for p in diario:
        fecha = p.get("fecha")
        if not isinstance(fecha, str) or date.fromisoformat(fecha).isoformat() != fecha:
            raise ValueError("Se requiere fecha AAAA-MM-DD")
        if fecha < INICIO:
            continue
        activo, h = p.get("activo"), p.get("h")
        if (
            not isinstance(activo, str)
            or not activo.strip()
            or type(h) is not int
            or h not in (1, 2, 5)
        ):
            raise ValueError("Activo u horizonte diario inválido")
        grupo = grupos[activo, h]
        if fecha in grupo:
            raise ValueError("Pronóstico duplicado")
        grupo[fecha] = (_fraccion(p.get("tamano")), _fraccion(p.get("p_sube")))
    if not grupos:
        return []
    panel = _panel(cierres, {a for a, _ in grupos})
    fechas = panel.index.strftime("%Y-%m-%d").tolist()
    filas = []
    for (activo, h), grupo in grupos.items():
        if grupo.keys() - set(fechas):
            raise ValueError("Pronóstico sin sesión de cierre")
        precios = panel[activo].to_numpy(dtype=float)
        modelo = Modelo()
        pendientes = {}
        libre = 0
        for i, fecha in enumerate(fechas):
            vencida = pendientes.pop(i, None)
            if vencida is not None:
                retorno = float(precios[i] / precios[i - h] - 1)
                vencida["retorno"] = retorno
                if vencida["prediccion"] is not None and i - h >= libre:
                    modelo.aprender(vencida["prediccion"], retorno)
                    vencida["aprende"] = True
                    libre = i
            if fecha not in grupo:
                continue
            base, referencia = grupo[fecha]
            pred = None
            if i >= h:
                contexto = int(np.sign(precios[i] - precios[i - h]))
                pred = modelo.predecir(contexto, referencia, 2 * cuenta.COSTO)
            fila = {
                "fecha": fecha,
                "activo": activo,
                "h": h,
                "tamano_base": base,
                "tamano": 0.0 if pred is not None and pred["dir"] == -1 else base,
                "prediccion": pred,
                "retorno": None,
                "aprende": False,
            }
            pendientes[i + h] = fila
            filas.append(fila)
    return sorted(filas, key=lambda f: (f["fecha"], f["activo"], f["h"]))


def comparar(cierres, filas, h=5) -> dict:
    """Compara SPY con los mismos costes, banda y ejecución en el cierre siguiente.

    A una sesión esa ejecución coincidiría con el vencimiento. Los días sin decisión
    se valoran las posiciones existentes sin inventar una nueva instrucción.
    """
    if type(h) is not int or h not in (2, 5):
        raise ValueError("La comparación económica requiere 2 o 5 sesiones")
    spy = [f for f in filas if f["activo"] == "SPY" and f["h"] == h and f["fecha"] >= INICIO]
    if not spy:
        return {}
    panel = _panel(cierres, {"SPY"})
    fechas = {f["fecha"] for f in spy}
    if len(fechas) != len(spy) or fechas - set(panel.index.strftime("%Y-%m-%d")):
        raise ValueError("Fecha duplicada o sin cierre de SPY")
    if any(_fraccion(f["tamano"]) > _fraccion(f["tamano_base"]) for f in spy):
        raise ValueError("La sombra no puede aumentar el tamaño base")

    def evaluar(campo):
        plan = [{"activo": "SPY", "h": h, "fecha": f["fecha"], "tamano": f[campo]} for f in spy]
        return cuenta.resumen(cuenta.simular(panel, plan, cuenta.politica_tamano, horizonte=h))

    return {"base": evaluar("tamano_base"), "sombra": evaluar("tamano")}
