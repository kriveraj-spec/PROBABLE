"""Retador (LAB-RT1, 25-dic-2026): la mente ataca sus propias señales para ver cuáles se rompen.

Rivera, 24-dic: «pruébalo, rétalo». Siete ataques fijos sobre 1994–2024. Pasarlos no sube el peso de nada; fallarlos
puede bajarlo. Protocolo: investigacion/LAB_RT1.md. No opera.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date

import numpy as np
import pandas as pd

from probable import canastas
from probable import experimentador as ex
from probable import libro_mente as lm
from probable import memoria_larga as ml

SORTEOS = 20000
CORRIDA = 8
EPOCAS = ((1994, 1998), (1999, 2003), (2004, 2008), (2009, 2013), (2014, 2018), (2019, 2024))
EPOCAS_MIN = 5
CRISIS = (2008, 2009, 2020)
RESISTENCIA_MIN = lm.RESISTENCIA_MIN
ATAQUES = {"viejos": "años viejos", "costos": "costos dobles", "suerte": "sin su suerte", "corrida": "fecha corrida",
           "epocas": "todas las épocas", "crisis": "sin las crisis", "muletas": "sin muletas"}


@dataclass(frozen=True)
class Senal:
    id: str
    nombre: str
    evento: str
    entra: int  # cierre de la sesión (respecto a la fecha) en que entra
    sale: int
    pares: tuple[tuple[str, str], ...]  # (se compra, se vende); vendido vacío = una sola pata
    sentido: str = "fijo"  # fijo, contra_mes, contra_5 (contra lo que se movió en 5 sesiones; signo -1: a favor)
    signo: int = 1
    filtro: str = "ninguno"
    filtro_activo: str = ""


def de_pieza(p: dict) -> Senal | None:
    """Una pieza del consejo, o None si no se puede medir con cierres diarios."""
    g = p.get("regla") or {}
    if "hora_entra" in g or "evento" not in g:
        return None
    if g.get("pares"):
        pares = tuple((a, b) for a, b in g["pares"])
    else:
        largos = [a for a, w in g["patas"].items() if w > 0]
        cortos = [a for a, w in g["patas"].items() if w < 0]
        if len(largos) != 1 or len(cortos) != 1:
            return None
        pares = ((largos[0], cortos[0]),)
    f = g.get("filtro") or {}
    return Senal(p["id"], p["nombre"], g["evento"], g["entra"], g["sale"], pares, g.get("sentido", "fijo"), 1,
                 "tend_arriba" if f.get("tipo") == "sobre_media50" else "ninguno", f.get("activo", ""))


def de_espec(e: ex.Espec) -> Senal | None:
    if canastas.es(e.activo):  # muchas patas que cambian cada vez: los siete ataques están hechos para una o dos
        return None
    ent = e.desfase - 1
    if e.modo in ("revierte5", "sigue5"):
        return Senal(e.id, e.describir(), e.evento, ent, ent + e.dias, ((e.activo, ""),), "contra_5",
                     1 if e.modo == "revierte5" else -1, e.filtro, e.activo)
    return Senal(e.id, e.describir(), e.evento, ent, ent + e.dias, ((e.activo, e.modo[3:] if e.modo.startswith("vs_") else ""),),
                 "fijo", -1 if e.modo == "corto" else 1, e.filtro, e.activo)


def sin_datos(m: ex.Mercado, s: Senal) -> list[str]:
    """Pares de la canasta que `m` no puede medir: sin ellos se mide una canasta más chica, no la señal original."""
    return [f"{a}/{b}" if b else a for a, b in s.pares if a not in m.cierres or (b and b not in m.cierres)]


def casos(m: ex.Mercado, s: Senal, anclas: list[date], corrida: int = 0) -> pd.DataFrame:
    """Una fila por caso: fecha, resultado antes de costos, costo y lado. El lado y el filtro solo usan el cierre de la
    sesión anterior a la entrada."""
    pos = {d: i for i, d in enumerate(m.ses)}
    i = np.array([pos[d] for d in anclas if d in pos], dtype=int) + corrida
    ent, sal = i + s.entra, i + s.sale
    ok = (ent >= (6 if s.sentido == "contra_5" else 1)) & (sal < len(m.ses)) & (i >= 0) & (i < len(m.ses))
    i, ent, sal = i[ok], ent[ok], sal[ok]
    if s.filtro != "ninguno":
        va = m.condicion(s.filtro_activo, s.filtro)[ent - 1]
        i, ent, sal = i[va], ent[va], sal[va]
    mes = np.array([d.year * 100 + d.month for d in m.ses])
    previo = np.searchsorted(mes, mes[ent], side="left") - 1  # último cierre del mes anterior al de entrada
    pares = [(a, b) for a, b in s.pares if a in m.cierres and (not b or b in m.cierres)]
    r, lados, costo = np.zeros(len(ent)), np.zeros(len(ent)), 0.0
    for a, b in pares:
        pa = m.cierres[a].to_numpy(dtype=float)
        pb = m.cierres[b].to_numpy(dtype=float) if b else np.ones(len(pa))
        lado = np.full(len(ent), float(s.signo))
        if s.sentido == "contra_mes":
            # `previo` puede ser la víspera misma (entrada el primer día del mes): no hay mes que contradecir.
            with np.errstate(all="ignore"):
                gana = pa[ent - 1] / pa[previo] - pb[ent - 1] / pb[previo]
            lado = np.where((previo < 0) | (ent - 1 <= previo), np.nan, np.where(gana > 0, -1.0, 1.0))
        elif s.sentido == "contra_5":
            lado = -s.signo * np.sign(pa[ent - 1] / pa[ent - 6] - 1)
        r += lado * (pa[sal] / pa[ent] - pb[sal] / pb[ent]) / len(pares)
        lados += lado / len(pares)
        costo += (m.costos.get(a, 4e-4) + (m.costos.get(b, 4e-4) if b else 0.0)) / len(pares)
    d = pd.DataFrame({"fecha": [m.ses[k] for k in i], "sale": [m.ses[k] for k in sal], "bruto": r, "costo": costo,
                      "lado": lados})
    return d.dropna().reset_index(drop=True)


def _junta(s: Senal, viejo: ex.Mercado, real: ex.Mercado, corrida: int = 0) -> pd.DataFrame:
    """1994–2015 con sustitutos y 2016–2024 con lo real; la salida siempre dentro de su tramo."""
    partes = []
    for m, (a, b) in ((viejo, ml.VIEJO), (real, ml.RECIENTE)):
        d = casos(m, s, m.anclas(s.evento, s.filtro_activo), corrida)
        partes.append(d.loc[(d.fecha >= a) & (d.sale < b)])
    return pd.concat(partes, ignore_index=True)


def _neto(d: pd.DataFrame, veces: float = 1.0) -> float:
    return float((d.bruto - veces * d.costo).mean() * 1e4) if len(d) else float("nan")


def atacar(s: Senal, viejo: ex.Mercado, real: ex.Mercado, semilla: int = 20261225) -> dict:
    d = _junta(s, viejo, real)
    anio = np.array([x.year for x in d.sale])
    v, n = d.loc[anio < 2016], d.loc[anio >= 2016]
    todos = casos(viejo, s, [x for x in viejo.ses if ml.VIEJO[0] <= x < ml.VIEJO[1]])
    base = todos.loc[[x < ml.VIEJO[1] for x in todos.sale], "bruto"].to_numpy()
    rng = np.random.default_rng(semilla)
    p = 1.0
    if len(v) and len(base):
        azar = np.concatenate([base[rng.integers(0, len(base), (1000, len(v)))].mean(1) for _ in range(SORTEOS // 1000)])
        p = float((1 + (azar >= v.bruto.mean()).sum()) / (SORTEOS + 1))
    out = {}

    def poner(k: str, ok, que: str) -> None:
        out[k] = {"aguanta": bool(ok), "que": que}
    poner("viejos", _neto(v) > 0 and p < 0.05, f"{len(v)} casos en 1994–2015: {_neto(v):+.1f} pb netos, p {p:.4f}")
    poner("costos", _neto(v, 2) > 0 and _neto(n, 2) > 0,
          f"con costos dobles, {_neto(v, 2):+.1f} pb en 1994–2015 y {_neto(n, 2):+.1f} pb en 2016–24")
    quita = max(1, int(np.ceil(0.05 * len(d))))
    peor = d.sort_values("bruto").iloc[:-quita]
    poner("suerte", _neto(peor) > 0, f"sin sus {quita} mejores casos: {_neto(peor):+.1f} pb")
    lados = [_neto(_junta(s, viejo, real, c)) for c in (-CORRIDA, CORRIDA)]
    poner("corrida", _neto(d) > max(lados),
          f"en su fecha {_neto(d):+.1f} pb; {CORRIDA} sesiones antes {lados[0]:+.1f} y después {lados[1]:+.1f}")
    ep = {f"{a}–{b}": _neto(d.loc[(anio >= a) & (anio <= b)]) for a, b in EPOCAS}
    gana = sum(x > 0 for x in ep.values())
    poner("epocas", gana >= EPOCAS_MIN, f"gana en {gana} de {len(ep)}: " + ", ".join(f"{k} {x:+.0f}" for k, x in ep.items()))
    calma = d.loc[~np.isin(anio, CRISIS)]
    poner("crisis", _neto(calma) > 0, f"sin 2008, 2009 ni 2020: {_neto(calma):+.1f} pb")
    if s.sentido == "contra_mes":
        a, b = d.loc[d.lado < 0], d.loc[d.lado > 0]
        poner("muletas", _neto(a) > 0 and _neto(b) > 0,
              f"vendiendo acciones {_neto(a):+.1f} pb ({len(a)}); comprándolas {_neto(b):+.1f} pb ({len(b)})")
    elif s.sentido == "contra_5":
        x = _junta(replace(s, filtro="ninguno"), viejo, real)
        a, b = d.loc[d.lado < 0], d.loc[d.lado > 0]
        poner("muletas", min(_neto(a), _neto(b), _neto(x)) > 0,
              f"vendiendo {_neto(a):+.1f} pb ({len(a)}); comprando {_neto(b):+.1f} pb ({len(b)}); "
              f"sin el filtro {_neto(x):+.1f} pb ({len(x)})")
    elif s.filtro != "ninguno":
        x = _junta(replace(s, filtro="ninguno"), viejo, real)
        poner("muletas", _neto(x) > 0, f"sin el filtro: {_neto(x):+.1f} pb en {len(x)} casos")
    else:
        poner("muletas", True, "no usa filtro ni cambia de lado")
    return {"id": s.id, "nombre": s.nombre, "casos": len(d), "neto_pb": round(_neto(d), 1), "p_viejos": p,
            "neto_viejo_pb": round(_neto(v), 1), "neto_nuevo_pb": round(_neto(n), 1),
            "resistencia": sum(x["aguanta"] for x in out.values()), "ataques": out,
            **({"faltan_viejos": f} if (f := sin_datos(viejo, s)) else {})}


def frase(r: dict) -> str:
    cae = [ATAQUES[k] for k, x in r["ataques"].items() if not x["aguanta"]]
    return (f"{r['nombre']}: aguanta {r['resistencia']} de {len(ATAQUES)} ataques"
            + (f"; la rompo con {', '.join(cae)}" if cae else "; no pude romperla") + ".")
