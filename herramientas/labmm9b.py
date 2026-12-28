"""LAB-MM9B: cuatro ataques al rebote de enero de los fondos cerrados municipales (protocolo en investigacion/LAB_MM9B.md).

Uso: uv run python -m herramientas.labmm9b CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from datetime import date

import pandas as pd

from herramientas.labmm1 import resumir
from herramientas.labmm3 import RAIZ
from herramientas.labmm8 import archivo
from herramientas.labmm9 import (
    CORTE,
    COSTO,
    LISTA,
    P1,
    P2,
    REFERENCIA,
    exceso,
    fondos,
    precios,
    ventanas,
)
from probable.adaptador_comparador import calendario_nyse

RESULTADOS = RAIZ / "investigacion" / "LAB_MM9B_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labmm9b_resumen.json"
SESIONES_BETA = 250
A1, A2, A3, A4 = "A1 costo doble", "A2 entrar una sesión después", "A3 sin el mejor enero", "A4 descontar el riesgo"


def beta(p: pd.DataFrame, entrada: date) -> float:
    """Cuánto se movió el grupo por cada 1 de MUB en las sesiones anteriores a entrar (hasta 250)."""
    r = p.loc[p.index < entrada].iloc[-SESIONES_BETA - 1:].pct_change(fill_method=None)
    g = pd.DataFrame({"g": r.drop(columns=REFERENCIA).mean(axis=1), "m": r[REFERENCIA]}).dropna()
    return float(g.g.cov(g.m) / g.m.var())


def ataques(p: pd.DataFrame, ses: list[date], larga: bool) -> dict[str, pd.DataFrame]:
    filas: dict[str, list] = {A1: [], A2: [], A3: [], A4: []}
    for entrada, corta, fin in ventanas(ses, 1):
        s = fin if larga else corta
        x, tarde = exceso(p, entrada, s)[0], exceso(p, ses[ses.index(entrada) + 1], s)[0]
        mub = p.loc[s, REFERENCIA] / p.loc[entrada, REFERENCIA] - 1
        for a, bruto, costo in ((A1, x, 2 * COSTO), (A2, tarde, COSTO), (A3, x, COSTO), (A4, x - (beta(p, entrada) - 1) * mub, COSTO)):
            filas[a].append({"fecha": entrada, "neto": bruto - costo, "x": bruto - costo, "costo": costo})
    ev = {a: pd.DataFrame(f) for a, f in filas.items()}
    ev[A3] = ev[A3].drop(index=ev[A3].neto.idxmax()).reset_index(drop=True)
    return ev


def juzgar(ev: dict[str, pd.DataFrame]) -> tuple[dict, dict[str, bool]]:
    """Todos piden ganar; A1, A3 y A4 también p < 0,05."""
    res = {a: resumir(e) for a, e in ev.items()}
    return res, {a: bool(r["neto"] > 0 and (a == A2 or r["p"] < 0.05)) for a, r in res.items()}


def main(carpeta: str) -> None:
    del carpeta
    sys.stdout.reconfigure(encoding="utf-8")
    ses = [d for d in calendario_nyse(date(2007, 9, 10), date(2024, 12, 31)) if d < CORTE]
    p, _ = precios(fondos(archivo(LISTA)), ses)
    txt = ["# LAB-MM9B · resultados", "",
           ("Generado por `herramientas/labmm9b.py` con el protocolo de `investigacion/LAB_MM9B.md` (subido antes de la corrida). "
            "En pb por enero, contra MUB y después de costos."), "",
           "| ventana | ataque | eneros | neto | error | peor | gana % | p | aguanta |", "|---|---|---:|---:|---:|---:|---:|---:|---|"]
    todo = {}
    for h, larga in ((P1, False), (P2, True)):
        res, bien = juzgar(ataques(p, ses, larga))
        todo[h] = {"aguanta": all(bien.values()), "ataques": {a: {**r, "aguanta": bien[a]} for a, r in res.items()}}
        txt += [f"| {h} | {a} | {r['n']} | {r['neto']:+.0f} | {r['error']:.0f} | {r['peor']:+.0f} | {r['gana']:.0f} | {r['p']:.4f} | "
                f"{'sí' if bien[a] else 'no'} |" for a, r in res.items()]
    txt += ["", *(f"**{h}: {'aguanta los cuatro' if t['aguanta'] else 'no aguanta'}.**" for h, t in todo.items())]
    betas = [beta(p, v[0]) for v in ventanas(ses, 1)]
    txt += ["", f"Por cada 1 % de MUB el grupo se movió entre {min(betas):.2f} % y {max(betas):.2f} %, según el año."]
    RESULTADOS.write_text("\n".join(txt) + "\n", encoding="utf-8")
    RESUMEN.write_text(json.dumps(todo, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print("\n".join(txt))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
