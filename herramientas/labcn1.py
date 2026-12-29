"""LAB-CN1: juntar todas las ideas débiles en una sola decisión y pagar el costo una vez (investigacion/LAB_CN1.md)

Uso: uv run python -m herramientas.labcn1 CARPETA_DATOS   ·   uv run python -m herramientas.labcn1 azar"""

from __future__ import annotations

import json
import sys
from dataclasses import replace
from datetime import date
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.labwf1 import ANIOS, ATRAS, MITAD, p_meses
from herramientas.labwf2 import mundo_al_azar
from probable import canastas
from probable import experimentador as ex
from probable import memoria_larga as ml

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "calibraciones" / "labcn1.json"
INFORME = RAIZ / "investigacion" / "LAB_CN1_resultados.md"
SEMILLA = 20261231
IDEAS = 1500
GRUPO = "@acciones"
PASO = 0.2  # el plazo más largo de las ideas es de 5 sesiones
SEMILLAS = range(100, 148)


def ideas(n: int) -> list[ex.Espec]:
    """Ideas distintas, todas escritas como compra: si la historia dice lo contrario, su peso sale negativo."""
    rng, out = np.random.default_rng(SEMILLA), {}
    for e in canastas.sortear(rng, set(), 8 * n):
        e = replace(e, modo="largo")
        if canastas.partes(e.activo)[0] == GRUPO:
            out.setdefault(e.id, e)
    return list(out.values())[:n]


def peso(x: np.ndarray, ent: np.ndarray, dias: int, a: int, b: int) -> float:
    """Qué tan claro ganó (o perdió) la idea entre las sesiones `a` y `b`, sin costos; 0 si tuvo pocos casos."""
    ok = (ent >= a) & (ent + dias < b)
    if ok.sum() < ex.N_MIN:
        return 0.0
    error = canastas.p_media(x[ok], ent[ok], dias)[1]
    return float(x[ok].mean() / error) if np.isfinite(error) and error > 0 else 0.0


def opinion(m: ex.Mercado, n: int = IDEAS, anios: tuple[int, ...] = ANIOS) -> np.ndarray:
    """Por sesión e industria: la suma de lo que dicen las ideas activas, cada una con el peso que ganó en los seis años anteriores."""
    dias = np.array(m.ses)
    corte = {y: int(np.searchsorted(dias, date(y, 1, 1))) for y in range(anios[0] - ATRAS, anios[-1] + 2)}
    cambio = np.zeros((len(m.ses) + 1, len(canastas.miembros(m, GRUPO))))
    for e in ideas(n):
        _, ent, s, r = canastas.casos(m, e)
        if not len(ent):
            continue
        x = canastas._diferencia(s, r)
        _, viva, s, r = canastas.casos(m, e, abiertas=True)  # para opinar basta lo que se sabe al entrar
        hay = np.isfinite(r)
        v = s / s.sum(1)[:, None] - hay / hay.sum(1)[:, None]
        for y in anios:
            ok = (viva >= corte[y]) & (viva < corte[y + 1])
            if ok.any() and (w := peso(x, ent, e.dias, corte[y - ATRAS], corte[y])):
                np.add.at(cambio, viva[ok], w * v[ok])
                np.add.at(cambio, np.minimum(viva[ok] + e.dias, len(m.ses)), -w * v[ok])
    return cambio.cumsum(0)[:-1]


def cartera(op: np.ndarray, hay: np.ndarray) -> np.ndarray:
    """Compra las industrias mejor vistas y vende las peor vistas según su puesto (100 % comprado y 100 % vendido como objetivo).
    Cada día avanza solo una quinta parte hacia el objetivo, para no pagar costo por cada cambio de opinión."""
    w, hoy = np.zeros_like(op), np.zeros(op.shape[1])
    for t in range(len(op)):
        meta = np.zeros(op.shape[1])
        if hay[t].sum() >= canastas.MIEMBROS_MIN and np.abs(op[t]).max() > 1e-9:
            x = pd.Series(np.where(hay[t], op[t], np.nan)).rank().to_numpy()
            x = np.nan_to_num(x - np.nanmean(x))
            meta = 2 * x / np.abs(x).sum()
        hoy = np.where(hay[t], hoy + PASO * (meta - hoy), 0.0)
        w[t] = hoy
    return w


def estudio(m: ex.Mercado, n: int = IDEAS, anios: tuple[int, ...] = ANIOS) -> dict:
    grupo = canastas.miembros(m, GRUPO)
    p = m.cierres[grupo].to_numpy(dtype=float)
    r = np.zeros_like(p)
    r[:-1] = p[1:] / p[:-1] - 1
    w = cartera(opinion(m, n, anios), np.isfinite(r) & np.isfinite(p))
    bruto = (w * np.nan_to_num(r)).sum(1)
    medio = np.array([m.costos.get(a, 4e-4) for a in grupo]) / 2
    vuelta = np.abs(np.diff(w, axis=0, prepend=0.0))
    d = pd.DataFrame({"bruto": bruto, "costo": (vuelta * medio).sum(1), "vuelta": vuelta.sum(1),
                      "mes": [x.year * 12 + x.month for x in m.ses], "anio": [x.year for x in m.ses]})
    d = d[(d.anio >= anios[0]) & (d.anio <= anios[-1])]
    d["neto"] = d.bruto - d.costo
    meses = d.groupby("mes")[["bruto", "neto"]].sum()
    por = d.groupby("anio").neto.sum()
    antes = por.index < MITAD
    out = {"ideas": n, "bruto_pct": round(1200 * float(meses.bruto.mean()), 2), "neto_pct": round(1200 * float(meses.neto.mean()), 2),
           "p_bruto": p_meses(meses.bruto), "p": p_meses(meses.neto), "mitades_pct": [round(100 * float(por[k].mean()), 2) if k.any() else 0.0
                                                                                      for k in (antes, ~antes)],
           "vuelta_diaria_pct": round(100 * float(d.vuelta.mean()), 1), "anios_a_favor": f"{int((por > 0).sum())}/{len(por)}",
           "movimiento_pct": round(100 * float(d.neto.std() * np.sqrt(252)), 1)}
    out["cumple"] = bool(out["p"] < 0.05 and min(out["mitades_pct"]) > 0)
    return out


def _uno(semilla: int) -> dict:
    return estudio(mundo_al_azar(semilla, industrias=49), IDEAS)


def azar(semillas: range = SEMILLAS) -> dict:
    with Pool() as p:
        r = p.map(_uno, semillas)
    return {"mercados": len(r), "bruto_pct": round(float(np.mean([x["bruto_pct"] for x in r])), 2),
            "falsas_en_bruto": round(float(np.mean([x["p_bruto"] < 0.05 for x in r])), 3),
            "falsas": round(float(np.mean([x["cumple"] for x in r])), 3)}


def texto(r: dict) -> str:
    z = r["azar"]
    return "\n".join([
        "# LAB-CN1 · resultados", "", f"Generado por `herramientas/labcn1.py`. {r['ideas']} ideas juntas en una sola cartera de industrias, 2000–2024.", "",
        "| | % al año | p |", "|---|---:|---:|", f"| Antes de costos | {r['bruto_pct']:+.1f} | {r['p_bruto']:.4f} |",
        f"| **Después de costos (decide)** | {r['neto_pct']:+.1f} | {r['p']:.4f} |", "",
        f"- 2000–2011: {r['mitades_pct'][0]:+.1f} % al año. 2012–2024: {r['mitades_pct'][1]:+.1f} %. Años a favor: {r['anios_a_favor']}.",
        f"- Cambia {r['vuelta_diaria_pct']} % de la cartera por día. Se mueve {r['movimiento_pct']} % al año.",
        (f"- En {z['mercados']} mercados inventados da {z['bruto_pct']:+.2f} % al año antes de costos; sale p < 0,05 antes de costos en "
         f"{100 * z['falsas_en_bruto']:.0f} % y cumple todo en {100 * z['falsas']:.0f} %."), "", f"**{'Pasa' if r['pasa'] else 'No pasa'}.**", ""])


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    z = azar()
    if carpeta == "azar":
        print(json.dumps(z, ensure_ascii=False, indent=1))
        return
    r = estudio(ml.mercado(Path(carpeta) / "memoria_larga"))
    r["azar"] = z
    r["pasa"] = bool(r["cumple"] and z["falsas_en_bruto"] <= 0.125)
    SALIDA.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    INFORME.write_text(texto(r), encoding="utf-8")
    print(texto(r))


if __name__ == "__main__":
    main(sys.argv[1])
