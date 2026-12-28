"""LAB-R10: el hueco invertido (IFVG) y el bajo más bajo según su volumen, a 1 minuto (protocolo en investigacion/LAB_R10.md).

I1 la regla del video y I2 la del comentario, en el Nasdaq 100, 2011–2024. V1 y V2 la idea de Rivera (toca un bajo, sube, baja
más y vuelve), con más o con menos volumen que en el primer bajo, en ocho activos, 2016–2024. 2025+ sellado.

Uso: uv run python -m herramientas.labr10 CARPETA_DATOS (SONDEO=1: solo revisar los datos)"""

from __future__ import annotations

import io
import json
import os
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import lab72
from herramientas.lab45 import holm
from herramientas.labfd1 import resumir
from herramientas.labr1 import por_dia
from herramientas.labr9 import BAJADA, formulario
from probable import minutos as mn
from probable.minutos import Panel

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_R10_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labr10_resumen.json"

PAGINA = "https://www.histdata.com/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/{}/{}"
ANIOS = range(2011, 2025)  # 2010 solo trae noviembre y diciembre

NASDAQ = ((date(2011, 1, 1), date(2018, 1, 1)), (date(2018, 1, 1), date(2025, 1, 1)))
OCHO = ((date(2016, 1, 1), date(2020, 7, 1)), (date(2020, 7, 1), date(2025, 1, 1)))
INICIO = 510  # 8:30: las velas anteriores a la apertura también forman huecos
VIDA, MINIMO_HUECO = 60, 0.5  # minutos que vale un hueco; tamaño mínimo en velas normales
PUNTO = 1.0  # puntos de índice por operación completa: margen, deslizamiento y comisión del contrato micro
PLACEBOS, SEMILLA = 20, 2026
I1, I2 = "I1 hueco invertido (video)", "I2 rompe Asia, Londres o Nueva York (comentario)"
V1, V2 = "V1 bajo más bajo con más volumen", "V2 bajo más bajo con menos volumen"


def bajar(par: str, anio: int, carpeta: Path) -> pd.DataFrame:
    """Un zip anual de HistData en hora de Nueva York, como lo trae la fuente (comprobado en LAB-R9)."""
    ruta = carpeta / f"{par}_{anio}.zip"
    if not ruta.exists():
        url = PAGINA.format(par, anio)
        campos = formulario(url)
        time.sleep(2)
        pedido = urllib.request.Request(BAJADA, urllib.parse.urlencode(campos).encode(), {"Referer": url})
        with urllib.request.urlopen(pedido, timeout=180) as f:
            ruta.write_bytes(f.read())
        time.sleep(2)
    with zipfile.ZipFile(ruta) as z:
        nombre = next(n for n in z.namelist() if n.lower().endswith(".csv"))
        d = pd.read_csv(io.BytesIO(z.read(nombre)), sep=";", header=None, names=["t", "o", "h", "l", "c", "v"])
    d.index = pd.DatetimeIndex(pd.to_datetime(d.pop("t"), format="%Y%m%d %H%M%S"))
    if d.empty or (d.h < d.l).any() or (d.l <= 0).any():
        raise ValueError("el archivo no tiene el formato esperado")
    return d.loc[~d.index.duplicated(), ["o", "h", "l", "c"]].sort_index()


def revisar(par: str, carpeta: Path) -> None:
    """Cobertura, tamaño típico de vela y reloj por año. No enseña ningún resultado."""
    for a in ANIOS:
        d = bajar(par, a, carpeta)
        m = d.index.hour * 60 + d.index.minute
        ses = d[(m >= 570) & (m < 960)]
        rango = ses.h - ses.l
        pasos = np.diff(np.unique(np.round(ses.c.to_numpy(), 3)))
        salto = {k: ses_rango(d, k) for k in (("invierno", (1, 2, 12)), ("verano", (6, 7, 8)))}
        print("datos", par, a, d.index[0].date(), "velas", len(d), "días", ses.index.normalize().nunique(), "minutos/día 9:30-16:00",
              int(ses.groupby(ses.index.normalize()).size().median()), "Asia", int((m >= 1200).sum() / max(1, ses.index.normalize().nunique())),
              "Londres", int(((m >= 120) & (m < 300)).sum() / max(1, ses.index.normalize().nunique())),
              f"precio {ses.c.median():.0f} vela {rango.median():.2f} planas {100 * (rango == 0).mean():.0f} % paso {np.median(pasos):.3f} actividad 8:30/9:30 {salto}", flush=True)


def ses_rango(d: pd.DataFrame, k: tuple[str, tuple[int, ...]]) -> str:
    """¿A qué media hora hay más movimiento? Si el reloj es Nueva York, la de las 9:30 todo el año."""
    x = d[d.index.month.isin(k[1])]
    r = (x.h - x.l).groupby(x.index.hour * 2 + x.index.minute // 30).mean()
    q = int(r.idxmax())
    return f"{k[0]} {q // 2:02d}:{30 * (q % 2):02d}"


# ---------------- operación común ----------------

def salida(o: np.ndarray, h: np.ndarray, lo: np.ndarray, c: np.ndarray, j: int, stop: float, meta: float) -> float:
    """Compra en la apertura del minuto j. Stop u objetivo, lo primero; si una vela toca los dos, el stop. Si abre más allá del
    stop, sale en esa apertura. Si no pasa nada, el último cierre de la sesión."""
    pierde, gana = lo[j:] <= stop, h[j:] >= meta
    a = int(pierde.argmax()) if pierde.any() else len(pierde)
    b = int(gana.argmax()) if gana.any() else len(gana)
    if a == b == len(pierde):
        return float(c[-1])
    return float(min(stop, o[j + a])) if a <= b else float(meta)


def espejo(p: Panel, d: int, s: int) -> tuple[np.ndarray, ...]:
    """Vender es comprar con los precios cambiados de signo."""
    return (p.o[d], p.h[d], p.lo[d], p.c[d]) if s > 0 else (-p.o[d], -p.lo[d], -p.h[d], -p.c[d])


def medir(p: Panel, senales: list[tuple[int, int, int, float]], costo: np.ndarray, tramos: tuple, rng: np.random.Generator) -> pd.DataFrame:
    """`senales`: (día, minuto de entrada, lado, stop en espejo). Objetivo a la misma distancia que el stop. Una posición a la vez.
    El azar entra a la misma hora y lado en otros días del mismo tramo, con el mismo stop y objetivo en porcentaje."""
    filas, libre = [], (-1, -1)
    por_tramo = [np.flatnonzero((p.fechas >= a) & (p.fechas < b)) for a, b in tramos]
    for d, j, s, stop in sorted(senales):
        t = next((i for i, x in enumerate(por_tramo) if len(x) and x[0] <= d <= x[-1]), None)
        o, h, lo, c = espejo(p, d, s)
        entra = o[j]
        if t is None or (d, j) <= libre or stop >= entra:
            continue
        r = (entra - stop) / abs(entra)
        sale = salida(o, h, lo, c, j, stop, entra + (entra - stop))
        fin = np.flatnonzero((lo[j:] <= stop) | (h[j:] >= 2 * entra - stop))
        libre = (d, j + int(fin[0]) if len(fin) else len(c))
        g, azar = (sale - entra) / abs(entra), []
        for q in rng.choice(por_tramo[t], PLACEBOS):
            a = espejo(p, q, s)
            e = a[0][j]
            azar.append((salida(*a, j, e - r * abs(e), e + r * abs(e)) - e) / abs(e))
        k = float(costo[d, j])
        filas.append((p.fechas[d], p.simbolo, j, s, r, g - k, g - np.mean(azar) - k, k, g > 0, np.mean(np.array(azar) > 0), g / r))
    return pd.DataFrame(filas, columns=["fecha", "activo", "minuto", "lado", "riesgo", "neto", "x", "costo", "acierto", "esperado", "r"])


# ---------------- I1 e I2: hueco invertido ----------------

def huecos(h: np.ndarray, lo: np.ndarray) -> list[tuple[int, float, float]]:
    """Huecos bajistas de tres velas: (vela que lo cierra, borde de abajo, borde de arriba). Mínimo: media vela normal."""
    rango = pd.Series(h - lo).rolling(20).mean().shift(3).to_numpy()
    return [(k, h[k], lo[k - 2]) for k in range(23, len(h)) if lo[k - 2] - h[k] >= MINIMO_HUECO * rango[k] > 0]


def i1(h: np.ndarray, lo: np.ndarray, c: np.ndarray) -> list[tuple[int, float]]:
    """Hueco bajista; el precio vuelve a tocarlo sin cerrar encima; baja más que el bajo anterior; y una vela cierra sobre el hueco."""
    out = {}
    for k, abajo, arriba in huecos(h, lo):
        bajo, tocado, barrido = lo[k], False, False
        for t in range(k + 1, min(k + VIDA, len(h) - 1)):
            if tocado and lo[t] < bajo:
                barrido = True
            if c[t] > arriba:
                if barrido:
                    out[t + 1] = lo[t - 2:t + 1].min()
                break
            if not tocado:
                if h[t] >= abajo:
                    tocado = True
                else:
                    bajo = min(bajo, lo[t])
    return sorted(out.items())


def i2(h: np.ndarray, lo: np.ndarray, c: np.ndarray, niveles: list[float]) -> list[tuple[int, float]]:
    """Rompe por primera vez el bajo de una sesión anterior y en 30 minutos una vela cierra sobre un hueco bajista de esa caída."""
    out, todos = {}, huecos(h, lo)
    for x in niveles:
        rompe = np.flatnonzero(lo < x)
        if not len(rompe) or rompe[0] == 0:
            continue
        u = int(rompe[0])
        hora = [t for k, _, arriba in todos if u - 10 <= k <= u + 30
                for t in [next((t for t in range(k + 1, min(u + 31, len(h) - 1)) if c[t] > arriba), None)] if t is not None and t > u]
        if hora:
            t = min(hora)
            out[t + 1] = lo[t - 2:t + 1].min()
    return sorted(out.items())


def panel_nasdaq(d: pd.DataFrame) -> tuple[Panel, list[dict[str, tuple[float, float]]]]:
    """Días × minutos de 8:30 a 16:00 de Nueva York, y los (alto, bajo) de Asia, Londres y la sesión previa que sigan sin romperse a las 8:30."""
    m = d.index.hour * 60 + d.index.minute
    ses = d[(m >= INICIO) & (m < 960)]
    dias = {f: g for f, g in ses.groupby(ses.index.normalize()) if ((g.index.hour * 60 + g.index.minute) >= 570).sum() >= 350}
    fechas, mats, niveles, previa = sorted(dias), {x: [] for x in "ohlc"}, [], None
    for f in fechas:
        g = dias[f].reindex(pd.date_range(f + pd.Timedelta(minutes=INICIO), periods=960 - INICIO, freq="min"))
        cierre = g.c.ffill().bfill()
        for x in "ohlc":
            mats[x].append(g[x].fillna(cierre).to_numpy())
        abre, n = f + pd.Timedelta(minutes=INICIO - 1), {}
        zonas = {"Asia": (f - pd.Timedelta(hours=4), f), "Londres": (f + pd.Timedelta(hours=2), f + pd.Timedelta(hours=5))}
        if previa is not None:
            zonas["Nueva York"] = (previa + pd.Timedelta(minutes=570), previa + pd.Timedelta(minutes=960))
        for nombre, (a, b) in zonas.items():
            z, luego = d[a:b - pd.Timedelta(minutes=1)], d[b:abre]
            if len(z) >= 60:
                n[nombre] = (z.h.max() if luego.h.max() < z.h.max() or luego.empty else np.nan, z.l.min() if luego.l.min() > z.l.min() or luego.empty else np.nan)
        niveles.append(n)
        previa = f
    p = Panel("Nasdaq 100", np.array([f.date() for f in fechas]), *(np.array(mats[x]) for x in "ohlc"), np.zeros((len(fechas), 960 - INICIO)))
    return p, niveles


def senales_ifvg(p: Panel, niveles: list[dict]) -> tuple[list, list]:
    uno, dos = [], []
    for d in range(len(p.fechas)):
        for s in (1, -1):
            _, h, lo, c = espejo(p, d, s)
            x = [b if s > 0 else -a for a, b in niveles[d].values()]
            for lista, ops in ((uno, i1(h, lo, c)), (dos, i2(h, lo, c, [v for v in x if np.isfinite(v)]))):
                lista += [(d, j, s, st) for j, st in ops if 570 - INICIO <= j < 930 - INICIO]
    return uno, dos


# ---------------- V1 y V2: bajo más bajo según su volumen ----------------

def volumen_relativo(v: np.ndarray) -> np.ndarray:
    """Volumen entre el promedio de ese mismo minuto en las 20 sesiones previas."""
    return v / pd.DataFrame(v).rolling(20).mean().shift(1).replace(0, np.nan).to_numpy()


def bajo_mas_bajo(h: np.ndarray, lo: np.ndarray, c: np.ndarray, rv: np.ndarray) -> list[tuple[int, float, float]]:
    """(minuto de entrada, stop, volumen del segundo bajo entre el del primero). Bajo de 20 velas antes y 5 después, rebote de dos
    velas normales, lo rompe antes de una hora y en 5 velas vuelve a cerrar encima."""
    out = {}
    for a in range(20, len(h) - 8):
        if lo[a] > lo[a - 20:a + 6].min():
            continue
        rango = (h[a - 20:a] - lo[a - 20:a]).mean()
        u = next((u for u in range(a + 6, min(a + 60, len(h) - 1)) if lo[u] < lo[a]), None)
        if u is None or rango <= 0 or h[a + 1:u].max() - lo[a] < 2 * rango:
            continue
        t = next((t for t in range(u, min(u + 6, len(h) - 1)) if c[t] > lo[a]), None)
        if t is None:
            continue
        b = u + int(lo[u:t + 1].argmin())  # la vela que hace el segundo bajo, no la que lo recupera
        if np.isfinite(q := rv[b] / rv[a] if rv[a] > 0 else np.nan):
            out[t + 1] = (lo[b], q)
    return [(j, st, q) for j, (st, q) in sorted(out.items())]


def senales_volumen(p: Panel) -> tuple[list, list]:
    rv, mucho, poco = volumen_relativo(p.v), [], []
    for d in range(len(p.fechas)):
        for s in (1, -1):
            _, h, lo, c = espejo(p, d, s)
            for j, st, q in bajo_mas_bajo(h, lo, c, rv[d]):
                if j < 360:
                    (mucho if q >= 1 else poco).append((d, j, s, st))
    return mucho, poco


# ---------------- informe ----------------

def juicio(ops: pd.DataFrame, tramos: tuple) -> dict:
    ev = por_dia(ops)
    f = ev.fecha.to_numpy()
    r = {n: resumir(ev[(f >= a) & (f < b)]) for n, (a, b) in zip(("mitad1", "mitad2"), tramos, strict=True)}
    return {**r, "todo": resumir(ev), "operaciones": len(ops), "acierto": 100 * ops.acierto.mean(), "esperado": 100 * ops.esperado.mean(), "r": ops.r.mean(),
            "riesgo": 1e4 * ops.riesgo.median(), "costo": 1e4 * ops.costo.mean(), "anios": {str(a): 1e4 * g.x.mean() for a, g in ev.groupby([x.year for x in ev.fecha])}}


def veredicto(res: dict) -> dict[str, bool]:
    """Holm al 5 % sobre cuatro; la que no gana en las dos mitades, o no gana neto, entra con p = 1."""
    return holm({k: v["todo"]["p"] if min(v["mitad1"]["x"], v["mitad2"]["x"], v["todo"]["neto"]) > 0 else 1.0 for k, v in res.items()})


def informe(res: dict, pasa: dict[str, bool]) -> str:
    t = ["# LAB-R10 · resultados: hueco invertido (IFVG) y bajo más bajo según su volumen", "",
         ("Generado por `herramientas/labr10.py` con el protocolo de `investigacion/LAB_R10.md` (subido antes de la corrida). En pb, promedio de cada "
          "día con operaciones. «Exceso» resta el costo y lo que da entrar a la misma hora y lado otro día, con el mismo stop y objetivo."), "",
         "| idea | operaciones | acierta | al azar | exceso 1.ª mitad | exceso 2.ª mitad | exceso | neto | p |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    t += [f"| {k} | {v['operaciones']} | {v['acierto']:.1f} % | {v['esperado']:.1f} % | {v['mitad1']['x']:+.2f} | {v['mitad2']['x']:+.2f} | {v['todo']['x']:+.2f} | "
          f"{v['todo']['neto']:+.2f} | {v['todo']['p']:.4f} |" for k, v in res.items()]
    t += ["", "## Veredicto (Holm al 5 % sobre cuatro)", "", *[f"- {k}: **{'PASA' if pasa[k] else 'no pasa'}**" for k in res]]
    t += ["", "## Costo y tamaño (solo describe)", "", "| idea | stop típico (pb) | costo (pb) | resultado antes de costos (veces lo arriesgado) |", "|---|---:|---:|---:|"]
    t += [f"| {k} | {v['riesgo']:.1f} | {v['costo']:.2f} | {v['r']:+.3f} |" for k, v in res.items()]
    t += ["", "## Exceso por año (pb; solo describe)", "", *[f"- {k}: " + " · ".join(f"{a}: {x:+.1f}" for a, x in v["anios"].items()) for k, v in res.items()]]
    return "\n".join([*t, "", "## Datos", "", "- I1 e I2: Nasdaq 100 por minuto (HistData, NSXUSD), casi 24 horas",
                      f"- V1 y V2: velas de 1 minuto con todo el volumen (SIP) de {', '.join(lab72.SIMBOLOS)}", ""])


def correr(nas: pd.DataFrame, otros: list[Panel]) -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(SEMILLA)
    p, niveles = panel_nasdaq(nas)
    uno, dos = senales_ifvg(p, niveles)
    costo = PUNTO / p.o
    r = {I1: medir(p, uno, costo, NASDAQ, rng), I2: medir(p, dos, costo, NASDAQ, rng)}
    partes = {V1: [], V2: []}
    for q in otros:
        for k, s in zip(partes, senales_volumen(q), strict=True):
            partes[k].append(medir(q, s, mn.costo(q, q.simbolo), OCHO, rng))
    return r | {k: pd.concat(v, ignore_index=True) for k, v in partes.items()}


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    datos = Path(carpeta) / "labr10"
    datos.mkdir(parents=True, exist_ok=True)
    if os.environ.get("SONDEO"):
        return revisar("nsxusd", datos)
    otros = [mn.panel(lab72.descargar(x, Path(carpeta)), x) for x in lab72.SIMBOLOS]
    ops = correr(pd.concat([bajar("nsxusd", a, datos) for a in ANIOS]).sort_index(), otros)
    res = {k: juicio(v, NASDAQ if k in (I1, I2) else OCHO) for k, v in ops.items()}
    pasa = veredicto(res)
    txt = informe(res, pasa)
    RESULTADOS.write_text(txt, encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "detalle": res}, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1])
