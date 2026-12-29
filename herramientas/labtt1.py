"""LAB-TT1: ¿se puede saber de antemano cuánto tarda una operación en llegar a su objetivo o a su freno, y sirve para elegir?
(protocolo en investigacion/LAB_TT1.md). 2025+ sellado. No opera. Uso: uv run python -m herramientas.labtt1 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
import time
import zlib
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import mercados as hm
from herramientas.lab39 import bootstrap
from herramientas.laboj1 import holm
from probable import mercados as mk
from probable import tiempos as tt

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_TT1_resultados.md"
TABLA = RAIZ / "calibraciones" / "tiempos.json"
DESDE, SELLO = datetime(2016, 1, 1, tzinfo=UTC), datetime(2025, 1, 1, tzinfo=UTC)
ELIGE = (date(2018, 1, 1), date(2022, 1, 1))  # bolsa en años que LAB-TM1 no miró
JUICIO = date(2022, 1, 1)
VUELTAS, SEMILLA, BLOQUE = 20, 81231, 20
MARGEN, MITAD = 5.0, 5.0  # puntos: entre lo dicho y lo pasado / de la mitad que debía cerrar antes del tiempo dicho


def bajar(simbolos: list[str], carpeta: Path) -> dict[str, pd.DataFrame]:
    """De a un activo y con pausa: el cupo de Alpaca lo comparten las cuentas paper."""
    out = {}
    carpeta.mkdir(parents=True, exist_ok=True)
    for s in simbolos:
        ruta = carpeta / f"tt1_{s.replace('/', '_').lower()}.parquet"
        if not ruta.exists():
            v = hm.velas([s], DESDE, SELLO).get(s)
            time.sleep(3)
            if v is None:
                continue
            v.to_parquet(ruta, index=False)
        v = pd.read_parquet(ruta)
        assert v.timestamp.max() < pd.Timestamp(SELLO)
        out[s] = v
    return out


def anunciar(ops: pd.DataFrame, desde: date) -> pd.DataFrame:
    """Lo que se habría dicho de cada operación con lo ya cerrado antes de su trimestre."""
    tri = lambda d: date(d.year, 3 * ((d.month - 1) // 3) + 1, 1)
    x = ops.loc[ops.fecha >= desde].copy()
    x["tri"], partes = [tri(d) for d in x.fecha], []
    for t, g in x.groupby("tri"):
        tabla = tt.aprender(ops.loc[ops.sale < t])
        clases = {k: tt.estimar(tabla, *k) for k in set(zip(g.lectura, g.plazo, g.animo, g.grupo, strict=True))}
        es = [clases[k] for k in zip(g.lectura, g.plazo, g.animo, g.grupo, strict=True)]
        gen = [tabla.get(f"{a}|{b}") for a, b in zip(g.lectura, g.plazo, strict=True)]
        ok = np.array([e is not None and b is not None for e, b in zip(es, gen, strict=True)])
        g = g.loc[ok].copy()
        es, gen = [e for e, k in zip(es, ok, strict=True) if k], [b for b, k in zip(gen, ok, strict=True) if k]
        for f in tt.FINALES:
            g[f"p_{f}"], g[f"b_{f}"] = [e["p"][f] for e in es], [b["p"][f] for b in gen]
        g["mitad"] = [e["velas"][1] for e in es]
        g["mitad_objetivo"] = [e["velas_objetivo"][1] if e["velas_objetivo"] else np.nan for e in es]
        g["espera"] = [tt.ganancia_esperada(e, n, c) for e, n, c in zip(es, g.normal, g.lado, strict=True)]
        partes.append(g)
    return pd.concat(partes, ignore_index=True)


def brier(x: pd.DataFrame, pre: str) -> np.ndarray:
    return sum(((x.final == f) - x[f"{pre}_{f}"]) ** 2 for f in tt.FINALES).to_numpy(float)


def cumple(x: pd.DataFrame) -> dict:
    """Lo dicho contra lo pasado, en cinco grupos, y cuántas cerraron en la mitad del tiempo dicha o antes."""
    out = {}
    for f in ("objetivo", "freno"):
        q = pd.qcut(x[f"p_{f}"].rank(method="first"), 5, labels=False)
        out[f] = [(100 * float(g[f"p_{f}"].mean()), 100 * float((g.final == f).mean())) for _, g in x.groupby(q)]
    # Una mitad en velas enteras tiene empates: la mitad de los empates cuenta como «antes».
    antes = lambda v, m: 100 * float(((v < m) + 0.5 * (v == m)).mean())
    lle = x.loc[(x.final == "objetivo") & x.mitad_objetivo.notna()]
    out["tiempo"], out["tiempo_objetivo"] = antes(x.velas, x.mitad), antes(lle.velas, lle.mitad_objetivo)
    malos = [abs(a - b) for f in ("objetivo", "freno") for a, b in out[f]]
    out["peor"] = max(malos)
    out["si"] = out["peor"] <= MARGEN and all(abs(out[k] - 50) <= MITAD for k in ("tiempo", "tiempo_objetivo"))
    return out


def copias(x: pd.DataFrame, vs: dict[str, pd.DataFrame]) -> np.ndarray:
    """Media de copias de cada operación: mismo activo, duración y costo, en otra fecha al azar del mismo tramo."""
    out = pd.Series(np.nan, index=x.index)
    for s, g in x.groupby("simbolo"):
        v = vs[s]
        c = v.close.to_numpy(float)
        ej = np.append((v.open.to_numpy(float) if mk.es_cripto(s) else c)[1:], np.nan)
        f = v.timestamp.dt.date.to_numpy()
        a, b = int(np.searchsorted(f, x.fecha.min())), int(np.searchsorted(f, x.fecha.max()))
        rng = np.random.default_rng(zlib.crc32(s.encode()))
        n = g.velas.to_numpy()[:, None]
        z = a + (rng.random((len(g), VUELTAS)) * (b - 1 - n - a)).astype(int)
        out[g.index] = np.nanmean(ej[z + n] / ej[z], axis=1) * (1 - g.lado) / (1 + g.lado) - 1
    return out.to_numpy()


def _dia(x: pd.DataFrame, y: np.ndarray) -> np.ndarray:
    return pd.Series(y, index=x.fecha.to_numpy()).groupby(level=0).mean().sort_index().to_numpy()


def juzgar(viejo: pd.DataFrame, vs: dict[str, pd.DataFrame]) -> dict:
    """H2: ¿la clase de la operación dice más que el promedio de su lectura? H3: ¿elegir por lo que se espera ganar gana?"""
    v = viejo.reset_index(drop=True)
    r = {"H2": bootstrap(_dia(v, 100 * (brier(v, "b") - brier(v, "p"))), bloque=BLOQUE, semilla=SEMILLA)}
    e = v.loc[v.espera > 0].reset_index(drop=True)
    r["elegidas"], r["todas"], r["neto_todas"] = len(e), len(v), 1e4 * float(v.neto.mean())
    if e.fecha.nunique() < 10 * BLOQUE:
        return r | {"H3": None, "pasa": holm({"H2": r["H2"]["p"], "H3": 1.0})}
    ex = 1e4 * (e.neto.to_numpy() - copias(e, vs))
    neto = bootstrap(_dia(e, 1e4 * e.neto.to_numpy()), bloque=BLOQUE, semilla=SEMILLA)
    exc = bootstrap(_dia(e, ex), bloque=BLOQUE, semilla=SEMILLA)
    medio = date((ELIGE[0].year + ELIGE[1].year) // 2, 1, 1)
    r["H3"] = {"neto": neto["media"], "p_neto": neto["p"], "exceso": exc["media"], "p_exceso": exc["p"], "p": max(neto["p"], exc["p"]),
               "mitades": [float(ex[(e.fecha < medio) == k].mean()) for k in (True, False)]}
    r["pasa"] = holm({"H2": r["H2"]["p"], "H3": r["H3"]["p"]})
    r["pasa"]["H3"] = bool(r["pasa"]["H3"] and min(r["H3"]["mitades"]) > 0)
    return r


def informe(r: dict, c: dict[str, dict], nuevo: pd.DataFrame, tabla: dict) -> str:
    L = ["# LAB-TT1 · ¿Cuánto tarda en llegar al objetivo? (resultados)", "", "Protocolo: [LAB_TT1.md](LAB_TT1.md).", "",
         "## H1: ¿se cumple lo que dice?", "", "| tramo | dijo objetivo → pasó | dijo freno → pasó | cerró antes de la mitad dicha | llegó antes de la mitad dicha | H1 |", "|---|---|---|---|---|---|"]
    par = lambda z: ", ".join(f"{a:.0f}→{b:.0f}" for a, b in z)
    L += [f"| {n} | {par(x['objetivo'])} | {par(x['freno'])} | {x['tiempo']:.0f} % | {x['tiempo_objetivo']:.0f} % | {'se cumple' if x['si'] else 'no se cumple'} |" for n, x in c.items()]
    h, z = r["H2"], r["H3"]
    L += ["", "## H2 y H3: ¿sirve para elegir? (bolsa, 2018–2021)", "", "| prueba | resultado | p | Holm |", "|---|---|---|---|",
          f"| H2 dice más que el promedio de su lectura, puntos de Brier | {h['media']:+.3f} | {h['p']:.4f} | {'pasa' if r['pasa']['H2'] else 'no pasa'} |"]
    L += [f"| H3 las {r['elegidas']:,} elegidas de {r['todas']:,} | " + (f"{z['neto']:+.1f} pb tras costos, {z['exceso']:+.1f} frente a copias al azar (mitades {z['mitades'][0]:+.1f} y {z['mitades'][1]:+.1f}) | {z['p']:.4f}" if z else "muy pocas | 1")
          + f" | {'pasa' if r['pasa']['H3'] else 'no pasa'} |", "", f"Todas juntas dejaron {r['neto_todas']:+.1f} pb por operación.", "",
          "## Lo que pasó por mercado, 2022–2024 (sin prueba)", "", "| mercado | llegó al objetivo | tocó el freno | salió antes | velas hasta el objetivo, la mitad (corta / larga) |", "|---|---|---|---|---|"]
    for g, x in nuevo.groupby("grupo"):
        m = [x.velas[(x.final == "objetivo") & (x.plazo == p)].median() for p in mk.PLAZOS]
        a, b = (100 * float((x.final == f).mean()) for f in ("objetivo", "freno"))
        L.append(f"| {g} | {a:.0f} % | {b:.0f} % | {100 - a - b:.0f} % | {m[0]:.0f} / {m[1]:.0f} |")
    L += ["", "Una vela son 30 minutos; un día de bolsa, 13 velas.", ""]
    L += [f"- **{k.replace('|', ' ')}:** {tt.contar(e, False)}" for k, e in tabla.items() if k.count("|") == 1]
    return "\n".join([*L, "", "Los activos son los de hoy, los que sobrevivieron. Es simulación.", ""])


def main(carpeta: Path) -> None:
    medido = json.loads(hm.MEDIDO.read_text(encoding="utf-8"))["activos"]
    uni = mk.universo([s for s in medido if mk.es_cripto(s)])
    vs = bajar(list(uni), carpeta)
    ops = pd.concat([tt.cerradas(s, uni[s], v, mk.costo(s, uni[s], medido)) for s, v in vs.items()], ignore_index=True)
    bolsa = ops.loc[~ops.simbolo.map(mk.es_cripto)]
    viejo = anunciar(bolsa.loc[bolsa.sale < ELIGE[1]], ELIGE[0])
    nuevo = anunciar(ops, JUICIO)
    cri = nuevo.simbolo.map(mk.es_cripto)
    c = {"bolsa 2018–2021": cumple(viejo), "bolsa 2022–2024": cumple(nuevo.loc[~cri]), "coins 2022–2024": cumple(nuevo.loc[cri])}
    tabla = tt.aprender(ops)
    txt = informe(juzgar(viejo, vs), c, nuevo, tabla)
    RESULTADOS.write_text(txt, encoding="utf-8")
    TABLA.write_text(json.dumps({"hasta": "2024-12-31", "velas_minutos": 30, "clases": tabla}, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "datos"))
