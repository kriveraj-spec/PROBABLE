"""LAB-FP2: ¿el footprint de SPY, QQQ y NVDA anticipa algo que el precio y el volumen no digan? (investigacion/LAB_FP2.md).
Muestra fija de sesiones 2016–2024: aprende hasta 2021 y se juzga una vez en 2022–2024. Las operaciones se leen al vuelo;
solo se guardan lecturas por vela en la reserva privada de la corrida. Uso: uv run python -m herramientas.labfp2 CARPETA"""

from __future__ import annotations

import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal
import requests
from dotenv import load_dotenv

from herramientas import operaciones as op
from herramientas.lab4 import RAIZ
from herramientas.lab39 import bootstrap
from herramientas.labfp1 import aplicar, holm, ridge
from probable import footprint as fp

RESULTADOS = RAIZ / "investigacion" / "LAB_FP2_resultados.md"
ACTIVOS = ("SPY", "QQQ", "NVDA")
CORTE = "2022-01-01"
VELAS = 26            # sesiones completas de 9:30 a 16:00
POR_TRAMO = 300       # sesiones de 2016–2021 y otras tantas de 2022–2024
COSTE = 3.0           # pb de ida y vuelta, lo que el proyecto usa para acciones muy líquidas
SEMILLA = 81225
PRECIO = ["r1", "r4", "rdia", "hueco", "cierre", "cuerpo", "vrel", "r1_vrel", "seno", "coseno"]
HUELLA = ["delta_rel", "delta_vrel", "cvd_corta", "cvd_larga", "vuelta", "absorcion", "absorbe", "deseq", "apilados",
          "divergencia", "poc_pos", "sin_terminar", "grandes"]
RANGO = ["rg1", "rg4", "rgdia", "rgmes", "rgluego", "vrel", "nrel", "seno", "coseno"]
RANGO_HUELLA = ["a_delta", "a_corta", "a_larga", "a_deseq", "a_vuelta", "racha", "concentra", "parte_grandes"]
OBJETIVOS = {"y15": (PRECIO, HUELLA), "y60": (PRECIO, HUELLA), "yt": (PRECIO, HUELLA), "ys": (PRECIO, HUELLA),
             "yr": (RANGO, RANGO_HUELLA)}


# ---------------------------------------------------------------- velas y muestra
def velas(b: pd.DataFrame) -> pd.DataFrame:
    """Velas de sesiones completas: índice (día, vela 0..25) y precio de apertura de la vela 0 de cada día."""
    s = mcal.get_calendar("NYSE").schedule(b.timestamp.min().date(), b.timestamp.max().date())
    s = s.loc[(s.market_close - s.market_open) == pd.Timedelta(hours=6.5)]
    abre = pd.Series(s.market_open.to_numpy(), index=s.index.date)
    dia = b.timestamp.dt.tz_convert("America/New_York").dt.date
    ini = pd.to_datetime(dia.map(abre), utc=True)
    k = (b.timestamp - ini) / pd.Timedelta(minutes=15)
    b = b.assign(dia=pd.to_datetime(dia), k=k, abre=ini).loc[(k >= 0) & (k < VELAS)]
    b = b.astype({"k": int}).set_index(["dia", "k"]).sort_index()
    return b.loc[b.groupby(level=0).close.transform("size") == VELAS]


def muestra(dias: pd.DatetimeIndex, por_tramo: int = POR_TRAMO) -> list[pd.Timestamp]:
    """Sesiones repartidas por igual dentro de cada tramo, sin mirar nada más que el calendario. Salen intercaladas
    para que una descarga cortada a la mitad siga cubriendo todos los años."""
    out = []
    for t in (dias[dias < CORTE][25:], dias[dias >= CORTE]):  # las 25 primeras solo dan historia
        i = np.unique(np.linspace(0, len(t) - 1, min(por_tramo, len(t))).round().astype(int))
        out.append(np.random.default_rng(SEMILLA).permutation(t[i]))
    n = max(map(len, out))
    return [pd.Timestamp(x[j]) for j in range(n) for x in out if j < len(x)]


# ---------------------------------------------------------------- de operaciones a lecturas
def lecturas_sesion(d: pd.DataFrame, abre: pd.Timestamp, rango: float) -> pd.DataFrame:
    """Igual que en vivo. `rango`: tamaño relativo de la vela típica de la sesión anterior, que fija el alto del nivel.
    «Grande» se decide con las tres primeras velas; por eso ninguna predicción sale antes de la cuarta."""
    ini = abre.tz_convert("UTC").tz_localize(None)
    d = d.loc[(d.t >= ini) & (d.t < ini + pd.Timedelta(minutes=15 * VELAS))]
    primeras = d.loc[d.t < ini + pd.Timedelta(minutes=45)]
    grande = float((primeras.precio * primeras.cantidad).quantile(0.99))
    paso = fp.paso_redondo(rango * float(d.precio.iloc[0]), minimo=0.01)
    l = fp.lecturas(fp.construir(d.t.to_numpy(), d.precio.to_numpy(), d.cantidad.to_numpy(), d.lado.to_numpy(), paso,
                                 ini.to_datetime64(), VELAS, 15, grande))
    return l.reset_index(drop=True).rename_axis("k")


def bajar(bs: dict[str, pd.DataFrame], elegidas: list, carpeta: Path, hasta: float) -> dict[str, pd.DataFrame]:
    """Una sesión por archivo: si el tiempo se acaba, la corrida siguiente sigue donde quedó."""
    carpeta.mkdir(parents=True, exist_ok=True)

    def una(arg: tuple[str, pd.Timestamp]) -> str:
        a, dia = arg
        ruta = carpeta / f"{a}_{dia:%Y-%m-%d}.parquet"
        if ruta.exists():
            return "ya"
        if time.monotonic() > hasta:
            return "falta"
        b, dias = bs[a], bs[a].index.unique(0)
        previa = b.loc[dias[dias.get_loc(dia) - 1]]
        abre = b.loc[(dia, 0), "abre"]
        try:
            d = op.acciones(a, abre.to_pydatetime(),
                            (abre + pd.Timedelta(hours=6.5, microseconds=-1)).to_pydatetime())
        except requests.RequestException as e:  # una sesión caída queda para la corrida siguiente; no tumba el resto
            print(f"{a} {dia:%Y-%m-%d}: {type(e).__name__}", flush=True)
            return "falta"
        l = lecturas_sesion(d, abre, float(((previa.high - previa.low) / previa.close).median()))
        l.assign(operaciones=len(d)).to_parquet(ruta)
        return "nueva"
    tareas = [(a, d) for d in elegidas for a in ACTIVOS]
    with ThreadPoolExecutor(4) as ej:
        cuenta: dict[str, int] = {}
        for i, x in enumerate(ej.map(una, tareas)):
            cuenta[x] = cuenta.get(x, 0) + 1
            if i % 30 == 29:
                print(f"{i + 1}/{len(tareas)} {cuenta} pedidos {op.PEDIDOS[0]:,} esperas {op.LIMITES[0]}", flush=True)
    if cuenta.get("falta"):
        print(f"FALTAN {cuenta['falta']} de {len(tareas)}: volver a correr.", flush=True)
        return {}
    return {a: pd.concat({d: pd.read_parquet(carpeta / f"{a}_{d:%Y-%m-%d}.parquet") for d in sorted(elegidas)},
                         names=["dia"]) for a in ACTIVOS}


# ---------------------------------------------------------------- rasgos y objetivos
def rasgos(b: pd.DataFrame, l: pd.DataFrame) -> pd.DataFrame:
    """Una fila por vela con historia y futuro dentro de la misma sesión (velas 3 a 20). El pasado de otras sesiones
    sale solo de las velas; todo lo que se compara «con lo normal» usa las 20 sesiones anteriores."""
    def ancho(c: str) -> pd.DataFrame:
        return b[c].unstack()
    c, o, hi, lo, v, n = (np.log(ancho(x)) if x in ("close", "open", "high", "low") else ancho(x)
                          for x in ("close", "open", "high", "low", "volume", "trade_count"))
    ret = c.diff(axis=1)
    ret[0] = c[0] - o[0]
    s = np.sqrt((ret**2).mean(axis=1).rolling(20).mean()).shift()
    lr = np.log((hi - lo).clip(lower=1e-6))
    def recorte(x, m: float = 5.0):
        return x.clip(-m, m)
    def por(x: pd.DataFrame, y: pd.Series) -> pd.DataFrame:
        return x.div(y, axis=0)
    k = np.arange(VELAS)
    cols = {"r1": recorte(por(ret, s)), "r4": recorte(por(c - c.shift(4, axis=1), 2 * s)),
            "rdia": recorte(por(c.sub(o[0], axis=0), s) / np.sqrt(k + 1)),
            "cierre": ((c - lo) / (hi - lo).where(hi > lo)).fillna(0.5) - 0.5,
            "cuerpo": ((c - o) / (hi - lo).where(hi > lo)).fillna(0.0),
            "vrel": recorte(np.log(v / v.rolling(20).mean().shift()), 3), "nrel": recorte(np.log(n / n.rolling(20).mean().shift()), 3),
            "rg1": lr, "rg4": lr.T.rolling(4).mean().T, "rgdia": lr.T.expanding().mean().T}
    cols["r4"] = cols["r4"].fillna(cols["rdia"])  # en la vela 3 todavía no hay una hora completa: desde la apertura
    x = pd.concat({m: d.stack() for m, d in cols.items()}, axis=1)
    x["hueco"] = recorte((o[0] - c[VELAS - 1].shift()) / (5 * s)).reindex(x.index, level=0)
    x["r1_vrel"] = x.r1 * x.vrel
    hora = np.pi * x.index.get_level_values(1) / VELAS
    x["seno"], x["coseno"] = np.sin(hora), np.cos(hora)
    alto, bajo = (sum_max(hi, 1), sum_max(-lo, 1))
    yr = np.log((alto + bajo).clip(lower=1e-6))
    x["rgluego"] = yr.rolling(20).mean().shift().stack()
    x["rgmes"] = lr.mean(axis=1).rolling(20).mean().shift().reindex(x.index, level=0)
    x["yr"] = yr.stack()
    x["s"] = s.reindex(x.index, level=0)
    x["f15"], x["f60"] = (c.shift(-1, axis=1) - c).stack(), (c.shift(-4, axis=1) - c).stack()
    # Con datos gratis la vela se ve 16 minutos tarde. `ft` es lo pre-registrado: entra 15 minutos después, un minuto antes de
    # poder verla. `fs` (corrección posterior) entra 30 minutos después: siempre posible.
    x["ft"] = (c.shift(-5, axis=1) - c.shift(-1, axis=1)).stack()
    x["y15"], x["y60"], x["yt"] = recorte(x.f15 / x.s), recorte(x.f60 / (2 * x.s)), recorte(x.ft / (2 * x.s))
    l = l.reindex(x.index)
    for q in ("delta_rel", "cvd_corta", "cvd_larga", "vuelta", "absorcion", "deseq", "apilados", "divergencia", "poc_pos",
              "sin_terminar", "grandes", "concentra", "parte_grandes"):
        x[q] = l[q].astype(float)
    x["delta_vrel"] = x.delta_rel * x.vrel
    x["absorbe"] = l.absorbe_ventas.astype(float) - l.absorbe_compras.astype(float)
    for a, q in (("a_delta", "delta_rel"), ("a_corta", "cvd_corta"), ("a_larga", "cvd_larga"), ("a_deseq", "deseq"), ("a_vuelta", "vuelta")):
        x[a] = x[q].abs()
    x["racha"] = np.minimum(np.maximum(l.racha_compra, l.racha_venta).astype(float), 8)
    kk = x.index.get_level_values(1)
    x = x.loc[(kk >= 3) & (kk <= VELAS - 6)].dropna()
    x["fs"] = (c.shift(-6, axis=1) - c.shift(-2, axis=1)).stack().reindex(x.index)  # vacío en la última vela útil del día
    x["ys"] = recorte(x.fs / (2 * x.s))
    return x


def sum_max(x: pd.DataFrame, desde: int) -> pd.DataFrame:
    """Máximo de las cuatro velas siguientes."""
    return pd.concat([x.shift(-j, axis=1) for j in range(desde, desde + 4)]).groupby(level=0).max().where(x.shift(-desde - 3, axis=1).notna())


# ---------------------------------------------------------------- prueba
def juzgar(datos: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, dict]:
    """Un solo modelo para los tres activos: aprende antes de CORTE y predice después."""
    x = pd.concat(datos, names=["activo"]).reset_index("activo")
    x["dia"] = x.index.get_level_values("dia")
    dis, ver = x.loc[x.dia < CORTE], x.loc[x.dia >= CORTE].copy()
    modelos = {}
    for y, (base, mas) in OBJETIVOS.items():
        for nombre, cols in (("base", base), ("huella", base + mas)):
            hay = dis.loc[dis[y].notna()]
            modelos[y, nombre] = m = ridge(hay, hay[y], cols)
            ver[f"{y}_{nombre}"] = aplicar(m, ver)
        ver[f"{y}_nada"] = dis[y].mean()
    return ver, modelos


def diario(e: pd.DataFrame, v: pd.Series) -> np.ndarray:
    return v.groupby([e.dia.to_numpy(), e.activo.to_numpy()]).mean().groupby(level=0).mean().to_numpy()


def mejora(e: pd.DataFrame, y: str) -> dict:
    a, b = (e[y] - e[f"{y}_huella"]) ** 2, (e[y] - e[f"{y}_base"]) ** 2
    return {**bootstrap(diario(e, b - a), bloque=5, semilla=SEMILLA), "a": diario(e, a).mean(), "b": diario(e, b).mean()}


def dinero(e: pd.DataFrame, coste: float, modelo: str = "huella", y: str = "yt", f: str = "ft") -> dict:
    """Una hora cuando el movimiento esperado supera el coste; cada entrada usa un cuarto del capital de su activo."""
    e = e.loc[e[f].notna()]
    esperado = 1e4 * e[f"{y}_{modelo}"] * 2 * e.s
    entra = esperado.abs() > coste
    bruto = np.sign(esperado) * 1e4 * e[f]
    d = ((bruto - coste).where(entra, 0.0) / 4).groupby([e.dia.to_numpy(), e.activo.to_numpy()]).sum().groupby(level=0).mean().to_numpy()
    r = bootstrap(d, bloque=5, semilla=SEMILLA) if entra.any() else {"media": 0.0, "p": 1.0}
    return {**r, "ops": int(entra.sum()), "bruto": float(bruto[entra].mean()) if entra.any() else 0.0,
            "acierto": float((bruto[entra] > 0).mean()) if entra.any() else 0.0}


PATRONES = {"Absorción en el extremo": "absorbe", "Desequilibrios apilados (3 o más)": "apilados",
            "Divergencia entre precio nuevo y delta": "divergencia"}


def patron(e: pd.DataFrame, c: str, f: str) -> dict:
    """A favor (pb) y exceso sobre velas del mismo activo con un movimiento de precio parecido y sin el patrón."""
    s, r = np.sign(e[c]), 1e4 * e[f]
    caja = [e.activo.to_numpy(), pd.cut(e.r1, [-9, -2, -1, -0.5, -0.2, 0, 0.2, 0.5, 1, 2, 9], labels=False).to_numpy()]
    igual = r.where(s == 0).groupby(caja).transform("mean")
    m = (s != 0).to_numpy()
    ex, bruto = (s * (r - igual))[m], (s * r)[m]
    d = ex.groupby(e.dia[m].to_numpy()).mean()
    t = float(d.mean() / (d.std(ddof=1) / len(d) ** 0.5)) if len(d) > 2 else 0.0
    return {"n": int(m.sum()), "bruto": float(bruto.mean()), "exceso": float(ex.mean()), "acierto": float((bruto > 0).mean()), "t": t}


# ---------------------------------------------------------------- informe
def escribir(e: pd.DataFrame, modelos: dict, datos: dict[str, pd.DataFrame]) -> dict:
    h = {"H1": mejora(e, "y15"), "H2": mejora(e, "y60"), "H3": dinero(e, COSTE), "H4": mejora(e, "yr")}
    pasa = holm({k: v["p"] for k, v in h.items()})
    dias = pd.concat(datos).index.get_level_values("dia").unique()
    que = {"H1": "dirección a 15 min (error)", "H2": "dirección a 1 hora (error)", "H4": "cuánto se moverá en la próxima hora (error)"}
    L = ["# LAB-FP2 · ¿el footprint de SPY, QQQ y NVDA anticipa algo? (resultados)", "",
         (f"Operaciones SIP con el lado estimado por la regla del tick, velas de 15 min. Aprende en {(dias < CORTE).sum()} sesiones de "
          f"2016–2021 y se juzga una vez en {(dias >= CORTE).sum()} sesiones de 2022–2024 ({len(e):,} velas). 2025 en adelante sigue sellado."), "",
         "| hipótesis | qué compara | con footprint | sin footprint | mejora | p | Holm |", "|---|---|---|---|---|---|---|"]
    for k in ("H1", "H2", "H4"):
        v = h[k]
        L.append(f"| {k} | {que[k]} | {v['a']:.5f} | {v['b']:.5f} | {100 * v['media'] / v['b']:+.3f} % | {v['p']:.4f} | {'pasa' if pasa[k] else 'no pasa'} |")
    v = h["H3"]
    L.append(f"| H3 | ganar entrando una vela tarde, 1 hora ({v['ops']:,} operaciones, acierto {100 * v['acierto']:.1f} %) | {v['bruto']:+.1f} pb brutos | "
             f"coste {COSTE:.0f} | {v['media']:+.2f} pb/día | {v['p']:.4f} | {'pasa' if pasa['H3'] else 'no pasa'} |")
    L += ["", "## Operar una hora según el coste (descriptivo)", "", "| entrada | modelo | coste | operaciones | acierto | bruto | neto por día | p |", "|---|---|---|---|---|---|---|---|"]
    for donde, y, f in (("al cierre de la vela", "y60", "f60"), ("una vela tarde (la de H3)", "yt", "ft"),
                        ("dos velas tarde (posible con dato gratis)", "ys", "fs")):
        for m in ("base", "huella"):
            for c in (1.0, 3.0, 5.0):
                v = dinero(e, c, m, y, f)
                L.append(f"| {donde} | {'con footprint' if m == 'huella' else 'solo precio'} | {c:.0f} pb | {v['ops']:,} | {100 * v['acierto']:.1f} % | "
                         f"{v['bruto']:+.1f} pb | {v['media']:+.2f} pb | {v['p']:.3f} |")
    L += ["", ("Corrección del 26-dic, después de ver el resultado: H3 entra 15 minutos después de la vela, pero el dato gratuito llega a "
                "los 16. Ese minuto solo podía ayudar a la prueba, que no pasa. Las filas «dos velas tarde» entran cuando el dato ya se puede ver.")]
    L += ["", "## Patrones clásicos (descriptivo)", "", "Con 12 pruebas, |t| por debajo de 3 es ruido.", "",
          "| patrón | plazo | años | veces | acierto | a favor (pb) | exceso (pb) | t |", "|---|---|---|---|---|---|---|---|"]
    todo = pd.concat(datos, names=["activo"]).reset_index("activo")
    todo["dia"] = todo.index.get_level_values("dia")
    for nombre, c in PATRONES.items():
        for f, n in (("f15", "15 min"), ("f60", "1 h")):
            for t, m in (("2016–21", todo.dia < CORTE), ("2022–24", todo.dia >= CORTE)):
                v = patron(todo[m], c, f)
                L.append(f"| {nombre} | {n} | {t} | {v['n']:,} | {100 * v['acierto']:.1f} % | {v['bruto']:+.2f} | {v['exceso']:+.2f} | {v['t']:+.1f} |")
    L += ["", "## Por activo (mejora del error al añadir el footprint)", "", "| activo | 15 min | 1 hora | rango |", "|---|---|---|---|"]
    for a, g in e.groupby("activo"):
        L.append(f"| {a} | " + " | ".join(f"{100 * (1 - ((g[y] - g[f'{y}_huella']) ** 2).mean() / ((g[y] - g[f'{y}_base']) ** 2).mean()):+.3f} %" for y in ("y15", "y60", "yr")) + " |")
    L += ["", "Fuente: operaciones SIP de Alpaca. Solo se publican resultados agregados. Simulación, no es consejo de inversión."]
    RESULTADOS.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L), flush=True)
    return {"h": h, "pasa": pasa}


def main(carpeta: Path) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    load_dotenv(RAIZ / ".env")
    op.PACIENCIA = 20
    op.PAUSA = float(os.environ.get("PAUSA_ALPACA", op.PAUSA))
    hasta = time.monotonic() + 60 * float(os.environ.get("MINUTOS", "320"))
    bs = {a: velas(pd.read_parquet(next(carpeta.glob(f"{a.lower()}_15m_sip_2016*.parquet")))) for a in ACTIVOS}
    dias = bs[ACTIVOS[0]].index.unique(0)
    for b in bs.values():
        dias = dias.intersection(b.index.unique(0))
    elegidas = muestra(dias)
    tope = int(os.environ.get("SONDEO") or 0)
    ls = bajar(bs, elegidas[:tope] if tope else elegidas, carpeta / "labfp2", hasta)
    if tope:
        for a, l in ls.items():
            print(a, l.groupby("dia").operaciones.first().to_dict(), flush=True)
        return
    if not ls:
        return
    datos = {a: rasgos(bs[a], ls[a]) for a in ACTIVOS}
    e, modelos = juzgar(datos)
    escribir(e, modelos, datos)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "datos")
