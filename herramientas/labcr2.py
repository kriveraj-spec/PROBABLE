"""LAB-CR2 · Escoger la mejor opción en cada revisión: dejarla, sacarla, cuidarla o dejarla correr.
Protocolo en investigacion/LAB_CR2.md. Uso: uv run python -m herramientas.labcr2 [CARPETA_DE_DATOS]"""

from __future__ import annotations

import json
import sys
import zlib
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import labcr1 as l1
from herramientas import mercados as hm
from herramientas.lab39 import bootstrap
from probable import mercados as mk
from probable import opciones as op

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_CR2_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labcr2.json"
HASTA = datetime(2025, 1, 1, tzinfo=UTC)  # 2025 en adelante sigue sellado
EXAMEN, MEDIO = date(2022, 1, 1), date(2023, 7, 1)
CIEGOS, SEMILLA, BLOQUE = 3, 81241, 20


def bajar(simbolos: list[str], carpeta: Path) -> dict[str, pd.DataFrame]:
    l1.HASTA = HASTA
    return l1.bajar(simbolos, carpeta / "cr2")


def con_spy(datos: dict, vs: dict[str, pd.DataFrame], guia: str = "SPY") -> None:
    """A cada activo, cuánto valía SPY en el momento en que se ejecuta cada vela."""
    g = vs[guia]
    spy = pd.Series(np.append(g.close.to_numpy(float)[1:], np.nan), index=g.timestamp)
    for (s, _), d in datos.items():
        d["dia"] = vs[s].timestamp.dt.date.to_numpy()
        d["spy"] = spy.reindex(vs[s].timestamp).ffill().bfill().to_numpy(float)


def camino(o, d: dict, S: np.ndarray) -> np.ndarray:
    """La situación en cada vela, de la primera después de entrar hasta la última en que puede seguir abierta."""
    tope = mk.VENCE * mk.PLAZOS[o.plazo]
    t = np.arange(o.t0 + 1, min(o.t0 + tope, len(d["c"]) - 2) + 1)
    return op.celda(np.log(d["c"][t] / o.precio) / (mk.OBJETIVO * o.normal), S[t].sum(1), (t - o.t0) / tope)


def hasta_salir(o, d: dict, t: int, obj: float, fre: float) -> int:
    """Vela de salida si desde `t` se sigue con ese objetivo y ese freno."""
    fin = min(o.t0 + mk.VENCE * mk.PLAZOS[o.plazo], len(d["c"]) - 2)
    x = np.arange(t + 1, fin + 1)
    fuera = (d["c"][x] >= obj) | (d["c"][x] <= fre) | d["rota"][o.lectura][x]
    return int(x[np.argmax(fuera)]) if fuera.any() else max(fin, t)


def puede_correr(o, d: dict, t: int, que: str, obj: float) -> bool:
    """Cuando el plan ya la está sacando, solo se discute si llegó al objetivo, le queda plazo y el gráfico no se rompió."""
    return que == "correr" and bool(d["c"][t] >= obj) and t - o.t0 < mk.VENCE * mk.PLAZOS[o.plazo] and not d["rota"][o.lectura][t]


def antes_del_examen(ops: pd.DataFrame, datos: dict) -> np.ndarray:
    """Operaciones cuyo plazo entero, con la venta en la vela siguiente, acaba antes del examen: así ninguna opción usa sus precios."""
    dia = [datos[o.simbolo, o.plazo]["dia"] for o in ops.itertuples()]
    return np.array([x[min(o.t0 + mk.VENCE * mk.PLAZOS[o.plazo] + 1, len(x) - 1)] < EXAMEN for x, o in zip(dia, ops.itertuples(), strict=True)], bool)


def vale(d: dict, a: int, b: int) -> float:
    """Cuánto más deja salir en `a` que en `b`; el dinero está en SPY el tiempo que sobra."""
    return float(np.log(d["ej"][a] / d["ej"][b]) - np.log(d["spy"][a] / d["spy"][b]))


def aprender(ops: pd.DataFrame, datos: dict) -> dict:
    """Por situación y opción, cuánto dejó frente al plan. Cada operación cuenta una vez por situación; cada semana, una observación."""
    filas = []
    for o in ops.itertuples():
        d = datos[o.simbolo, o.plazo]
        obj, fre = mk.niveles(o.precio, o.normal)
        pasa = camino(o, d, d["S"])[: o.t1 - o.t0]
        for c, k in zip(*np.unique(pasa, return_index=True), strict=True):
            t = o.t0 + 1 + int(k)
            for que in ("sacar", "cuidar", "correr"):
                if que == "sacar":
                    sale = t
                elif t == o.t1 and not puede_correr(o, d, t, que, obj):
                    continue  # el plan ya la está sacando: solo se discute si llegó al objetivo
                else:
                    sale = hasta_salir(o, d, t, *op.cambiar(que, d["c"][t], o.normal, obj, fre))
                filas.append((o.plazo, int(c), que, o.fecha, vale(d, sale, o.t1)))
    x = pd.DataFrame(filas, columns=["plazo", "celda", "opcion", "fecha", "mas"])
    x["semana"] = pd.to_datetime(x.fecha).dt.to_period("W")
    tabla: dict = {}
    for (plazo, c, que), g in x.groupby(["plazo", "celda", "opcion"]):
        w = g.groupby("semana").mas.mean()
        if len(w) >= 20 and w.std() > 0:
            tabla.setdefault(plazo, {}).setdefault(str(c), {})[que] = {
                "pb": round(1e4 * float(w.mean()), 2), "t": round(float(w.mean() / (w.std() / np.sqrt(len(w)))), 2), "n": len(g)}
    return tabla


def manejar(o, d: dict, S: np.ndarray, tabla: dict) -> tuple[int, list[str]]:
    """Vela de salida escogiendo la mejor opción la primera vez que llega a cada situación."""
    obj, fre = mk.niveles(o.precio, o.normal)
    ruta, vistas, hizo, sale, t = camino(o, d, S), set(), [], o.t1, o.t0
    while t < sale:
        t += 1
        c = int(ruta[t - o.t0 - 1])
        if c in vistas:
            continue
        vistas.add(c)
        que, _ = op.escoger(tabla, o.plazo, c)
        if que == "dejar" or (t == sale and not puede_correr(o, d, t, que, obj)):
            continue
        hizo.append(que)
        if que == "sacar":
            return t, hizo
        obj, fre = op.cambiar(que, d["c"][t], o.normal, obj, fre)
        sale = hasta_salir(o, d, t, obj, fre)
    return sale, hizo


def examinar(ops: pd.DataFrame, datos: dict, tabla: dict, corre: int = 0) -> tuple[np.ndarray, dict]:
    S = {k: np.roll(d["S"], corre and corre + zlib.crc32(k[0].encode()) % 2000, axis=0) for k, d in datos.items()}
    mas, cuenta = np.zeros(len(ops)), {}
    for i, o in enumerate(ops.itertuples()):
        d = datos[o.simbolo, o.plazo]
        sale, hizo = manejar(o, d, S[o.simbolo, o.plazo], tabla)
        mas[i] = 1e4 * vale(d, sale, o.t1)
        for q in set(hizo) or {"dejar"}:
            cuenta[q] = cuenta.get(q, 0) + 1
    return mas, cuenta


def estudio(ops: pd.DataFrame, datos: dict) -> dict:
    ops = ops.loc[(ops.t1 > ops.t0)].reset_index(drop=True)
    antes = ops.loc[antes_del_examen(ops, datos)]
    x = ops.loc[ops.fecha >= EXAMEN].reset_index(drop=True)
    tabla = aprender(antes, datos)
    mas, cuenta = examinar(x, datos, tabla)
    ciego = np.mean([examinar(x, datos, tabla, 3000 * (j + 1))[0] for j in range(CIEGOS)], axis=0)
    a, b = (bootstrap(l1._dia(x.fecha, y), bloque=BLOQUE, semilla=SEMILLA) for y in (mas, mas - ciego))
    primera = (x.fecha < MEDIO).to_numpy()
    mitades = [float(mas[primera].mean()), float(mas[~primera].mean())]
    elige = [{"plazo": p, "celda": int(c), "opcion": q, **v} for p, t in tabla.items() for c in t for q, v in [op.escoger(tabla, p, int(c))] if q != "dejar"]
    p = max(a["p"], b["p"])
    return {"aprende": len(antes), "casos": len(x), "plan_pb": 1e4 * float(x.neto.mean()), "contra_plan": a["media"], "p_plan": a["p"],
            "contra_ciego": b["media"], "p_ciego": b["p"], "p": p, "mitades": mitades, "cambia": 100 * float(np.mean(mas != 0)), "hizo": cuenta,
            "pasa": bool(p < 0.05 and min(mitades) > 0), "situaciones": elige, "tabla": tabla}


def informe(r: dict) -> str:
    L = ["# LAB-CR2 · Escoger la mejor opción en cada revisión (resultados)", "", "Protocolo: [LAB_CR2.md](LAB_CR2.md). Generado por `herramientas/labcr2.py`.", "",
         f"Aprendió con {r['aprende']:,} operaciones de 2016–2021 y se examinó en {r['casos']:,} de 2022–2024. El plan fijo dejó {r['plan_pb']:+.1f} pb por operación.", "",
         "| frente a | diferencia por operación | p |", "|---|---:|---:|", f"| el plan fijo | {r['contra_plan']:+.2f} pb | {r['p_plan']:.4f} |",
         f"| escoger a ciegas | {r['contra_ciego']:+.2f} pb | {r['p_ciego']:.4f} |", "",
         f"Mitades: {r['mitades'][0]:+.2f} y {r['mitades'][1]:+.2f} pb. Cambió la salida en {r['cambia']:.1f} % de las operaciones. **{'Pasa' if r['pasa'] else 'No pasa'}.**", "",
         "Qué escogió: " + ", ".join(f"{op.DICE[q]} {v:,}" for q, v in sorted(r["hizo"].items(), key=lambda t: -t[1])) + ".", "",
         f"Situaciones en las que algo fue claramente mejor que el plan: {len(r['situaciones'])} de {2 * op.CELDAS}.", ""]
    if r["situaciones"]:
        L += ["| plazo | situación | opción | pb más que el plan | t | casos |", "|---|---:|---|---:|---:|---:|"]
        L += [f"| {x['plazo']} | {x['celda']} | {op.DICE[x['opcion']]} | {x['pb']:+.1f} | {x['t']:.1f} | {x['n']:,} |" for x in r["situaciones"]]
    return "\n".join([*L, "", "Los activos son los de hoy, los que sobrevivieron. Es simulación.", ""])


def main(carpeta: Path) -> None:
    medido = json.loads(hm.MEDIDO.read_text(encoding="utf-8"))["activos"]
    uni = mk.universo([])
    vs = bajar(list(uni), carpeta)
    ops, datos = l1.preparar(vs, uni, medido)
    con_spy(datos, vs)
    r = estudio(ops, datos)
    RESUMEN.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    RESULTADOS.write_text(informe(r), encoding="utf-8")
    print(informe(r))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "datos"))
