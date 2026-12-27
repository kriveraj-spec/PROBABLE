"""LAB-GB1 · miles de vidas practicando operaciones completas a ciegas y un examen final en 2022–2024.

Desde la adenda 1 (LAB-GB1b) ninguna vida repite días, y solo se examina si lo elegido gana algo en vidas nuevas.
Protocolo: investigacion/LAB_GB1.md. Corre en la nube (laboratorio.yml, opción `labgb1`). No opera.

    uv run python -m herramientas.labgb1 datos
"""

from __future__ import annotations

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab39 import bootstrap
from probable import gimnasio as gm
from probable import practica_ciega as pc

RAIZ = Path(__file__).resolve().parents[1]
RESUMEN = RAIZ / "calibraciones" / "labgb1b_resumen.json"
RESULTADOS = RAIZ / "investigacion" / "LAB_GB1b_resultados.md"
VIDAS, REPASO, TANDA, MINUTOS = 40000, 400, 8, 60
SEMILLA = 20261227
MIN_OPS, MIN_SESIONES, ALFA = 100, 60, 0.025  # segundo examen con los mismos años: la mitad del 5 %
HITOS = (300, 1000, 3000, 10000, 30000, 50000)
MIN_ACTIVA = 30  # operaciones por vida para contar como «la mejor que sí opera»
_P: pc.Datos | None = None  # lo heredan los procesos hijos


def _vida(x: tuple[tuple, int]) -> dict:
    return pc.vida(_P, x[0], np.random.default_rng([SEMILLA, x[1]]))


def practicar(ej, vidas: int, minutos: float) -> tuple[gm.Gimnasio, list[dict], dict, dict[str, float]]:
    """Cada tanda elige 8 formas de aprender, las vive y anota sus notas (en milésimas de R por oportunidad)."""
    g = gm.Gimnasio(pc.RASGOS, SEMILLA, conjuntos=list(pc.CONJUNTOS), n_plazos=len(pc.COLUMNAS))
    rng = np.random.default_rng(SEMILLA)
    inicio, curva = time.monotonic(), []
    total = {"ops": 0, "ganadas": 0, "oportunidades": 0}
    entradas: dict[str, float] = {}
    while g.corridas < vidas and time.monotonic() - inicio < 60 * minutos:
        cs = [g.elegir(rng) for _ in range(min(TANDA, vidas - g.corridas))]
        for c, r in zip(cs, ej.map(_vida, [(c, g.corridas + i) for i, c in enumerate(cs)]), strict=True):
            g.anotar(c, 1000 * r["nota"])
            g.corridas += 1
            entradas[g.clave(c)] = entradas.get(g.clave(c), 0) + r["ops"]
            for k in total:
                total[k] += r[k]
            if g.corridas in HITOS:
                m = g.mejor()
                s = g.stats.get(g.clave(m), [0, 0.0, 0.0])
                curva.append({"vidas": g.corridas, "config": g.clave(m), "nota": s[1] / max(s[0], 1)})
                print(f"{g.corridas} vidas, {(time.monotonic() - inicio) / 60:.1f} min: {g.clave(m)}", flush=True)
    return g, curva, total, {k: n / g.stats[k][0] for k, n in entradas.items()}


def mejor_activa(g: gm.Gimnasio, por_vida: dict[str, float]) -> tuple:
    """La de mejor nota entre las que de verdad operan: si lo aprendido es esperar, esto dice cuánto costaba no hacerlo."""
    cand = [(s[1] / (s[0] + 2), k) for k, s in g.stats.items() if s[0] >= 10 and por_vida.get(k, 0) >= MIN_ACTIVA]
    return g.de_clave(max(cand)[1]) if cand else pc.DEFECTO


def repasar(ej, c: tuple, n: int) -> dict:
    """Vidas nuevas, con semillas que la práctica no usó."""
    r = pd.DataFrame(list(ej.map(_vida, [(c, 10**6 + i) for i in range(n)])))
    return {"vidas": n, "nota": 1000 * float(r.nota.mean()), "error": 1000 * float(r.nota.std(ddof=1) / np.sqrt(n)),
            "neto": 1000 * float(r.neto.mean()), "extra": 1000 * float(r.extra.mean()), "ops": float(r.ops.mean())}


def medir(ops: pd.DataFrame) -> dict:
    if len(ops) < 2 or ops.sesion.nunique() < 2:
        return {"ops": len(ops), "sesiones": int(ops.sesion.nunique()) if len(ops) else 0}
    por = ops.groupby("sesion")[["R", "extra"]].mean()
    neto, extra = (bootstrap(por[k].to_numpy(), bloque=20, replicas=5000, semilla=SEMILLA) for k in ("R", "extra"))
    return {"ops": len(ops), "sesiones": len(por), "gana_%": 100 * float((ops.R > 0).mean()), "compra_%": 100 * float((ops.col % 2 == 0).mean()),
            "R": float(ops.R.mean()), "extra": float(ops.extra.mean()), "R_sesion": neto["media"], "p_neto": neto["p"],
            "extra_sesion": extra["media"], "p_extra": extra["p"]}


def veredicto(m: dict) -> dict:
    if m["ops"] < MIN_OPS or m["sesiones"] < MIN_SESIONES:
        return {"H1": False, "H2": False, "pasa": False, "motivo": "casi no entra: muy pocas operaciones para juzgar"}
    p = {"H1": m["p_neto"], "H2": m["p_extra"]}
    a, b = sorted(p, key=p.get)
    ok = {a: p[a] < ALFA / 2}
    ok[b] = ok[a] and p[b] < ALFA
    ok = {"H1": ok["H1"] and m["R_sesion"] > 0, "H2": ok["H2"] and m["extra_sesion"] > 0}
    return {**ok, "pasa": all(ok.values()), "motivo": ""}


def referencias(p: pc.Datos) -> dict[str, pd.DataFrame]:
    """Con las mismas reglas de operación y sin aprender: la inclinación de trader.py y comprar siempre, por plan."""
    filas = np.arange(len(p.d.F))
    inclina = p.d.F[:, p.d.nombres.index("inclina")]
    out = {}
    for j, plan in enumerate(pc.PLANES):
        compra, venta = 2 * j, 2 * j + 1
        q = np.where(inclina > 0, compra, np.where(inclina < 0, venta, -1))
        out[f"seguir la inclinación · {plan.nombre}"] = pc.examinar(p, filas, q, np.zeros(len(filas)))
        out[f"comprar siempre · {plan.nombre}"] = pc.examinar(p, filas, np.full(len(filas), compra), np.zeros(len(filas)))
    return out


def nombre(clave: str) -> str:
    c, o, v, u = gm.Gimnasio.de_clave(clave)
    return f"{c}, olvido {o}, previa {v:.0f}, margen {u * pc.MARGEN:.2f} R"


def estudio(p: pc.Datos, spy: pd.Series, vidas: int = VIDAS, repaso: int = REPASO, minutos: float = MINUTOS) -> dict:
    global _P
    _P = p
    with ProcessPoolExecutor(os.cpu_count(), mp_context=get_context("fork")) as ej:
        g, curva, total, por_vida = practicar(ej, vidas, minutos)
        c, activa = g.mejor(), mejor_activa(g, por_vida)
        rep = {"elegida": repasar(ej, c, repaso), "activa": repasar(ej, activa, repaso), "defecto": repasar(ej, pc.DEFECTO, repaso)}
    res = {"vidas": g.corridas, **total, "elegida": g.clave(c), "activa": g.clave(activa), "curva": curva, "repaso": rep}
    miradas: dict[str, list[float]] = {}
    for k, (m, suma, _) in g.stats.items():
        z = miradas.setdefault(k.split("|")[0], [0, 0.0])
        z[0], z[1] = z[0] + m, z[1] + suma
    res["miradas"] = {k: {"vidas": int(m), "nota": x / m} for k, (m, x) in miradas.items()}
    if rep["elegida"]["nota"] <= 2 * rep["elegida"]["error"]:
        return res  # no aprendió nada que examinar: 2022–2024 no se vuelve a mirar
    ops = pc.examen(p, c)
    res["examen"] = medir(ops)
    res["veredicto"] = veredicto(res["examen"])
    res["referencias"] = {"la mejor que sí opera": medir(pc.examen(p, activa)), "forma por defecto": medir(pc.examen(p, pc.DEFECTO)), **{k: medir(x) for k, x in referencias(p).items()}}
    n = int((p.d.fechas >= np.datetime64(gm.CORTE)).sum())
    s = spy.loc[spy.index >= gm.CORTE]
    res["cuenta"] = {**pc.cuenta(ops, n), "spy": 10000 * float(s.iloc[-1] / s.iloc[0]), "spy_caida": float((s / s.cummax() - 1).min())}
    grupos = {"plan y lado": ops.col.map(lambda k: pc.NOMBRES[k]), "año": pd.DatetimeIndex(ops.fecha).year}
    res["cortes"] = {k: {str(v): {"ops": len(x), "gana_%": 100 * float((x.R > 0).mean()), "R": float(x.R.mean()), "extra": float(x.extra.mean())}
                         for v, x in ops.groupby(np.asarray(q))} for k, q in grupos.items()}
    return res


def examen_en_tabla(r: dict) -> list[str]:
    e, v = r["examen"], r["veredicto"]
    t = ["", "## Examen en 2022–2024, una sola vez", "",
         "| quién decide | operaciones | gana | compras | R por operación | sobre un día cualquiera | p gana | p sobre un día cualquiera |",
         "|---|---:|---:|---:|---:|---:|---:|---:|"]

    def fila(n: str, m: dict) -> str:
        if "R" not in m:
            return f"| {n} | {m['ops']} | | | | | | |"
        return (f"| {n} | {m['ops']:,} | {m['gana_%']:.1f} % | {m['compra_%']:.0f} % | {m['R']:+.3f} | {m['extra']:+.3f} | {m['p_neto']:.4f} | {m['p_extra']:.4f} |")
    t += [fila("**lo que aprendió**", e)] + [fila(k, m) for k, m in r["referencias"].items()]
    t += ["", f"**H1 (gana después de costos): {'pasa' if v['H1'] else 'no pasa'}. H2 (mejor que un día cualquiera): {'pasa' if v['H2'] else 'no pasa'}. "
              f"Veredicto: {'PASA' if v['pasa'] else 'NO PASA'}.** {v['motivo']}".rstrip(), "",
          (f"Cuenta ficticia de US$ 10.000: termina en {r['cuenta']['final']:,.0f} con {r['cuenta']['tomadas']:,} operaciones y una caída de {100 * r['cuenta']['caida']:.1f} % "
           f"(medida solo al cerrar cada operación). SPY: {r['cuenta']['spy']:,.0f}, caída {100 * r['cuenta']['spy_caida']:.1f} %.")]
    t += ["", "## Cortes del examen (describen, no deciden)", ""]
    for k, d in r["cortes"].items():
        t += [f"| {k} | operaciones | gana | R | sobre un día cualquiera |", "|---|---:|---:|---:|---:|"]
        t += [f"| {n} | {x['ops']:,} | {x['gana_%']:.1f} % | {x['R']:+.3f} | {x['extra']:+.3f} |" for n, x in d.items()] + [""]
    return t


def informe(r: dict) -> str:
    q = r["repaso"]
    t = ["# LAB-GB1b · Práctica a ciegas sin días repetidos (resultados)", "",
         "Generado por `herramientas/labgb1.py` con el protocolo de `investigacion/LAB_GB1.md`, escrito antes de la corrida. R = ganancia neta entre lo arriesgado.", "",
         (f"Vivió **{r['vidas']:,} vidas** a ciegas en 2016–2021: {r['oportunidades']:,} decisiones y {r['ops']:,} operaciones simuladas, "
         f"{100 * r['ganadas'] / max(r['ops'], 1):.1f} % ganadoras."), "", f"**Forma elegida:** {nombre(r['elegida'])}. **La mejor que sí opera:** {nombre(r['activa'])}.", "",
         "## ¿Mejoró practicando?", "", "Nota: milésimas de R por oportunidad; el menor entre lo ganado y lo ganado sobre un día cualquiera.", "",
          "| vidas | mejor forma hasta ahí | su nota |", "|---:|---|---:|"]
    t += [f"| {c['vidas']:,} | {nombre(c['config'])} | {c['nota']:+.2f} |" for c in r["curva"]]
    t += ["", "| en vidas nuevas | nota | error | R neto | sobre un día cualquiera | operaciones por vida |", "|---|---:|---:|---:|---:|---:|"]
    t += [f"| {k} | {x['nota']:+.2f} | {x['error']:.2f} | {x['neto']:+.2f} | {x['extra']:+.2f} | {x['ops']:.0f} |"
          for k, x in (("la elegida", q["elegida"]), ("la mejor que sí opera", q["activa"]), ("la de defecto", q["defecto"]))]
    t += ["", "| qué mira | vidas | nota media |", "|---|---:|---:|"]
    t += [f"| {k} | {x['vidas']:,} | {x['nota']:+.2f} |" for k, x in sorted(r["miradas"].items(), key=lambda z: -z[1]["nota"])]
    if "examen" not in r:
        t += ["", "**No hubo examen.** Lo elegido no gana nada en vidas nuevas (su nota no llega a dos errores sobre cero), así que 2022–2024 no se volvió a mirar. Veredicto: **NO PASA**."]
    else:
        t += examen_en_tabla(r)
    t += ["", "Quedan fuera los titulares, el footprint, los ojos dentro del día y los niveles del PR 280. Fuente: velas diarias SIP de Alpaca; solo se publican agregados."]
    return "\n".join(t) + "\n"


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    from herramientas import lab65

    b = lab65.barras(Path(carpeta))
    p = pc.preparar(b)
    print(f"{len(p.d.activos)} activos, {len(p.d.F):,} decisiones posibles, {len(p.d.nombres)} lecturas", flush=True)
    s = b.loc[b.symbol == "SPY"]
    spy = pd.Series(s.close.to_numpy(float), index=pd.to_datetime(s.timestamp, utc=True).dt.tz_convert("America/New_York").dt.normalize().dt.tz_localize(None)).sort_index()
    r = estudio(p, spy)
    RESUMEN.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    RESULTADOS.write_text(informe(r), encoding="utf-8")
    print(informe(r))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
