"""Qué suele pasar desde cada momento de una operación abierta (probable/momento.py): cómo termina, cuánto le queda y si quedarse deja más.

Es una medida para explicar, no una regla de salida: esa pregunta ya se cerró en LAB-TT2, LAB-CR1 y LAB-CR2. Se aprende en 2016–2021 y se
comprueba en 2022–2024; 2025 en adelante no se baja. Fijado antes de correr: un momento se cuenta con cifras solo si tiene al menos 300
operaciones y 120 días en cada tramo y ninguna probabilidad se aparta más de 5 puntos después. No opera.
Uso: uv run python -m herramientas.casos [CARPETA_DE_DATOS]"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import labcr1 as l1
from herramientas import labcr2 as l2
from herramientas import mercados as hm
from probable import mercados as mk
from probable import momento as mo
from probable import tiempos as tt

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "calibraciones" / "casos.json"
CASOS, DIAS, PUNTOS = 300, 120, 0.05


def filas(ops: pd.DataFrame, datos: dict) -> pd.DataFrame:
    """Una fila por operación y momento, la primera vez que llega a él, sin contar la vela en que sale."""
    out = []
    for o in ops.itertuples():
        d, tope = datos[o.simbolo, o.plazo], mk.VENCE * mk.PLAZOS[o.plazo]
        obj, fre = mk.niveles(o.precio, o.normal)
        que = mk.salida({"objetivo": obj, "freno": fre, "vence": tope}, d["c"][o.t1], o.t1 - o.t0, bool(d["rota"][o.lectura][o.t1]))
        if not que:
            continue  # la cortó el final de los datos
        t, vistos = np.arange(o.t0 + 1, o.t1), set()
        for i, k, f in zip(t, mo.camino(d["c"][t], o.precio, obj, fre), d["S"][t].sum(1), strict=True):
            if (m := mo.momento(k, f, (i - o.t0) / tope)) not in vistos:
                vistos.add(m)
                out.append((o.plazo, m, o.fecha, tt.MOTIVO[que], int(o.t1 - i), l2.vale(d, o.t1, i)))
    return pd.DataFrame(out, columns=["plazo", "caso", "fecha", "final", "quedan", "mas"])


def resumir(antes: pd.DataFrame, despues: pd.DataFrame) -> dict:
    out = {}
    def p(g: pd.DataFrame) -> dict:
        return {f: round(float((g.final == f).mean()), 4) for f in tt.FINALES}
    luego = {k: g for k, g in despues.groupby(["caso", "plazo"])}
    for k, g in antes.groupby(["caso", "plazo"]):
        w = g.groupby(pd.to_datetime(g.fecha).dt.to_period("W")).mas.mean()
        e = float(w.std() / np.sqrt(len(w))) if len(w) > 1 else 0.0
        x = {"n": len(g), "p": p(g), "quedan": int(g.quedan.median()), "pb": round(1e4 * float(w.mean()), 1), "t": round(float(w.mean()) / e, 2) if e else 0.0}
        h = luego.get(k)
        x["despues"] = {"n": len(h), "p": p(h), "quedan": int(h.quedan.median()), "pb": round(1e4 * float(h.mas.mean()), 1)} if h is not None else None
        x["confirma"] = bool(h is not None and min(len(g), len(h)) >= CASOS and min(g.fecha.nunique(), h.fecha.nunique()) >= DIAS
                             and max(abs(x["p"][f] - x["despues"]["p"][f]) for f in tt.FINALES) <= PUNTOS)
        out["|".join(k)] = x
    return out


def main(carpeta: Path) -> None:
    uni = mk.universo([])
    vs = l2.bajar(list(uni), carpeta)
    ops, datos = l1.preparar(vs, uni, json.loads(hm.MEDIDO.read_text(encoding="utf-8"))["activos"])
    l2.con_spy(datos, vs)
    ops = ops.loc[ops.t1 > ops.t0].reset_index(drop=True)
    r = resumir(filas(ops.loc[l2.antes_del_examen(ops, datos)], datos), filas(ops.loc[ops.fecha >= l2.EXAMEN], datos))
    SALIDA.write_text(json.dumps({"hasta": "2024-12-31", "casos": r}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(pd.DataFrame([{"momento": k, "n": x["n"], **{f: round(100 * v, 1) for f, v in x["p"].items()}, "quedan": x["quedan"], "pb": x["pb"], "t": x["t"],
                         "confirma": x["confirma"]} for k, x in r.items()]).to_string(index=False))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "datos"))
