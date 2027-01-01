"""LAB-SV1 · Salirse sin miedo y volver a entrar, contra seguir el plan. Protocolo en investigacion/LAB_SV1.md.
Uso: uv run python -m herramientas.labsv1 [CARPETA_DE_DATOS]"""

from __future__ import annotations

import json
import sys
import zlib
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import labcr1 as l1
from herramientas import labcr2 as l2
from herramientas import mercados as hm
from herramientas.lab39 import bootstrap
from probable import mercados as mk
from probable import volver as vo

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_SV1_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labsv1.json"
CIEGOS, SEMILLA, BLOQUE = 3, 11227, 20


def tramos(o, d: dict, F: list[int], r: vo.Regla) -> list[tuple[int, int]]:
    """(vela de entrada, vela de salida) de cada vez que la idea estuvo dentro. Decide con la vela cerrada y ejecuta en la siguiente."""
    obj, fre = mk.niveles(o.precio, o.normal)
    c, ej, rota, lado, entrada = d["lc"], d["lej"], d["lrota"][o.lectura], d["lado"], o.precio
    fin, out, desde = min(o.t0 + mk.VENCE * mk.PLAZOS[o.plazo], len(c) - 2), [], o.t0
    for t in range(o.t0 + 1, fin + 1):
        if desde is None:
            if t < fin and F[t] >= r.vuelve and vo.vuelve(r, F[t], c[t], obj, rota[t], lado):
                desde, entrada = t, ej[t]
                fre = vo.freno(entrada, o.normal)
            continue
        del_plan, duda = c[t] <= fre or rota[t], vo.se_sale(r, F[t], c[t], entrada)
        if c[t] >= obj or t == fin:
            return [*out, (desde, t)]
        if del_plan or duda:
            out.append((desde, t))
            desde = None
            if len(out) > vo.VUELTAS or (del_plan and not r.siempre):
                return out
    return out


def deja(d: dict, x: list[tuple[int, int]], lado_spy: float) -> float:
    """Lo que dejó frente a tener el dinero en SPY, sin la primera entrada ni la última salida, que también las paga el plan."""
    return sum(float(np.log(d["ej"][b] / d["ej"][a]) - np.log(d["spy"][b] / d["spy"][a])) for a, b in x) - 2 * (len(x) - 1) * (d["lado"] + lado_spy)


def examinar(ops: pd.DataFrame, datos: dict, r: vo.Regla, corre: int = 0) -> dict[str, np.ndarray]:
    """En pb por operación contra el plan: con las vueltas, saliendo sin volver, y cuántas veces volvió."""
    F = {k: np.roll(d["S"].sum(1), corre and corre + zlib.crc32(k[0].encode()) % 2000).tolist() for k, d in datos.items()}
    spy, out = datos["SPY", "corta"]["lado"], {k: np.zeros(len(ops)) for k in ("mas", "sin_volver", "vueltas")}
    for i, o in enumerate(ops.itertuples()):
        d = datos[o.simbolo, o.plazo]
        x, plan = tramos(o, d, F[o.simbolo, o.plazo], r), deja(d, [(o.t0, o.t1)], spy)
        out["mas"][i], out["sin_volver"][i], out["vueltas"][i] = 1e4 * (deja(d, x, spy) - plan), 1e4 * (deja(d, x[:1], spy) - plan), len(x) - 1
    return out


def estudio(ops: pd.DataFrame, datos: dict) -> dict:
    for d in datos.values():
        d |= {"lc": d["c"].tolist(), "lej": d["ej"].tolist(), "lrota": {k: v.tolist() for k, v in d["rota"].items()}}
    ops = ops.loc[ops.t1 > ops.t0].reset_index(drop=True)
    antes, x = ops.loc[l2.antes_del_examen(ops, datos)], ops.loc[ops.fecha >= l2.EXAMEN].reset_index(drop=True)
    prueba = []
    for r in vo.REGLAS:
        e = examinar(antes, datos, r)
        prueba.append({"regla": r._asdict(), "vueltas": float(e["vueltas"].mean()), **{k: float(l1._dia(antes.fecha, e[k]).mean()) for k in ("mas", "sin_volver")}})
        print(prueba[-1], flush=True)
    mejor = vo.Regla(**max(prueba, key=lambda p: p["mas"])["regla"])
    e = examinar(x, datos, mejor)
    ciego = np.mean([examinar(x, datos, mejor, 3000 * (j + 1))["mas"] for j in range(CIEGOS)], axis=0)
    a, b, c = (bootstrap(l1._dia(x.fecha, y), bloque=BLOQUE, semilla=SEMILLA) for y in (e["mas"], e["mas"] - ciego, e["mas"] - e["sin_volver"]))
    primera = (x.fecha < l2.MEDIO).to_numpy()
    mitades = [float(e["mas"][primera].mean()), float(e["mas"][~primera].mean())]
    lados = np.array([2e4 * (datos[o.simbolo, o.plazo]["lado"] + datos["SPY", "corta"]["lado"]) for o in x.itertuples()])
    p = max(a["p"], b["p"])
    return {"aprende": len(antes), "casos": len(x), "regla": mejor._asdict(), "contra_plan": a["media"], "p_plan": a["p"], "ic90": a["ic90"],
            "contra_ciego": b["media"], "p_ciego": b["p"], "volver_suma": c["media"], "p_volver": c["p"], "p": p, "mitades": mitades, "n_dias": a["n"],
            "sigma": a["sigma"], "vuelve_en": 100 * float((e["vueltas"] > 0).mean()), "vueltas": float(e["vueltas"].mean()),
            "costo_pb": float((lados * e["vueltas"]).mean()), "pasa": bool(p < 0.05 and min(mitades) > 0), "reglas": prueba}


def _dice(r: dict) -> str:
    return (f"sale con {r['sale']} señales o menos{' si va perdiendo' if r['perdiendo'] else ''}, vuelve con {r['vuelve']} o más"
            f"{', también después de su freno' if r['siempre'] else ''}")


def informe(r: dict) -> str:
    L = ["# LAB-SV1 · Salirse sin miedo y volver a entrar (resultados)", "", "Protocolo: [LAB_SV1.md](LAB_SV1.md). Generado por `herramientas/labsv1.py`.", "",
         f"Escogió la regla con {r['aprende']:,} operaciones de 2016–2021 y la examinó en {r['casos']:,} de 2022–2024. Regla: {_dice(r['regla'])}.", "",
         "| 2022–2024, frente a | pb por operación | p |", "|---|---:|---:|", f"| seguir el plan | {r['contra_plan']:+.2f} | {r['p_plan']:.4f} |",
         f"| salir y volver a ciegas | {r['contra_ciego']:+.2f} | {r['p_ciego']:.4f} |", f"| salir igual y no volver | {r['volver_suma']:+.2f} | {r['p_volver']:.4f} |", "",
         (f"Mitades frente al plan: {r['mitades'][0]:+.2f} y {r['mitades'][1]:+.2f} pb. Volvió a entrar en {r['vuelve_en']:.0f} % de las operaciones "
         f"({r['vueltas']:.2f} vueltas por operación) y eso costó {r['costo_pb']:.2f} pb por operación. **{'Pasa' if r['pasa'] else 'No pasa'}.**"), "",
         "## Las 16 reglas en 2016–2021", "", "| regla | con vueltas | sin volver | vueltas |", "|---|---:|---:|---:|"]
    L += [f"| {_dice(p['regla'])} | {p['mas']:+.2f} | {p['sin_volver']:+.2f} | {p['vueltas']:.2f} |" for p in sorted(r["reglas"], key=lambda p: -p["mas"])]
    return "\n".join([*L, "", "En pb por operación frente al plan, con costos. Los activos son los de hoy, los que sobrevivieron. Es simulación.", ""])


def main(carpeta: Path) -> None:
    medido = json.loads(hm.MEDIDO.read_text(encoding="utf-8"))["activos"]
    uni = mk.universo([])
    vs = l2.bajar(list(uni), carpeta)
    ops, datos = l1.preparar(vs, uni, medido)
    l2.con_spy(datos, vs)
    r = estudio(ops, datos)
    RESUMEN.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    RESULTADOS.write_text(informe(r), encoding="utf-8")
    print(informe(r))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "datos"))
