"""LAB-43: rincones de dirección a 2 horas por activo, hora y movimiento del día (protocolo en investigacion/LAB43.md).
Elige y congela la tabla de `rincones-v1` para la liga en vivo. No prueba ventaja: eso lo hace la liga.
Uso: uv run python -m herramientas.lab43 CARPETA_PARQUETS"""

from __future__ import annotations

import json
import sys
from math import comb
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from herramientas.lab39 import costo
from probable import intradia

RAIZ = Path(__file__).resolve().parents[1]
TABLA = RAIZ / "calibraciones" / "lab43_rincones.json"
RESULTADOS = RAIZ / "investigacion" / "LAB43_resultados.md"
VERSION = "rincones-v1"
FRANJAS = (1, 5, 9, 13, 17)
FIN_CORTES, FIN = "2022-01-01", "2025-01-01"  # cortes con 2016–2021; nada de 2025+ (sellado)
BLOQUES = (("2016–2019", "2016-01-01", "2020-01-01"), ("2020–2021", "2020-01-01", "2022-01-01"),
           ("2022–2024", "2022-01-01", "2025-01-01"))
N_RINCONES = 16 * len(FRANJAS) * 3
ALFA = 0.05 / N_RINCONES
MIN_FECHAS = 150


def decisiones(barras: pd.DataFrame) -> pd.DataFrame:
    """Una fila por (fecha, franja de decisión): mov desde el cierre de la vela de 9:30 y r a 8 velas."""
    d = barras.copy()
    t = pd.to_datetime(d["timestamp"], utc=True).dt.tz_convert(intradia.ZONA)
    m = t.dt.hour * 60 + t.dt.minute - (9 * 60 + 30)
    d = d.assign(fecha=t.dt.normalize().dt.tz_localize(None), franja=m // 15)
    d = d.loc[(m >= 0) & (m < 390) & (m % 15 == 0)].sort_values("timestamp").reset_index(drop=True)
    d = d.loc[d.fecha < FIN]
    g = d.groupby("fecha")
    c0 = d.loc[d.franja == 0].set_index("fecha")["close"]
    d["c0"] = d.fecha.map(c0)
    d["futuro"] = g["close"].shift(-intradia.BARRAS)
    d["franja_fin"] = g["franja"].shift(-intradia.BARRAS)
    x = d.loc[d.franja.isin(FRANJAS) & (d.franja_fin - d.franja == intradia.BARRAS)].copy()
    x["mov"] = x.close / x.c0 - 1
    x["r"] = x.futuro / x.close - 1
    x["activo"] = str(barras["symbol"].iloc[0])
    return x[["fecha", "franja", "activo", "mov", "r"]].dropna().reset_index(drop=True)


def cortes(x: pd.DataFrame) -> dict[str, dict[str, list[float]]]:
    """Terciles de mov por (activo, franja), solo con 2016–2021."""
    base = x.loc[x.fecha < FIN_CORTES]
    out: dict[str, dict[str, list[float]]] = {}
    for (a, f), g in base.groupby(["activo", "franja"]):
        out.setdefault(a, {})[str(int(f))] = [float(g.mov.quantile(1 / 3)), float(g.mov.quantile(2 / 3))]
    return out


def tercil(mov: float, c: list[float]) -> int:
    return 0 if mov <= c[0] else (1 if mov <= c[1] else 2)


def con_tercil(x: pd.DataFrame, cc: dict) -> pd.DataFrame:
    ok = [a in cc and str(int(f)) in cc[a] for a, f in zip(x.activo, x.franja)]
    x = x.loc[ok].copy()
    x["tercil"] = [tercil(m, cc[a][str(int(f))]) for m, a, f in zip(x.mov, x.activo, x.franja)]
    return x


def elegir(x: pd.DataFrame) -> tuple[list[dict], pd.DataFrame]:
    """Aplica las tres reglas del protocolo a cada rincón. Devuelve los elegidos y la tabla de todos."""
    filas, elegidos = [], []
    for (a, f, k), g in x.groupby(["activo", "franja", "tercil"]):
        c = costo(a)
        d = 1 if g.r.mean() >= 0 else -1
        neto = d * g.r - c
        _t, p = stats.ttest_1samp(neto, 0.0, alternative="greater")
        bloques = {}
        for nombre, ini, fin in BLOQUES:
            b = g.loc[(g.fecha >= ini) & (g.fecha < fin)]
            bloques[nombre] = (len(b), float(1e4 * (d * b.r.mean() - c)) if len(b) else float("nan"))
        fila = {"activo": a, "franja": int(f), "tercil": int(k), "dir": d, "fechas": len(g),
                "neto_pb": float(1e4 * neto.mean()), "p": float(p),
                **{f"neto_{n}": v[1] for n, v in bloques.items()}, **{f"n_{n}": v[0] for n, v in bloques.items()}}
        fila["entra"] = bool(p < ALFA and all(n >= MIN_FECHAS and v > 0 for n, v in bloques.values()))
        filas.append(fila)
        if fila["entra"]:
            elegidos.append({"activo": a, "franja": int(f), "tercil": int(k), "dir": d})
    return elegidos, pd.DataFrame(filas)


def persistencia(x: pd.DataFrame) -> dict:
    """¿El signo de media(r) − deriva de cada rincón en 2022–24 coincide con el de 2016–21? Binomial frente al 50 %."""
    x = x.assign(der=x.r - x.groupby(["activo", "franja"]).r.transform("mean"))
    a = x.loc[x.fecha < FIN_CORTES].groupby(["activo", "franja", "tercil"]).der.mean()
    b = x.loc[x.fecha >= FIN_CORTES].groupby(["activo", "franja", "tercil"]).der.mean()
    j = pd.concat([a.rename("a"), b.rename("b")], axis=1).dropna()
    n, k = len(j), int((np.sign(j.a) == np.sign(j.b)).sum())
    p = sum(comb(n, i) for i in range(k, n + 1)) / 2**n if n else 1.0
    return {"rincones": n, "coinciden": k, "p": float(p)}


def informe(x: pd.DataFrame, elegidos: list[dict], todos: pd.DataFrame, pers: dict) -> str:
    top = todos.sort_values("p").head(15)
    lineas = ["# LAB-43 · resultados", "",
              "Generado por `herramientas/lab43.py` con el protocolo de `investigacion/LAB43.md` (fusionado antes de la corrida).",
              "", (f"Decisiones 2016–2024: {len(x)} en {x.activo.nunique()} activos. Rincones evaluados: {len(todos)} "
              f"(umbral Bonferroni p < {ALFA:.1e})."), "",
              f"- **Rincones que entran a `{VERSION}`: {len(elegidos)}.**",
              (f"- Persistencia del signo (2016–21 frente a 2022–24, sin la deriva): {pers['coinciden']} de "
              f"{pers['rincones']} coinciden ({100 * pers['coinciden'] / max(pers['rincones'], 1):.0f} %), p binomial "
              f"{pers['p']:.3f}. Con 50 % no hay estructura persistente."), "",
              "Esto no demuestra ventaja: los años ya se habían mirado. La tabla congelada compite en la liga en vivo.", "",
              "## Los 15 rincones más fuertes (antes de las reglas de bloques)", "",
              "| activo | franja | tercil | dir | fechas | neto (pb) | p | 2016–19 | 2020–21 | 2022–24 | ¿entra? |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for r in top.itertuples(index=False):
        d = r._asdict()
        lineas.append(f"| {d['activo']} | {d['franja']} | {d['tercil']} | {d['dir']:+d} | {d['fechas']} | "
                      f"{d['neto_pb']:+.1f} | {d['p']:.1e} | {d['neto_2016–2019']:+.1f} | {d['neto_2020–2021']:+.1f} | "
                      f"{d['neto_2022–2024']:+.1f} | {'sí' if d['entra'] else 'no'} |")
    lineas += ["", "Tercil 0 = el día venía más bajista hasta esa hora; 2 = más alcista. Netos en pb por apuesta."]
    return "\n".join(lineas) + "\n"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    carpeta = Path(sys.argv[1])
    x = pd.concat([decisiones(pd.read_parquet(f)) for f in sorted(carpeta.glob("*_15m_sip_*.parquet"))],
                  ignore_index=True)
    cc = cortes(x)
    x = con_tercil(x, cc)
    elegidos, todos = elegir(x)
    pers = persistencia(x)
    TABLA.parent.mkdir(exist_ok=True)
    TABLA.write_text(json.dumps({"version": VERSION, "protocolo": "investigacion/LAB43.md", "cortes": cc,
                                 "rincones": elegidos}, ensure_ascii=False, indent=1), encoding="utf-8")
    RESULTADOS.write_text(informe(x, elegidos, todos, pers), encoding="utf-8")
    print(RESULTADOS.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
