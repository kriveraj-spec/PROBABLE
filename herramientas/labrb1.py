"""LAB-RB1 · rebalanceo por umbral: cuánto se desvían las carteras 60/40 y qué hace la bolsa al día siguiente.

Protocolo en investigacion/LAB_RB1.md. Corre en la nube (laboratorio.yml, opción `labrb1`). No opera.

    uv run python -m herramientas.labrb1 datos
"""

from __future__ import annotations

import itertools
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab39 import costo

RAIZ = Path(__file__).resolve().parents[1]
RESUMEN = RAIZ / "calibraciones" / "labrb1_resumen.json"
RESULTADOS = RAIZ / "investigacion" / "LAB_RB1_resultados.md"
OBJETIVO, ESCALA = 0.60, 0.015
UMBRALES = np.arange(26) / 1000  # 0 % a 2,5 %
TRAMOS = {"1997–2015": (date(1997, 9, 10), date(2016, 1, 1)), "2016–2024": (date(2016, 1, 1), date(2025, 1, 1))}
TRAS_ARTICULO = (date(2023, 3, 18), date(2025, 1, 1))
CRISIS = (2008, 2009, 2020)
CORTES = (0.0, 0.0025, 0.005, 0.01, np.inf)
BLOQUE, REPLICAS, SEMILLA, ALFA = 10, 20000, 20261225, 0.05


def desviacion(ra: np.ndarray, rb: np.ndarray) -> np.ndarray:
    """U al cierre de cada sesión: promedio, entre umbrales, del peso en acciones menos 60 % antes de rebalancear."""
    w = np.full(len(UMBRALES), OBJETIVO)
    u = np.empty(len(ra))
    for t, (a, b) in enumerate(zip(ra, rb, strict=True)):
        w = w * (1 + a) / (w * (1 + a) + (1 - w) * (1 + b))
        d = w - OBJETIVO
        u[t] = d.mean()
        w = np.where(np.abs(d) > UMBRALES, OBJETIVO, w)
    return u


def fin_de_mes(ses: list[date]) -> np.ndarray:
    """Verdadero en las 5 últimas sesiones y en la primera de cada mes."""
    mes = pd.Series([d.year * 100 + d.month for d in ses])
    g = mes.groupby(mes)
    return ((g.cumcount(ascending=False) < 5) | (g.cumcount() == 0)).to_numpy()


def diario(c: pd.DataFrame, cst: float, retraso: int = 0, sin_fin_de_mes: bool = False) -> pd.DataFrame:
    """Una fila por sesión t+1: posición tomada al cierre de t, ganancia neta y movimiento de acciones menos bonos.
    `c` trae los cierres en las columnas ACC y BONO; `cst` es la ida y vuelta de las dos patas."""
    r = c.pct_change().iloc[1:]
    ses = list(r.index)
    u = desviacion(r.ACC.to_numpy(), r.BONO.to_numpy())
    pos = np.clip(-u / ESCALA, -1, 1)
    if retraso:
        u, pos = np.r_[np.zeros(retraso), u[:-retraso]], np.r_[np.zeros(retraso), pos[:-retraso]]
    dif = (r.ACC - r.BONO).to_numpy()[1:]
    p = pos[:-1].copy()
    if sin_fin_de_mes:
        p[fin_de_mes(ses)[1:]] = 0.0
    giro = np.abs(np.diff(np.r_[0.0, p]))
    return pd.DataFrame({"fecha": ses[1:], "u": u[:-1], "pos": p, "dif": dif, "bruto": p * dif, "costo": giro * cst / 2})


def tramo(d: pd.DataFrame, r: tuple[date, date]) -> pd.DataFrame:
    return d.loc[(d.fecha >= r[0]) & (d.fecha < r[1])]


def medir(d: pd.DataFrame, veces: float = 1.0) -> dict:
    g = (d.bruto - veces * d.costo).to_numpy()
    n = len(g)
    rng = np.random.default_rng(SEMILLA)
    k = int(np.ceil(n / BLOQUE))
    bloques = np.convolve(np.r_[g, g[: BLOQUE - 1]] - g.mean(), np.ones(BLOQUE), "valid")
    azar = np.concatenate([bloques[rng.integers(0, n, (1000, k))].sum(1) for _ in range(REPLICAS // 1000)]) / (k * BLOQUE)
    return {"n": n, "neto_pb": 1e4 * float(g.mean()), "bruto_pb": 1e4 * float(d.bruto.mean()),
            "p": float((1 + (azar >= g.mean()).sum()) / (REPLICAS + 1)),
            "sharpe": float(g.mean() / g.std(ddof=1) * np.sqrt(252)), "pos_media": float(d.pos.mean())}


def aciertos(d: pd.DataFrame) -> list[dict]:
    out = []
    for a, b in itertools.pairwise(CORTES):
        x = d.loc[(d.u.abs() >= a) & (d.u.abs() < b) & (d.pos != 0) & (d.dif != 0)]
        out.append({"desde_%": 100 * a, "n": len(x),
                    "acierto": float((np.sign(x.pos) == np.sign(x.dif)).mean()) if len(x) else None,
                    "siempre_acciones": float((x.dif > 0).mean()) if len(x) else None})
    return out


def holm(p: dict[str, float]) -> dict[str, bool]:
    pasa, sigue = {}, True
    for i, (k, v) in enumerate(sorted(p.items(), key=lambda kv: kv[1])):
        sigue = sigue and v < ALFA / (len(p) - i)
        pasa[k] = sigue
    return pasa


def estudio(mercados: dict[str, pd.DataFrame], cst: float) -> dict:
    res: dict = {"H1": {}, "H2": {}, "descriptivo": {}}
    for t, c in mercados.items():
        todo = {h: tramo(diario(c, cst, sin_fin_de_mes=h == "H2"), TRAMOS[t]) for h in ("H1", "H2")}
        ok = holm({h: medir(x)["p"] for h, x in todo.items()})
        for h, x in todo.items():
            res[h][t] = {**medir(x), "holm": ok[h]}
            calma = x.loc[[f.year not in CRISIS for f in x.fecha]]
            tarde = tramo(diario(c, cst, retraso=1, sin_fin_de_mes=h == "H2"), TRAMOS[t])
            res["descriptivo"][f"{h} {t}"] = {"un día tarde": medir(tarde), "sin 2008, 2009 ni 2020": medir(calma),
                                             "costos dobles": medir(x, 2), "aciertos": aciertos(x)}
            if t == "2016–2024":
                res["descriptivo"][f"{h} {t}"]["tras el artículo (18-mar-2023 a 2024)"] = medir(tramo(x, TRAS_ARTICULO))
    for h in ("H1", "H2"):
        res[h]["pasa"] = all(res[h][t]["neto_pb"] > 0 and res[h][t]["holm"] for t in mercados)
    return res


def informe(r: dict) -> str:
    nombre = {"H1": "todos los días", "H2": "sin el fin de mes"}
    t = ["# LAB-RB1 · resultados", "",
         "Generado por `herramientas/labrb1.py` con el protocolo de `investigacion/LAB_RB1.md`, escrito antes de la corrida.", "",
         "| prueba | tramo | sesiones | bruto (pb/día) | neto (pb/día) | p | Sharpe neto |", "|---|---|---:|---:|---:|---:|---:|"]

    def fila(a: str, b: str, x: dict) -> str:
        return f"| {a} | {b} | {x['n']} | {x['bruto_pb']:+.2f} | {x['neto_pb']:+.2f} | {x['p']:.4f} | {x['sharpe']:+.2f} |"
    t += [fila(f"{h} · {nombre[h]}", k, x) for h in nombre for k, x in r[h].items() if k != "pasa"]
    t += [""] + [f"**{h} ({nombre[h]}): {'PASA' if r[h]['pasa'] else 'no pasa'}.**" for h in nombre]
    t += ["", "## Descriptivo (no decide)", "", "| caso | variante | sesiones | bruto | neto | p | Sharpe |",
          "|---|---|---:|---:|---:|---:|---:|"]
    t += [fila(k, v, x) for k, d in r["descriptivo"].items() for v, x in d.items() if v != "aciertos"]
    t += ["", "| caso | desviación desde | días | acierto | siempre a favor de acciones |", "|---|---:|---:|---:|---:|"]
    t += [f"| {k} | {x['desde_%']:.2f} % | {x['n']} | {100 * x['acierto']:.1f} % | {100 * x['siempre_acciones']:.1f} % |"
          for k, d in r["descriptivo"].items() for x in d["aciertos"] if x["n"]]
    return "\n".join(t) + "\n"


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    from herramientas import lab65, labe1
    from herramientas.lab71 import rendimientos

    datos = Path(carpeta)
    viejo = labe1.mercado(datos / "labe1").cierres.rename(columns={labe1.ACC: "ACC", labe1.BONO: "BONO"})[["ACC", "BONO"]]
    r = rendimientos(lab65.barras(datos), ["SPY", "IEF"])
    real = (1 + r.fillna(0)).cumprod().rename(columns={"SPY": "ACC", "IEF": "BONO"})[["ACC", "BONO"]]
    res = estudio(dict(zip(TRAMOS, (viejo, real), strict=True)), costo("SPY") + costo("IEF"))
    RESUMEN.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    RESULTADOS.write_text(informe(res), encoding="utf-8")
    print(informe(res))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
