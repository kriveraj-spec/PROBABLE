"""Contraste prospectivo de LAB-62 con fuerzas archivadas y cierres de vigilancia ya disponibles."""

from __future__ import annotations

from collections import Counter
from datetime import date, datetime
from functools import lru_cache
from math import isfinite
from statistics import fmean

import pandas as pd

from herramientas.eventos_vivo import INDICES, _horario, _ny
from probable import calendario, intradia, monitor
from probable.cerebro_eventos import ANTES

ACTIVOS = {"fed": INDICES, "subasta": ("TLT",)}
MARCAS = ("sintetica", "sintetico", "simulado", "simulada")


@lru_cache(maxsize=256)
def _ventana(tipo: str, entrada: date, salida: date) -> tuple[pd.Timestamp, pd.Timestamp]:
    """LAB-44 usa los cierres de las franjas 17 y 16. LAB-50 permite subastas agrupadas."""
    cal = _horario(entrada, salida)
    if pd.Timestamp(entrada) not in cal.index or pd.Timestamp(salida) not in cal.index:
        raise ValueError("Fecha fuera de sesión")
    primero, ultimo = cal.market_close.iloc[0], cal.market_close.iloc[-1]
    if tipo == "fed":
        a = pd.Timestamp(datetime.combine(entrada, calendario.HORA_FOMC, calendario.NY))
        b = pd.Timestamp(datetime.combine(salida, calendario.HORA_FOMC, calendario.NY)) - intradia.VELA
        if len(cal) != 2 or a > primero or b > ultimo:
            raise ValueError("La ventana de la Fed no cabe en dos sesiones consecutivas")
        return a, b
    if len(cal) - 1 < ANTES:
        raise ValueError("La subasta exige al menos cinco sesiones")
    return primero, ultimo


def _validar(r: dict, corte: pd.Timestamp) -> tuple | None:
    """El límite se deriva del calendario, nunca se amplía con el declarado en el diario."""
    try:
        tipo = r["tipo"]
        activos = ACTIVOS[tipo]
        a, b = date.fromisoformat(r["entrada"]), date.fromisoformat(r["salida"])
        sello = _ny(r["hecho_en"])
        fuerza = r.get("fuerza")
        if (sello > corte or sello.date() != a or a < monitor.INICIO_VIGILANCIA or b <= a
                or any(r.get(k) for k in MARCAS) or r["activo"] != activos[0]
                or sorted(r["activos"]) != sorted(activos)
                or type(r["dir"]) is not int or r["dir"] != (1 if tipo == "fed" else -1)
                or r.get("fuerza_control") != 1.0 or isinstance(r["fuerza_control"], bool)
                or (fuerza is not None and (type(fuerza) not in (int, float) or not 0 <= fuerza <= 1))):
            return None
        inicio, fin = _ventana(tipo, a, b)
        if sello > inicio or _ny(r["limite"]) != inicio:
            return None
        return tipo, inicio, fin, fuerza
    except (KeyError, ValueError, TypeError, OverflowError):
        return None


def _cierres(barras: pd.DataFrame, corte: pd.Timestamp) -> dict:
    """Las barras de 15 min llevan la hora de apertura. Nunca elegir entre dos precios."""
    if barras.empty or not {"symbol", "timestamp", "close"} <= set(barras):
        return {}
    b = barras.loc[barras.symbol.isin((*INDICES, "TLT"))].copy()
    t = b.timestamp
    if not isinstance(t.dtype, pd.DatetimeTZDtype):
        texto = t.astype(str)
        zona = texto.str.contains(r"(?:Z|[+-]\d{2}:?\d{2})$")
        t = pd.to_datetime(texto.where(zona), format="ISO8601", utc=True, errors="coerce")
    b["fin"] = t + intradia.VELA
    ok = (b.fin <= corte) & ~b.duplicated(["symbol", "fin"], keep=False)
    for campo in MARCAS:
        if campo in b:
            ok &= b[campo].eq(False).fillna(False)
    return {(a, fin): p for a, fin, p in b.loc[ok, ["symbol", "fin", "close"]].itertuples(index=False, name=None)
            if type(p) in (int, float) and isfinite(p) and p > 0}


def _resumen(filas: list[tuple[float, float | None]]) -> dict:
    pares = [(n, f) for n, f in filas if f is not None]
    fuerza = fmean(f for _, f in pares) if pares else None
    control = fmean(n for n, _ in pares) if pares else None
    filtrado = fmean(n * f for n, f in pares) if pares else None
    return {"vencidos_con_precios": len(filas), "pares": len(pares), "fuerza_media": fuerza,
            "todos_pb": fmean(n for n, _ in filas) if filas else None,
            "control_pb": control, "filtro_pb": filtrado,
            "diferencia_igual_exposicion_pb": filtrado / fuerza - control if fuerza else None}


def evaluar(registros: list[dict], barras: pd.DataFrame, corte: pd.Timestamp) -> dict:
    """Compara cada evento una vez. Una fuerza ausente no equivale a decidir fuerza cero."""
    corte = _ny(corte)
    validos = [v for r in registros if (v := _validar(r, corte)) is not None]
    claves = Counter((tipo, inicio) for tipo, inicio, _, _ in validos)
    cierres = _cierres(barras, corte) if validos else {}
    filas = {t: [] for t in ACTIVOS}
    descartados = len(registros) - len(validos)
    pendientes = sin_precios = 0
    for tipo, inicio, fin, fuerza in validos:
        if claves[tipo, inicio] != 1:
            descartados += 1
            continue
        if fin > corte:
            pendientes += 1
            continue
        activos = ACTIVOS[tipo]
        if any((a, t) not in cierres for a in activos for t in (inicio, fin)):
            sin_precios += 1
            continue
        signo = 1 if tipo == "fed" else -1
        neto = fmean(signo * (cierres[a, fin] / cierres[a, inicio] - 1) - intradia.costo_ida_vuelta(a)
                     for a in activos)
        filas[tipo].append((1e4 * neto, fuerza))
    return {"registros": len(registros), "descartados": descartados, "pendientes": pendientes,
            "sin_precios": sin_precios, "total": _resumen(filas["fed"] + filas["subasta"]),
            **{t: _resumen(g) for t, g in filas.items()}}


def informe(registros: list[dict], barras: pd.DataFrame, corte: pd.Timestamp) -> str:
    x = evaluar(registros, barras, corte)
    total = x["total"]
    n = total["vencidos_con_precios"]
    lin = ["## Eventos vencidos · contraste de LAB-62", "",
           (f"De {x['registros']} registros, {x['descartados']} descartados y {x['pendientes']} pendientes. "
            f"Cierres completos en {n} de {n + x['sin_precios']} eventos vencidos. "
            f"Sin fuerza estimada en {n - total['pares']} de los {n} completos."), ""]
    if not n:
        return "\n".join([*lin, "Aún no hay eventos vencidos con todos sus precios."]) + "\n"
    lin += ["Neto simulado en pb por evento. Las últimas tres columnas usan únicamente los mismos pares.", "",
            "| Evento | Completos | Control todos | Pares | Fuerza media | Control pares | Filtro | Δ a igual exposición |",
            "|---|---|---|---|---|---|---|---|"]

    def pb(valor):
        return f"{valor:+.2f}" if valor is not None else "—"

    for tipo, nombre in (("fed", "Fed"), ("subasta", "Subastas"), ("total", "Total")):
        g = x[tipo]
        f = g["fuerza_media"]
        media = f"{f:.1%}" if f is not None else "—"
        lin.append(f"| {nombre} | {g['vencidos_con_precios']} | {pb(g['todos_pb'])} | {g['pares']} | "
                   f"{media} | {pb(g['control_pb'])} | {pb(g['filtro_pb'])} | {pb(g['diferencia_igual_exposicion_pb'])} |")
    lin += ["", ("El control toma el evento completo. El filtro usa la fuerza archivada. "
                 "Δ divide el neto filtrado por la fuerza media del grupo y resta el control pareado. "
                 "Sin exposición positiva no se calcula Δ. Comparación descriptiva, sin órdenes ni promoción automática.")]
    return "\n".join(lin) + "\n"
