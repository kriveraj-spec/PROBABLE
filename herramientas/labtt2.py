"""LAB-TT2: dos tiempos por operación, idea de Rivera. Un tiempo ideal para llegar y, si se estanca, cerrar o revisar y darle un
segundo tiempo (protocolo en investigacion/LAB_TT2.md). 2025+ sellado. No opera. Uso: uv run python -m herramientas.labtt2 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import labtt1 as l1
from herramientas import mercados as hm
from herramientas.lab39 import bootstrap
from herramientas.laboj1 import holm
from probable import mercados as mk
from probable import tiempos as tt

RESULTADOS = l1.RAIZ / "investigacion" / "LAB_TT2_resultados.md"
SEMILLA = 81232
REGLAS = {"ideal": "cerrar al pasar el tiempo ideal", "dos": "revisar y dar un segundo tiempo"}


def salidas(x: pd.DataFrame, vs: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Las mismas entradas con tres salidas: `hoy`, `ideal` y `dos`. Objetivo, freno y gráfico siguen igual en las tres."""
    x = x.loc[x.mitad_objetivo.notna()].reset_index(drop=True)
    for k in REGLAS:
        x[f"neto_{k}"], x[f"velas_{k}"] = x.neto, x.velas
    for s, g in x.groupby("simbolo"):
        v = vs[s]
        c = v.close.to_numpy(float)
        ej = np.append((v.open.to_numpy(float) if mk.es_cripto(s) else c)[1:], np.nan)
        t0, hoy = g.t0.to_numpy(), g.velas.to_numpy()
        lado, uno = g.lado.to_numpy(), np.maximum(g.mitad_objetivo.to_numpy(int), 1)
        pasa = hoy > uno  # sigue abierta al cumplirse el tiempo ideal
        t = np.minimum(t0 + uno, len(c) - 1)
        gana = c[t] / ej[t0] * (1 - lado) / (1 + lado) > 1
        for k, fin in (("ideal", np.where(pasa, uno, hoy)), ("dos", np.where(pasa, np.where(gana, np.minimum(hoy, 2 * uno), uno), hoy))):
            x.loc[g.index, f"velas_{k}"] = fin
            x.loc[g.index, f"neto_{k}"] = ej[t0 + fin] / ej[t0] * (1 - lado) / (1 + lado) - 1
    return x


def juzgar(x: pd.DataFrame, medio: date) -> dict:
    """Diferencia con la salida de hoy, operación por operación. El dinero libre no gana nada mientras espera."""
    r = {}
    for k in REGLAS:
        d = 1e4 * (x[f"neto_{k}"] - x.neto).to_numpy()
        antes = (x.fecha < medio).to_numpy()
        r[k] = bootstrap(l1._dia(x, d), bloque=l1.BLOQUE, semilla=SEMILLA) | {"mitades": [float(d[antes].mean()), float(d[~antes].mean())]}
    pasa = holm({k: z["p"] for k, z in r.items()})
    return r | {"pasa": {k: bool(pasa[k] and min(r[k]["mitades"]) > 0) for k in REGLAS}}


def tabla(x: pd.DataFrame) -> list[str]:
    dia = 48 if x.simbolo.map(mk.es_cripto).all() else 13  # velas de un día: las coins no cierran
    L = ["| salida | pb por operación | ganadoras | velas abierta | pb por día de dinero puesto |", "|---|---|---|---|---|"]
    for k, n in {"": "la de hoy", **{f"_{a}": b for a, b in REGLAS.items()}}.items():
        y, v = 1e4 * x[f"neto{k}"], x[f"velas{k}"]
        L.append(f"| {n} | {y.mean():+.1f} | {100 * (y > 0).mean():.0f} % | {v.mean():.1f} | {dia * y.sum() / v.sum():+.1f} |")
    return L


def informe(r: dict, viejo: pd.DataFrame, nuevo: pd.DataFrame) -> str:
    L = ["# LAB-TT2 · Dos tiempos por operación (resultados)", "", "Protocolo: [LAB_TT2.md](LAB_TT2.md).", "",
         "| regla, frente a la salida de hoy | diferencia | mitades | p | Holm |", "|---|---|---|---|---|"]
    for k, n in REGLAS.items():
        z = r[k]
        L.append(f"| {n} | {z['media']:+.1f} pb | {z['mitades'][0]:+.1f} y {z['mitades'][1]:+.1f} | {z['p']:.4f} | {'pasa' if r['pasa'][k] else 'no pasa'} |")
    cri = nuevo.simbolo.map(mk.es_cripto)
    for n, x in (("Bolsa, 2018–2021 (el examen)", viejo), ("Bolsa, 2022–2024 (sin prueba)", nuevo.loc[~cri]), ("Coins, 2022–2024 (sin prueba)", nuevo.loc[cri])):
        if len(x):
            L += ["", f"## {n}: {len(x):,} operaciones; {100 * (x.velas > x.mitad_objetivo).mean():.0f} % seguía abierta al pasar su tiempo ideal", "", *tabla(x)]
    return "\n".join([*L, "", "Una vela son 30 minutos; un día son 13 velas en bolsa y 48 en coins. Los activos son los de hoy, los que sobrevivieron. Es simulación.", ""])


def main(carpeta: Path) -> None:
    medido = json.loads(hm.MEDIDO.read_text(encoding="utf-8"))["activos"]
    uni = mk.universo([s for s in medido if mk.es_cripto(s)])
    vs = l1.bajar(list(uni), carpeta)
    ops = pd.concat([tt.cerradas(s, uni[s], v, mk.costo(s, uni[s], medido)) for s, v in vs.items()], ignore_index=True)
    bolsa = ops.loc[~ops.simbolo.map(mk.es_cripto)]
    viejo = salidas(l1.anunciar(bolsa.loc[bolsa.sale < l1.ELIGE[1]], l1.ELIGE[0]), vs)
    nuevo = salidas(l1.anunciar(ops, l1.JUICIO), vs)
    txt = informe(juzgar(viejo, date(2020, 1, 1)), viejo, nuevo)
    RESULTADOS.write_text(txt, encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "datos"))
