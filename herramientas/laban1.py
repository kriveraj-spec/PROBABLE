"""LAB-AN1: el análisis paso a paso de Rivera, calificado a ciegas paso por paso (protocolo en investigacion/LAB_AN1.md).
79 activos, velas SIP diarias y de 15 minutos, 2016–2024. Reglas fijas; se juzga una vez en 2022–2024 y cada lectura solo
conoce los casos que ya habían terminado. Guarda la memoria con la que el análisis diario dice cuánto creerle.
Uso: uv run python -m herramientas.laban1 CARPETA"""

from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import laboj1, labpl1
from herramientas.lab4 import RAIZ
from herramientas.lab39 import bootstrap
from probable import analisis as an
from probable import dias, ojos

RESULTADOS = RAIZ / "investigacion" / "LAB_AN1_resultados.md"
CALIBRACION = RAIZ / "calibraciones" / "analisis.json"
CORTE, SEMILLA, BLOQUE = "2022-01-01", 81229, 20  # bloques del doble de lo que se solapan las lecturas
NOMBRE = {"tendencia": "1. Tendencia en días", "parecido": "2. Tramos parecidos", "objetivo": "3. Toca lo que debía", "corto": "4. Los 15 minutos",
          "conclusion": "5. Conclusión"}


def lo_corto(p: ojos.Panel) -> pd.DataFrame:
    """Lo que hicieron las velas de 15 minutos de cada sesión completa: desde el cierre anterior y en las dos últimas horas."""
    n, fin = np.arange(len(p.fechas)), p.velas_dia - 1
    c = np.log(p.c)
    cierre = np.where(p.completa, c[n, fin], np.nan)
    ayer = pd.Series(cierre).ffill().shift(1).to_numpy()
    return pd.DataFrame({"sesion": cierre - ayer, "dos_horas": cierre - c[n, fin - 8]}, index=p.fechas)


def _uno(x: tuple[str, pd.DataFrame, pd.DataFrame]) -> pd.DataFrame:
    a, d, corto = x
    return an.historia(d, corto).assign(activo=a)


def con_credibilidad(t: pd.DataFrame) -> pd.DataFrame:
    """Añade cuánto le habría creído a cada lectura y la base, solo con los casos que ya habían vencido ese día."""
    t = t.sort_values(["fecha", "activo"], kind="stable").reset_index(drop=True)
    por_vence = t.sort_values("vence", kind="stable")
    hasta = np.searchsorted(por_vence.vence.to_numpy(), t.fecha.to_numpy(), side="right")
    arriba = np.r_[0, np.cumsum(por_vence.real.to_numpy() > 0)]
    sube = np.where(hasta > 0, arriba[hasta] / np.maximum(hasta, 1), 0.5)
    t["base"] = np.where(t.lado > 0, sube, 1 - sube)
    t["cree"] = np.nan
    t["k"] = [an.clave(*f) if f[0] else "" for f in t[["lado", "tendencia", "parecido", "corto"]].itertuples(index=False)]
    for k, g in t.groupby("k"):
        if not k:
            continue
        v = g.sort_values("vence", kind="stable")
        m = np.searchsorted(v.vence.to_numpy(), g.fecha.to_numpy(), side="right")
        bien = np.r_[0, np.cumsum((v.lado * v.real > 0).to_numpy())]
        distintas = np.r_[0, np.cumsum(~v.fecha.duplicated().to_numpy())]
        t.loc[g.index, "cree"] = [an.creer(bien[i], i, distintas[i], b)["p"] for i, b in zip(m, t.base[g.index])]
    return t


def por_dia(t: pd.DataFrame, x) -> np.ndarray:
    return pd.Series(np.asarray(x, float), index=t.fecha.to_numpy()).groupby(level=0).mean().to_numpy()


def juzgar(v: pd.DataFrame) -> dict:
    """`v`: las lecturas del examen, con su credibilidad."""
    c = v.loc[v.accion != "esperar"]
    gana = c.lado * c.real
    m = v.loc[(v.lado != 0) & (v.corto != 0)]
    va = (m.lado * m.corto).to_numpy(float)
    o = v.loc[v.toco.notna()]
    y = v.loc[v.lado != 0]
    bien = (y.lado * y.real > 0).to_numpy(float)
    pruebas = {"H1": [por_dia(c, 1e4 * (gana - c.real)), por_dia(c, 1e4 * (c.lado - c.lado.mean()) * c.real)],
               "H2": [por_dia(m, 1e4 * (va - va.mean()) * m.lado * m.real)],
               "H3": [por_dia(o, 100 * ((o.toco == 1) - o.p_toca))],
               "H4": [por_dia(y, 100 * ((y.base - bien) ** 2 - (y.cree - bien) ** 2))]}
    h = {k: max((bootstrap(x, bloque=BLOQUE, semilla=SEMILLA) for x in xs), key=lambda r: r["p"]) for k, xs in pruebas.items()}
    return {"h": h, "pasa": laboj1.holm({k: x["p"] for k, x in h.items()})}


def pasos(v: pd.DataFrame) -> dict[str, dict]:
    """Por paso: cuántas veces opinó, cuántas acertó, cuánto acertaba repartir al azar los mismos lados (en el objetivo, lo que
    daban las simulaciones sin saber el rumbo) y cuánto decir siempre «sube»."""
    out = {}
    for p in an.PASOS:
        if p == "objetivo":
            x = v.loc[v.toco.notna()]
            a, b, c = (x.toco == 1).mean(), x.p_toca.mean(), None
        else:
            lado = v.lado.where(v.accion != "esperar", 0) if p == "conclusion" else v[p]
            x, lado = v.loc[lado != 0], lado[lado != 0]
            c = round(float((x.real > 0).mean()), 4)
            a, b = (lado * x.real > 0).mean(), an.al_azar(lado, c)
        out[p] = {"n": len(x), "acierto": round(float(a), 4), "base": round(float(b), 4), "siempre_sube": c}
    return out


def falla_primero(v: pd.DataFrame) -> pd.Series:
    """De las conclusiones equivocadas, qué paso fue el primero en apuntar mal."""
    c = v.loc[(v.accion != "esperar") & (v.lado * v.real <= 0)]
    mal = {p: ((c[p] * c.real < 0) if p != "objetivo" else c.toco.isin([0, -1])).to_numpy() for p in an.PASOS[:-1]}
    return pd.Series(np.select(list(mal.values()), list(mal), "ninguno")).value_counts(normalize=True)


def _p(x: float) -> str:
    return f"{100 * x:.1f} %"


def escribir(t: pd.DataFrame) -> list[str]:
    a, v = t.loc[t.vence < CORTE], t.loc[t.fecha >= CORTE]
    r = juzgar(v)
    L = ["# LAB-AN1 · El análisis paso a paso, calificado a ciegas (resultados)", "",
         f"{v.activo.nunique()} activos, {v.fecha.nunique()} cierres de 2022–2024, {len(v):,} lecturas a {an.PLAZO} sesiones. 2025 en adelante sigue sellado.", "",
         "| prueba | media | IC 90 % | p | Holm |", "|---|---|---|---|---|"]
    for k, n in (("H1", "seguir la conclusión, frente a comprar siempre y a repartir al azar los mismos lados (la peor), pb"),
                 ("H2", "los 15 minutos a favor frente a en contra, pb"), ("H3", "toca primero lo que debía, frente a lo simulado sin rumbo, puntos"),
                 ("H4", "la credibilidad se equivoca menos que la base, puntos de Brier")):
        x = r["h"][k]
        L.append(f"| {k} {n} | {x['media']:+.3f} | {x['ic90'][0]:+.3f} a {x['ic90'][1]:+.3f} | {x['p']:.4f} | {'pasa' if r['pasa'][k] else 'no pasa'} |")
    L += ["", "## Nota de cada paso", "", "| paso | opinó | acertó | al azar | diferencia | diferencia en 2016–2021 | siempre «sube» |", "|---|---|---|---|---|---|---|"]
    antes = pasos(a)
    for p, x in pasos(v).items():
        L.append(f"| {NOMBRE[p]} | {x['n']:,} | {_p(x['acierto'])} | {_p(x['base'])} | {100 * (x['acierto'] - x['base']):+.1f} | {100 * (antes[p]['acierto'] - antes[p]['base']):+.1f} | {'—' if x['siempre_sube'] is None else _p(x['siempre_sube'])} |")
    L += ["", "«Al azar» es repartir por sorteo los mismos «sube» y «baja»; en el paso 3, lo que daban las simulaciones sin saber el rumbo.", "",
          "| conclusión | veces | terminó arriba | movimiento medio |", "|---|---|---|---|"]
    for n in ("sube", "baja", "esperar"):
        x = v.loc[v.accion == n]
        if len(x):
            L.append(f"| {n} | {len(x):,} | {_p((x.real > 0).mean())} | {100 * x.real.mean():+.2f} % |")
    L += ["", "## Cómo van los altos y los bajos, y qué pasó después (para describir, sin prueba)", "",
          "| el gráfico venía | veces | terminó arriba | movimiento medio |", "|---|---|---|---|"]
    cortes = [(n, v.forma == n) for n in an.FORMAS.values()]
    cortes += [("rompió apenas un alto y se devolvió ese día", v.barrida < 0), ("rompió apenas un bajo y se devolvió ese día", v.barrida > 0), ("cualquier día", v.lado > -9)]
    L += [f"| {n} | {m.sum():,} | {_p((v.real[m] > 0).mean())} | {100 * v.real[m].mean():+.2f} % |" for n, m in cortes if m.any()]
    L += ["", "## Cuando la conclusión falló, qué paso apuntó mal primero", "", "| paso | parte de los fallos |", "|---|---|"]
    L += [f"| {NOMBRE.get(k, 'ninguno: los pasos no opinaron')} | {_p(x)} |" for k, x in falla_primero(v).items()]
    y = v.loc[v.lado != 0]
    q = np.digitize(y.cree, [0.4, 0.45, 0.5, 0.55, 0.6])
    L += ["", "## Lo que dijo la credibilidad y lo que pasó", "", "| dijo | veces | se cumplió |", "|---|---|---|"]
    L += [f"| {_p(y.cree[q == i].mean())} | {(q == i).sum():,} | {_p((y.lado * y.real > 0)[q == i].mean())} |" for i in range(6) if (q == i).any()]
    return [*L, "", "Fuente: velas SIP de Alpaca. Solo se publican resultados agregados. Es simulación: la lectura explica, no abre operaciones."]


def guardar(t: pd.DataFrame) -> None:
    v = t.loc[t.fecha >= CORTE]
    CALIBRACION.write_text(json.dumps({"version": "analisis-v1", "aprendido": "2016–2024, 79 activos", "memoria": an.recordar(t),
                                       "marcador": pasos(v)}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def main(carpeta: Path) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    laboj1.PAUSA = 0.6  # el cupo de Alpaca es de toda la cuenta y a la vez corre lo que está en vivo
    d = labpl1.diarias(carpeta)
    cts = laboj1.cortas(laboj1.INICIO, "2024-12-31")
    with ThreadPoolExecutor(4) as ej:
        cortos = dict(zip(dias.UNIVERSO, ej.map(lambda a: lo_corto(ojos.panel(laboj1.velas(a, carpeta), a, cts)), dias.UNIVERSO)))
    print(f"{len(d)} activos", flush=True)
    with ProcessPoolExecutor(4) as ej:
        t = pd.concat(ej.map(_uno, [(a, x, cortos[a]) for a, x in d.items()]), ignore_index=True)
    t = con_credibilidad(t)
    L = escribir(t)
    RESULTADOS.write_text("\n".join(L) + "\n", encoding="utf-8")
    guardar(t)
    print("\n".join(L), flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "datos")
