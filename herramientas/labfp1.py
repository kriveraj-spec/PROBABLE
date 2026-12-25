"""LAB-FP1: ¿leer el footprint anticipa algo que el precio y el volumen solos no digan? (investigacion/LAB_FP1.md).
Todas las operaciones de BTCUSDT y ETHUSDT en Binance: aprende en 2019–2021 y se juzga una vez en 2022–2024.
Las operaciones se leen al vuelo y no se guardan. Uso: uv run python -m herramientas.labfp1 CARPETA"""

from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import date, timedelta
from itertools import pairwise
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import operaciones as op
from herramientas.lab4 import RAIZ
from herramientas.lab39 import bootstrap
from probable import footprint as fp

RESULTADOS = RAIZ / "investigacion" / "LAB_FP1_resultados.md"
MONEDAS = ("BTCUSDT", "ETHUSDT")
INICIO, CORTE, FIN = date(2019, 1, 1), "2022-01-01", date(2025, 1, 1)
COSTE = 20.0  # pb ida y vuelta: la comisión básica de Binance. Alpaca cobra unos 50
SEMILLA = 81224
L2 = 1e-3
PRECIO = ["r1", "r4", "r16", "r96", "cierre", "cuerpo", "vrel", "r1_vrel", "seno", "coseno"]
HUELLA = ["delta_rel", "delta_vrel", "delta_raro", "cvd_corta", "cvd_larga", "vuelta", "absorcion", "absorbe", "deseq",
          "apilados", "divergencia", "poc_pos", "sin_terminar", "grandes"]
RANGO = ["rg1", "rg4", "rg16", "rg96", "rg672", "vrel", "seno", "coseno", "seno2", "coseno2"]
RANGO_HUELLA = ["a_delta", "a_corta", "a_larga", "a_deseq", "a_vuelta", "racha", "concentra", "parte_grandes", "nrel"]


# ---------------------------------------------------------------- de operaciones a lecturas
def tramo(arg: tuple[str, date, date]) -> pd.DataFrame:
    """Lecturas de 15 min de [desde, hasta). El alto del nivel y el umbral de «grande» salen siempre del día previo."""
    simbolo, desde, hasta = arg
    partes, paso, grande, d = [], None, None, desde - timedelta(days=1)
    while d < hasta:
        x = op.binance_dia(simbolo, d)
        if x is not None and len(x):
            datos = [x[c].to_numpy() for c in ("t", "precio", "cantidad", "lado")]
            if d >= desde and paso:
                partes.append(fp.lecturas(fp.construir(*datos, paso, np.datetime64(d), 96, grande=grande)))
            v = x.precio.groupby((x.t - pd.Timestamp(d)) // pd.Timedelta(minutes=15))
            paso = fp.paso_redondo(float((v.max() - v.min()).median()), minimo=0.01)
            grande = float((x.precio * x.cantidad).quantile(0.99))
        d += timedelta(days=1)
    return pd.concat(partes) if partes else pd.DataFrame()


def reunir(simbolo: str, carpeta: Path) -> pd.DataFrame:
    ruta = carpeta / f"footprint_{simbolo.lower()}.parquet"
    if ruta.exists():
        return pd.read_parquet(ruta)
    meses = pd.date_range(INICIO, FIN, freq="MS").date
    with ProcessPoolExecutor(os.cpu_count()) as ej:
        partes = []
        for m, p in zip(meses, ej.map(tramo, [(simbolo, a, b) for a, b in pairwise(meses)])):
            partes.append(p)
            print(simbolo, m, len(p), flush=True)
    l = pd.concat(partes).sort_index()
    carpeta.mkdir(parents=True, exist_ok=True)
    l.to_parquet(ruta)
    return l


# ---------------------------------------------------------------- rasgos y objetivos
def _corta(x: pd.Series, n: float = 5.0) -> pd.Series:
    return x.clip(-n, n)


def rasgos(l: pd.DataFrame) -> pd.DataFrame:
    """Rasgos al cierre de cada vela y lo que pasó después. Solo filas con historia y futuro sin huecos."""
    completo = pd.date_range(l.index.min(), l.index.max(), freq="15min")
    hay = l.volumen.reindex(completo).fillna(0) > 0
    l = l.reindex(completo)
    l[["delta", "volumen", "n"]] = l[["delta", "volumen", "n"]].fillna(0.0)
    l = fp.ventanas(l)
    p = np.log(l.close)
    r1 = p.diff()
    s = np.sqrt((r1**2).rolling(96, min_periods=90).mean())
    vm = l.volumen.rolling(96, min_periods=90).mean()
    rango = (l.high - l.low)
    x = pd.DataFrame(index=completo)
    for n in (1, 4, 16, 96):
        x[f"r{n}"] = _corta(p.diff(n) / (s * n**0.5))
    x["cierre"] = l.cierre_pos - 0.5
    x["cuerpo"] = ((l.close - l.open) / rango.where(rango > 0)).fillna(0.0)
    x["vrel"] = _corta(np.log(l.volumen.where(hay) / vm), 3)
    x["r1_vrel"] = x.r1 * x.vrel
    h = 2 * np.pi * (completo.hour * 60 + completo.minute) / 1440
    x["seno"], x["coseno"], x["seno2"], x["coseno2"] = np.sin(h), np.cos(h), np.sin(2 * h), np.cos(2 * h)
    x["delta_rel"] = l.delta_rel
    x["delta_vrel"] = l.delta_rel * x.vrel
    x["delta_raro"] = _corta(l.delta_rel / l.delta_rel.rolling(96, min_periods=90).std())
    x["absorbe"] = l.absorbe_ventas.astype(float) - l.absorbe_compras.astype(float)
    for c in ("cvd_corta", "cvd_larga", "vuelta", "absorcion", "deseq", "apilados", "divergencia", "poc_pos",
              "sin_terminar", "grandes", "concentra", "parte_grandes"):
        x[c] = l[c].astype(float)
    lr = np.log((rango / l.close).where(rango > 0))
    for n in (1, 4, 16, 96, 672):
        x[f"rg{n}"] = lr.rolling(n, min_periods=max(1, int(0.9 * n))).mean()
    for a, b in (("a_delta", "delta_rel"), ("a_corta", "cvd_corta"), ("a_larga", "cvd_larga"), ("a_deseq", "deseq"),
                 ("a_vuelta", "vuelta")):
        x[a] = x[b].abs()
    x["racha"] = np.minimum(np.maximum(l.racha_compra, l.racha_venta), 8)
    x["nrel"] = _corta(np.log(l.n.where(hay) / l.n.rolling(96, min_periods=90).mean()), 3)
    # Después: el precio de salida es el cierre de la vela 1 o 4 siguiente.
    x["s"] = s
    x["f15"], x["f60"] = p.shift(-1) - p, p.shift(-4) - p
    x["y15"], x["y60"] = _corta(x.f15 / s), _corta(x.f60 / (2 * s))
    alto = l.high[::-1].rolling(4, min_periods=4).max()[::-1].shift(-1)
    bajo = l.low[::-1].rolling(4, min_periods=4).min()[::-1].shift(-1)
    x["yr"] = np.log(((alto - bajo) / l.close).where(alto > bajo))
    return x.loc[hay].dropna()


# ---------------------------------------------------------------- modelos y prueba
def ridge(x: pd.DataFrame, y: pd.Series, cols: list[str]) -> dict:
    a = x[cols].to_numpy(float)
    m, d = a.mean(0), np.maximum(a.std(0), 1e-9)
    z = (a - m) / d
    b = np.linalg.solve(z.T @ z / len(z) + L2 * np.eye(len(cols)), z.T @ (y.to_numpy() - y.mean()) / len(z))
    return {"cols": cols, "m": m, "d": d, "b": b, "c": float(y.mean())}


def aplicar(m: dict, x: pd.DataFrame) -> np.ndarray:
    return m["c"] + (x[m["cols"]].to_numpy(float) - m["m"]) / m["d"] @ m["b"]


OBJETIVOS = {"y15": (PRECIO, HUELLA), "y60": (PRECIO, HUELLA), "yr": (RANGO, RANGO_HUELLA)}


def juzgar(datos: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, dict]:
    """Aprende antes de CORTE, predice después. Un modelo por moneda, el mismo diseño para todas."""
    out, modelos = [], {}
    for a, x in datos.items():
        dis, ver = x.loc[x.index < pd.Timestamp(CORTE, tz="UTC") - pd.Timedelta(hours=2)], x.loc[CORTE:]
        e = ver[["f15", "f60", "s", "y15", "y60", "yr", "r1", *HUELLA]].assign(moneda=a, dia=ver.index.floor("D"))
        for y, (base, mas) in OBJETIVOS.items():
            for nombre, cols in (("base", base), ("huella", base + mas)):
                m = ridge(dis, dis[y], cols)
                modelos[a, y, nombre] = m
                e[f"{y}_{nombre}"] = aplicar(m, ver)
            e[f"{y}_nada"] = dis[y].mean()
        out.append(e)
    return pd.concat(out), modelos


def diario(e: pd.DataFrame, x: pd.Series) -> np.ndarray:
    """Una observación por día: primero la media de cada moneda y luego entre monedas."""
    return x.groupby([e.dia.to_numpy(), e.moneda.to_numpy()]).mean().groupby(level=0).mean().to_numpy()


def mejora(e: pd.DataFrame, y: str, contra: str = "base") -> dict:
    a, b = (e[y] - e[f"{y}_huella"]) ** 2, (e[y] - e[f"{y}_{contra}"]) ** 2
    r = bootstrap(diario(e, b - a), bloque=10, semilla=SEMILLA)
    return {**r, "a": diario(e, a).mean(), "b": diario(e, b).mean()}


def dinero(e: pd.DataFrame, coste: float, modelo: str = "huella") -> dict:
    """Entrar una hora cuando el movimiento esperado supera el coste. Cada señal usa un cuarto del capital de su moneda."""
    esperado = 1e4 * e[f"y60_{modelo}"] * 2 * e.s
    entra = esperado.abs() > coste
    bruto = np.sign(esperado) * 1e4 * e.f60
    neto = (bruto - coste).where(entra, 0.0) / 4
    d = neto.groupby([e.dia.to_numpy(), e.moneda.to_numpy()]).sum().groupby(level=0).mean().to_numpy()
    r = bootstrap(d, bloque=10, semilla=SEMILLA) if entra.any() else {"media": 0.0, "p": 1.0}
    return {**r, "ops": int(entra.sum()), "bruto": float(bruto[entra].mean()) if entra.any() else 0.0,
            "acierto": float((bruto[entra] > 0).mean()) if entra.any() else 0.0}


def holm(ps: dict[str, float], alfa: float = 0.05) -> dict[str, bool]:
    out, sigue = {}, True
    for i, (k, p) in enumerate(sorted(ps.items(), key=lambda kv: kv[1])):
        sigue = sigue and p < alfa / (len(ps) - i)
        out[k] = sigue
    return out


def patrones(x: pd.DataFrame) -> dict[str, pd.Series]:
    """Patrones clásicos con el sentido que les da la gente que lee footprint (+1 esperan subida)."""
    fuerte = x.delta_raro.abs() >= 2
    contra = fuerte & (np.sign(x.delta_rel) != np.sign(x.r1)) & (x.r1 != 0)
    return {"Absorción en el extremo": x.absorbe, "Desequilibrios apilados (3 o más)": x.apilados,
            "Divergencia entre precio nuevo y delta": x.divergencia,
            "Delta muy fuerte (2 desviaciones)": np.sign(x.delta_rel) * fuerte,
            "Delta fuerte contra el precio (absorbido)": -np.sign(x.delta_rel) * contra,
            "Operaciones grandes a un solo lado (más del 15 % del volumen)": np.sign(x.grandes) * (x.grandes.abs() > 0.15)}


def medir_patron(e: pd.DataFrame, s: pd.Series, y: str) -> dict:
    """Movimiento a favor (pb) menos el de velas con el mismo movimiento de precio y sin el patrón."""
    f = 1e4 * e[y]
    caja = [e.moneda.to_numpy(), pd.cut(e.r1, [-9, -2, -1, -0.5, -0.2, 0, 0.2, 0.5, 1, 2, 9], labels=False).to_numpy()]
    igual = f.where(s == 0).groupby(caja).transform("mean")
    m = (s != 0).to_numpy()
    ex, bruto = (s * (f - igual))[m], (s * f)[m]
    d = ex.groupby(e.dia[m].to_numpy()).mean()
    t = float(d.mean() / (d.std(ddof=1) / len(d) ** 0.5)) if len(d) > 2 else 0.0
    return {"n": int(m.sum()), "bruto": float(bruto.mean()), "exceso": float(ex.mean()), "acierto": float((bruto > 0).mean()), "t": t}


# ---------------------------------------------------------------- informe
def escribir(e: pd.DataFrame, modelos: dict, datos: dict[str, pd.DataFrame]) -> dict:
    h = {"H1": mejora(e, "y15"), "H2": mejora(e, "y60"), "H3": dinero(e, COSTE), "H4": mejora(e, "yr")}
    pasa = holm({k: v["p"] for k, v in h.items()})
    que = {"H1": "dirección a 15 min: footprint frente a solo precio y volumen (error cuadrático)",
           "H2": "dirección a 1 hora: lo mismo", "H4": "cuánto se moverá en la próxima hora: lo mismo"}
    L = ["# LAB-FP1 · ¿leer el footprint anticipa algo? (resultados)", "",
         (f"{' y '.join(datos)}, todas las operaciones de Binance en velas de 15 min. Aprende en 2019–2021, se juzga en "
         f"2022–2024 ({len(e):,} velas, {e.dia.nunique()} días). 2025 en adelante sigue sellado."), "",
         "| hipótesis | qué compara | con footprint | sin footprint | mejora | p | Holm |", "|---|---|---|---|---|---|---|"]
    for k in ("H1", "H2", "H4"):
        v = h[k]
        L.append(f"| {k} | {que[k]} | {v['a']:.5f} | {v['b']:.5f} | {100 * v['media'] / v['b']:+.3f} % | {v['p']:.4f} | "
                 f"{'pasa' if pasa[k] else 'no pasa'} |")
    v = h["H3"]
    L.append(f"| H3 | ganar tras {COSTE:.0f} pb de coste, 1 hora ({v['ops']:,} operaciones, acierto {100 * v['acierto']:.1f} %) | "
             f"{v['bruto']:+.1f} pb brutos | coste {COSTE:.0f} | {v['media']:+.2f} pb/día | {v['p']:.4f} | "
             f"{'pasa' if pasa['H3'] else 'no pasa'} |")
    L += ["", "## Cuánto se explica (R² fuera de muestra, frente a predecir siempre la media)", "",
          "| objetivo | solo precio y volumen | con footprint |", "|---|---|---|"]
    for y, n in (("y15", "dirección 15 min"), ("y60", "dirección 1 hora"), ("yr", "rango de la próxima hora")):
        nada = ((e[y] - e[f"{y}_nada"]) ** 2).mean()
        L.append(f"| {n} | " + " | ".join(f"{100 * (1 - ((e[y] - e[f'{y}_{m}']) ** 2).mean() / nada):+.3f} %" for m in ("base", "huella")) + " |")
    L += ["", "## Acierto de la dirección", "", "| plazo | modelo | acierto en todas | acierto en el 10 % más seguro | movimiento a favor en ese 10 % (pb) |", "|---|---|---|---|---|"]
    for y, f, n in (("y15", "f15", "15 min"), ("y60", "f60", "1 hora")):
        for m in ("base", "huella"):
            q = e[f"{y}_{m}"]
            ok = np.sign(q) == np.sign(e[f])
            top = q.abs() >= q.abs().quantile(0.9)
            L.append(f"| {n} | {'con footprint' if m == 'huella' else 'solo precio'} | {100 * ok.mean():.2f} % | {100 * ok[top].mean():.2f} % | "
                     f"{(np.sign(q) * 1e4 * e[f])[top].mean():+.2f} |")
    L += ["", "## Operar una hora según el coste", "", "| modelo | coste ida y vuelta | operaciones | acierto | bruto por operación | neto por día | p |", "|---|---|---|---|---|---|---|"]
    for m in ("base", "huella"):
        for c in (2.0, 5.0, 10.0, 20.0, 50.0):
            v = dinero(e, c, m)
            L.append(f"| {'con footprint' if m == 'huella' else 'solo precio'} | {c:.0f} pb | {v['ops']:,} | {100 * v['acierto']:.1f} % | {v['bruto']:+.1f} pb | {v['media']:+.2f} pb | {v['p']:.3f} |")
    L += ["", "## Patrones clásicos, uno por uno (descriptivo)", "",
          ("Movimiento en el sentido que se les atribuye. «Exceso» descuenta lo que hicieron velas con el mismo movimiento "
          "de precio sin el patrón. Con 24 pruebas, |t| por debajo de 3 es ruido."), "",
          "| patrón | plazo | años | veces | acierto | a favor (pb) | exceso (pb) | t |", "|---|---|---|---|---|---|---|---|"]
    todo = pd.concat([x.assign(moneda=a, dia=x.index.floor("D")) for a, x in datos.items()])
    todo = todo.reset_index(names="hora")
    for nombre, s in patrones(todo).items():
        for y, n in (("f15", "15 min"), ("f60", "1 h")):
            for tramo_, m in (("2019–21", todo.hora < CORTE), ("2022–24", todo.hora >= CORTE)):
                v = medir_patron(todo[m], s[m], y)
                L.append(f"| {nombre} | {n} | {tramo_} | {v['n']:,} | {100 * v['acierto']:.1f} % | {v['bruto']:+.2f} | {v['exceso']:+.2f} | {v['t']:+.1f} |")
    L += ["", "## Por año (mejora del error al añadir el footprint)", "", "| año | 15 min | 1 hora | rango |", "|---|---|---|---|"]
    for a, g in e.groupby(e.index.year):
        L.append(f"| {a} | " + " | ".join(f"{100 * (1 - ((g[y] - g[f'{y}_huella']) ** 2).mean() / ((g[y] - g[f'{y}_base']) ** 2).mean()):+.3f} %" for y in OBJETIVOS) + " |")
    L += ["", "## Qué pesa más (coeficientes por desviación, media de las monedas)", ""]
    for y, n in (("y15", "15 min"), ("y60", "1 hora"), ("yr", "rango")):
        ms = [modelos[a, y, "huella"] for a in datos]
        b = pd.Series(np.mean([m["b"] for m in ms], axis=0), index=ms[0]["cols"])[OBJETIVOS[y][1]]
        b = b.reindex(b.abs().sort_values(ascending=False).index)[:5]
        L.append(f"- {n}: " + ", ".join(f"{k} {v:+.4f}" for k, v in b.items()))
    L += ["", "Fuente: Binance Vision (CC BY-NC-SA 4.0). Solo se publican resultados agregados. Simulación, no es consejo de inversión."]
    RESULTADOS.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L), flush=True)
    return {"h": h, "pasa": pasa}


def main(carpeta: Path) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    datos = {a: rasgos(reunir(a, carpeta)) for a in MONEDAS}
    e, modelos = juzgar(datos)
    escribir(e, modelos, datos)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "datos")
