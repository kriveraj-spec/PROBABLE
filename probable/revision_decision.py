"""Revisión en sombra del cerebro integrado. Nunca cambia un voto ni emite órdenes."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd

from probable import cerebro_integrado as cb
from probable import intradia

VERSION = "revision-sesion-1"


def memoria(calificadas: pd.DataFrame, activo: str, fecha: str, version: str = cb.VERSION2) -> dict:
    """Una sesión pesa una vez. Usa también las inclinaciones emitidas al esperar."""
    if calificadas.empty:
        return {}
    filas = calificadas.loc[
        (calificadas.autor == version) & (calificadas.activo == activo)
        & (calificadas.fecha < pd.Timestamp(fecha)) & calificadas.R2.notna()
    ]
    if filas.empty:
        return {}
    errores = (filas.p_sube_2h - (filas.R2 > 0)) ** 2
    dias = errores.groupby(filas.fecha).mean()
    return {"sesiones": len(dias), "evaluadas": len(filas), "brier": float(dias.mean()),
            "contra_neutral": float(0.25 - dias.mean())}


def revisar(voto: dict, anterior: dict | None, pares: list[dict], rango: dict | None,
            noticias: float, veto_noticias: float, historial: dict) -> dict:
    """Contrasta opiniones coetáneas con el mismo objetivo, sin sumar señales correlacionadas.

    La única propuesta elegible es la de la versión evaluada. Una alerta puede frenarla.
    La rentabilidad y el tamaño de una posición quedan fuera de esta revisión.
    """
    inicio = pd.Timestamp(voto["inicio"])
    sello = pd.Timestamp(voto["hecho_en"])
    cierre = inicio + intradia.VELA
    if (voto["autor"] not in (cb.VERSION2, cb.VERSION3) or inicio.tzinfo is None or sello.tzinfo is None
            or not cierre <= sello <= cierre + pd.Timedelta(minutes=30)):
        raise ValueError("Versión u hora de decisión inadmisible")
    activo = voto["activo"]
    plazo, sentido = voto["plazo"], voto["dir"]
    opiniones = {}
    for p in [anterior, *pares]:
        if not p or p["activo"] != activo or pd.Timestamp(p["inicio"]) != inicio:
            continue
        t = pd.Timestamp(p["hecho_en"])
        if t.tzinfo is None or not cierre <= t <= sello:
            continue
        if p["autor"] == cb.VERSION and (p.get("explora") or p["plazo"] != "2 h"):
            continue
        if p["dir"] in (-1, 1):
            opiniones.setdefault(p["autor"], int(p["dir"]))
    riesgo = bool(rango and rango["activo"] == activo and pd.Timestamp(rango["inicio"]) == inicio
                  and math.isfinite(rango["p05"]) and math.isfinite(rango["p95"])
                  and rango["p05"] < rango["p95"])
    frenos = []
    if not sentido:
        frenos.append(voto["porque"] or "Sin margen demostrado")
    elif sentido not in (-1, 1) or plazo not in cb.PLAZOS or voto.get("explora"):
        frenos.append("Propuesta inadmisible")
    else:
        evidencia = voto["alternativas"][plazo]
        if not (math.isfinite(evidencia["neto_pb"]) and evidencia["neto_pb"] > 0
                and math.isfinite(evidencia["limite"]) and evidencia["limite"] > 0):
            frenos.append("Sin margen neto calibrado")
        if not math.isfinite(noticias) or noticias * sentido <= -veto_noticias:
            frenos.append("Noticias contrarias o no evaluables")
        if plazo == "2 h":
            if not riesgo:
                frenos.append("Falta el rango vigente de esta vela")
            if not 0 <= voto["p_sube_2h"] <= 1 or (voto["p_sube_2h"] - 0.5) * sentido <= 0:
                frenos.append("La probabilidad calibrada contradice la dirección")
            if opiniones and all(d == -sentido for d in opiniones.values()):
                frenos.append("Todas las opiniones comparables discrepan")
            if historial and historial["contra_neutral"] < 0:
                frenos.append("El Brier por sesión es peor que el de 50 %")
    return {"version": VERSION, "dir": 0 if frenos else sentido, "plazo": "esperar" if frenos else plazo,
            "frenos": frenos, "opiniones_2h": opiniones, "memoria_2h": historial,
            "noticias": float(noticias) if np.isfinite(noticias) else None,
            "riesgo_2h_disponible": riesgo}


def balance(v: pd.DataFrame) -> dict:
    """Contrafactual pareado sobre los mismos votos originales vencidos, sin premio por esperar."""
    if v.empty or "revision" not in v:
        return {}
    aptas = v.revision.map(lambda r: isinstance(r, dict) and r.get("version") == VERSION)
    x = v.loc[aptas & (v.dir != 0) & v.R.notna()]
    if x.empty:
        return {}
    neto = x.dir * x.R - x.costo
    conserva = x.revision.map(lambda r: r["dir"] != 0)
    return {"comparables": len(x), "frenadas": int((~conserva).sum()),
            "original_pb": 1e4 * float(neto.mean()),
            "revisado_pb": 1e4 * float(neto.where(conserva, 0.0).mean()),
            "ganancias_omitidas": int(((~conserva) & neto.gt(0)).sum()),
            "perdidas_evitadas": int(((~conserva) & neto.lt(0)).sum())}


def senales_vencidas(v: pd.DataFrame) -> dict:
    """Audita la señal bruta archivada en cada horizonte, aunque el cerebro haya esperado.

    Nunca escoge el mejor resultado retrospectivamente. Se computa por separado
    cada plazo, sin imputar precios ni recalcular señales con pesos actuales.
    """
    if v.empty or "alternativas" not in v:
        return {}
    informe = {}
    for k in cb.PLAZOS:
        s = v.alternativas.map(lambda a, plazo=k: a.get(plazo, {}).get("senal") if isinstance(a, dict) else None)
        s = pd.to_numeric(s, errors="coerce")
        r = v[f"R_{k}"]
        ok = np.isfinite(s) & s.ne(0) & np.isfinite(r) & v.fecha.notna()
        if not ok.any():
            continue
        neto = np.sign(s[ok]) * r[ok] - v.costo[ok]
        dias = neto.groupby(v.fecha[ok]).mean()
        informe[k] = {"n": len(neto), "esperas": int(v.dir[ok].eq(0).sum()), "sesiones": len(dias),
                      "neto_pb": 1e4 * float(dias.mean())}
    return informe
