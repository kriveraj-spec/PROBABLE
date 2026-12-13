"""Competidor de LAB-42 sin órdenes ni E/S. El aprendizaje se congela por sesión."""

from collections import defaultdict
from functools import lru_cache
from math import isclose, isfinite

import pandas as pd
import pandas_market_calendars as mcal

from probable import direccion, intradia
from probable.intradia import BARRAS, HORIZONTE, VELA, ZONA

AUTOR = "codex"
ENTRADA = "2026-12-14"
FRANJAS = (1, 5, 9, 13, 17)
ENTRENAMIENTO = (1, 9, 17)
TOLERANCIA = 2 * VELA


def _ny(valor):
    t = pd.Timestamp(valor)
    if pd.isna(t) or t.tzinfo is None:
        raise ValueError("Se requiere fecha y hora con zona horaria")
    return t.tz_convert(ZONA)


@lru_cache(maxsize=8)
def _sesiones(anio):
    cal = mcal.get_calendar("NYSE").schedule(f"{anio}-01-01", f"{anio}-12-31")
    return {a.date(): (a.tz_convert(ZONA), c.tz_convert(ZONA))
            for a, c in zip(cal.market_open, cal.market_close)}


def _ventanas(dia):
    sesion = _sesiones(dia.year).get(dia)
    if not sesion or dia.isoformat() < ENTRADA:
        return {}
    abre, cierra = sesion
    return {abre + f * VELA: f for f in FRANJAS if abre + (f + 1) * VELA + HORIZONTE <= cierra}


def _indice(filas, corte, apuestas=False):
    indice = {}
    for p in filas:
        a = p.get("activo")
        if not isinstance(a, str) or not a.strip() or "/" in a:
            continue
        if apuestas and p.get("autor") != AUTOR:
            continue
        i = _ny(p.get("inicio"))
        if i + VELA > corte or i.date().isoformat() < ENTRADA:
            continue
        if apuestas and _ny(p.get("hecho_en")) > corte:
            continue
        if (a, i) in indice:
            raise ValueError(f"Clave duplicada de {a} en {i}")
        indice[a, i] = p
    return indice


def _numero(x):
    return type(x) in (int, float) and isfinite(x)


def _cierre(barras, a, i, corte):
    p = barras.get((a, i), {})
    if "excluido" in p or p.get("sintetica") or p.get("fecha", str(i.date())) != str(i.date()):
        return None
    if "bloqueado_desde" in p and _ny(p["bloqueado_desde"]) <= corte:
        return None
    x = p.get("cierre")
    return x if _numero(x) and x > 0 else None


def _contexto(barras, a, i):
    p = barras.get((a, i), {})
    lo, hi = p.get("p05"), p.get("p95")
    if not (_numero(lo) and _numero(hi) and lo < hi):
        return None
    if "p50" in p and not (_numero(p["p50"]) and lo <= p["p50"] <= hi):
        return None
    x, y = (_cierre(barras, a, j, i + VELA) for j in (i - VELA, i))
    return None if x is None or y is None else (y > x) - (y < x)


def _retorno(barras, a, i, f, corte):
    if i + VELA + HORIZONTE > corte:
        return None
    precios = [_cierre(barras, a, i + k * VELA, corte) for k in range(BARRAS + 1)]
    if None not in precios:
        r = precios[-1] / precios[0] - 1
        return (r, "cierres") if isfinite(r) and r > -1 else None

    # El diario guarda pronósticos solo hasta la franja 17. No acredita continuidad
    # tras ella. Nunca tapar un hueco de una serie parcial ni usar resultado_original.
    if f not in (13, 17) or i.date() >= corte.date() or None in precios[:18 - f]:
        return None
    if any((a, i + k * VELA) in barras for k in range(18 - f, BARRAS + 1)):
        return None
    p = barras[a, i]
    res = p.get("resultado")
    if not isinstance(res, dict):
        return None
    r, b = res.get("r"), res.get("brier_caida")
    if not (_numero(r) and r > -1 and _numero(b) and 0 <= b <= 1):
        return None
    if res.get("dentro") is not (p["p05"] <= r <= p["p95"]) or res.get("cayo") is not (r < intradia.CAIDA):
        return None
    if "p_caida" in p:
        q = p["p_caida"]
        if not (_numero(q) and 0 <= q <= 1 and isclose(b, (q - res["cayo"]) ** 2)):
            return None
    return r, "diario"


def _resueltas(barras, apuestas, corte):
    for (a, i), x in sorted(apuestas.items()):
        f = _ventanas(i.date()).get(i)
        pred = x.get("prediccion")
        if f is None or x.get("franja", f) != f:
            continue
        if not isinstance(pred, dict) or pred.get("version") != direccion.VERSION:
            continue
        if not i + VELA <= _ny(x.get("hecho_en")) <= i + VELA + TOLERANCIA:
            continue
        contexto = _contexto(barras, a, i)
        if (contexto is None or pred.get("contexto") != contexto or pred.get("referencia") != 0.5
                or type(x.get("dir")) is not int or pred.get("dir") != x["dir"]):
            continue
        resultado = _retorno(barras, a, i, f, corte)
        if resultado is not None:
            r, fuente = resultado
            try:
                direccion.perdidas(pred, r)
            except (KeyError, ValueError):
                continue
            yield {"activo": a, "inicio": i.isoformat(), "prediccion": pred,
                   "retorno": r, "fuente": fuente,
                   "aprende": f in ENTRENAMIENTO and i.date() < corte.date()}


def calificar(diario: list[dict], previas: list[dict], ahora: pd.Timestamp) -> list[dict]:
    """Califica también las abstenciones y las ventanas fuera del aprendizaje."""
    corte = _ny(ahora)
    return list(_resueltas(_indice(diario, corte), _indice(previas, corte, True), corte))


def proponer(diario: list[dict], previas: list[dict], ahora: pd.Timestamp) -> list[dict]:
    """El margen de publicación no amplía el conjunto de velas que se puede consultar."""
    ahora = _ny(ahora)
    ventanas = _ventanas(ahora.date())
    inicio = next((i for i in ventanas
                   if i + VELA <= ahora <= i + VELA + TOLERANCIA), None)
    if inicio is None:
        return []
    corte = inicio + VELA
    barras = _indice(diario, corte)
    apuestas = _indice(previas, ahora, True)
    modelos = defaultdict(direccion.Modelo)
    for fila in _resueltas(barras, apuestas, corte):
        if fila["aprende"]:
            modelos[fila["activo"]].aprender(fila["prediccion"], fila["retorno"])
    nuevas = []
    for a, i in sorted(k for k in barras if k[1] == inicio and k not in apuestas):
        contexto = _contexto(barras, a, i)
        costo = barras[a, i].get("costo", intradia.costo_ida_vuelta(a))
        if contexto is None or not _numero(costo) or not 0 < costo < 1:
            continue
        pred = modelos[a].predecir(contexto, 0.5, costo)
        nuevas.append({"autor": AUTOR, "activo": a, "inicio": i.isoformat(),
                       "franja": ventanas[i], "nota": pred["motivo"][:200],
                       "hecho_en": ahora.isoformat(), "dir": pred["dir"], "prediccion": pred})
    return nuevas
