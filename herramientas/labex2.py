"""LAB-EX2 · ¿ayuda revisar día, semana y mes antes de cada señal del consejo? Pre-registro: investigacion/LAB_EX2.md.

Dos frenos: A, las tendencias van en contra; B, se compra pegado al máximo o se vende pegado al mínimo. Contra frenar
la misma cantidad de operaciones al azar. Solo simulación; 2025+ sellado.

Uso: uv run python -m herramientas.labex2 datos
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, time
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import labex1 as ex
from herramientas.lab74 import meses
from probable import consejo as co

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_EX2_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labex2_resumen.json"
PIEZAS = ("rebalanceo_pares", "fed", "empleo")
FRENOS = {"A · tendencia en contra": "contra_tendencia", "B · pegado al extremo": "en_extremo"}
SORTEOS, ALFA = 10_000, 0.05 / 2


def operaciones(h: ex.Historia, c: pd.DataFrame, diarias: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Una fila por operación 2016–2024 de las piezas que mandan, con lo que mostraban los plazos antes de entrar."""
    regla = {p["id"]: p["regla"] for p in co.leer_piezas() if p.get("regla")}
    lado = {(a, b): {m.mes: -1 if m.mtd > 0 else 1 for m in meses(c[[a, b]].rename(columns={a: "SPY", b: "TLT"})).itertuples()}
            for a, b in map(tuple, regla["rebalanceo_pares"]["pares"])}
    filas = []
    for p in PIEZAS:
        g = regla[p]
        for j in np.flatnonzero(h.n[p]):
            sale = h.dias[j]
            if sale.year < 2016:
                continue
            i = int(j + g["entra"] - g["sale"])
            entra = h.dias[i]
            # Las 13:30 del día de entrada: la barra diaria de ese día todavía no ha cerrado y no se usa.
            ahora = datetime.combine(entra, time(13, 30), co.NY)
            x = co.mirar_plazos(co.patas(g, lambda a, b, s=sale: lado[a, b][s]), diarias, ahora)
            neto = h.u[p][i + 1:j + 1].sum() / h.n[p][j] - h.costos[p] - h.base_pb[p] / 1e4
            filas.append({"pieza": p, "sale": sale, "dia": int(j), "neto_pb": 1e4 * neto} | {k: x[k] for k in (
                "lecturas", "a_favor", "en_contra", "pegadas", "con_extremo", *FRENOS.values())})
    return pd.DataFrame(filas)


def probar(o: pd.DataFrame, freno: str, tam: dict[str, float], sorteos: int = SORTEOS) -> dict:
    """Mejora por saltarse las frenadas (pb sobre la cuenta, suma), por tramo y contra frenar al azar."""
    v = -o.neto_pb.to_numpy() * o.pieza.map(tam).to_numpy()
    f = o[freno].to_numpy(bool)
    real = float(v[f].sum())
    rng = np.random.default_rng(ex.SEMILLA)
    azar = np.zeros(sorteos)
    for p in PIEZAS:
        x, k = v[(o.pieza == p).to_numpy()], int(f[(o.pieza == p).to_numpy()].sum())
        if k:
            azar += x[rng.random((sorteos, len(x))).argsort(1)[:, :k]].sum(1)
    anio = np.array([d.year for d in o.sale])
    tramos = {"2016–21": float(v[f & (anio < 2022)].sum()), "2022–24": float(v[f & (anio >= 2022)].sum())}
    p = float((1 + (azar >= real).sum()) / (1 + sorteos)) if f.any() else 1.0
    return {"frenadas": int(f.sum()), "de": len(o), "mejora_pb": real, "azar_pb": float(azar.mean()), "p": p, "tramos": tramos,
            "pasa": p < ALFA and all(x > 0 for x in tramos.values()),
            "piezas": {q: {"frenadas": int(f[m].sum()), "de": int(m.sum()),
                           "neto_frenadas_pb": float(o.neto_pb[m & f].mean()) if (m & f).any() else None,
                           "neto_resto_pb": float(o.neto_pb[m & ~f].mean()) if (m & ~f).any() else None}
                       for q in PIEZAS for m in [(o.pieza == q).to_numpy()]}}


def en_el_examen(h: ex.Historia, o: pd.DataFrame, caminos: int) -> dict:
    """El cerebro que obedece cada freno, en los caminos del examen final (descriptivo)."""
    frenos = {}
    for nombre, col in FRENOS.items():
        x = {p: np.zeros(len(h.dias)) for p in ex.PIEZAS}
        for q in o.loc[o[col]].itertuples():
            x[q.pieza][q.dia] = 1
        frenos[nombre] = x
    out = {}
    for e in ("general", "costos dobles"):
        r = ex.correr(h, ex.ESCENARIOS[e], "encogida", caminos, ex.SEMILLA, quiero=("cerebro", "solo SPY", *frenos), frenos=frenos)[36]
        out[e] = {k: {"dif_media_us": r[k]["media_us"] - r["cerebro"]["media_us"], "caida_mediana_%": r[k]["caida_mediana_%"],
                      "acierto_%": r[k]["acierto_%"]} for k in ("cerebro", *frenos)}
    return out


def informe(s: dict) -> str:
    L = ["# LAB-EX2 · revisar todos los plazos antes de cada señal", "",
         "Generado por `herramientas/labex2.py` con el plan `investigacion/LAB_EX2.md`. Retrospectivo.", "",
         "| freno | frenadas | mejora (pb de cuenta, suma) | frenar al azar | 2016–21 | 2022–24 | p | ¿pasa? |", "|---|---:|---:|---:|---:|---:|---:|---|"]
    for k, x in s["frenos"].items():
        L.append(f"| {k} | {x['frenadas']} de {x['de']} | {x['mejora_pb']:+.0f} | {x['azar_pb']:+.0f} | {x['tramos']['2016–21']:+.0f} | "
                 f"{x['tramos']['2022–24']:+.0f} | {x['p']:.4f} | {'sí' if x['pasa'] else 'no'} |")
    L += ["", "| freno | señal | frenadas | neto de las frenadas (pb) | neto del resto (pb) |", "|---|---|---:|---:|---:|"]
    for k, x in s["frenos"].items():
        for p, y in x["piezas"].items():
            a, b = (("—" if y[c] is None else f"{y[c]:+.1f}") for c in ("neto_frenadas_pb", "neto_resto_pb"))
            L.append(f"| {k} | {p} | {y['frenadas']} de {y['de']} | {a} | {b} |")
    L += ["", f"## En el examen final ({s['caminos']:,} caminos, 36 meses, ventaja encogida, descriptivo)", "",
          "| escenario | cerebro | dif. media US$ | caída mediana % | acierto % |", "|---|---|---:|---:|---:|"]
    L += [f"| {e} | {k} | {y['dif_media_us']:+,.0f} | {y['caida_mediana_%']:.1f} | {y['acierto_%']:.0f} |"
          for e, x in s["examen"].items() for k, y in x.items()]
    return "\n".join(L) + "\n"


def estudio(h: ex.Historia, c: pd.DataFrame, diarias: dict[str, pd.DataFrame], caminos: int = ex.CAMINOS) -> dict:
    o = operaciones(h, c, diarias)
    w = co.pesos(co.leer_piezas(), [])
    tam = {p: co.TAMANO_MAX * (w[p]["peso"] / w[p]["espero_pb"]) * (2 * w[p]["prob"] - 1) for p in PIEZAS}
    return {"caminos": caminos, "frenos": {k: probar(o, col, tam) for k, col in FRENOS.items()}, "examen": en_el_examen(h, o, caminos)}


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    from herramientas import lab65

    d = Path(carpeta)
    h, c = ex.cargar(d)
    b = lab65.barras(d)
    b = b.assign(fecha=pd.to_datetime(b.timestamp, utc=True).dt.tz_convert("America/New_York").dt.date)
    diarias = {a: b.loc[b.symbol == a, ["fecha", "high", "low", "close"]] for a in ("SPY", "QQQ", "IWM", "DIA", "EFA", "TLT", "IEF")}
    s = estudio(h, c, diarias)
    RESUMEN.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    RESULTADOS.write_text(informe(s), encoding="utf-8")
    print(informe(s))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
