"""LAB-MC4: el mismo camino con el dinero propio, con el doble y con el triple, y con una escalera que sube el tamaño solo
cuando ya viene ganando. Con el préstamo y las quiebras contados. Protocolo en investigacion/LAB_MC4.md. Solo simulación.

    uv run python -m herramientas.labmc4 CARPETA       # los tres mundos; con SONDEO=cripto|bolsa|global, uno"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np

from herramientas import miles as hm
from herramientas.labmc3 import prueba
from probable import miles as mi
from probable.cuentas import CAPITAL

INFORME = hm.hc.RAIZ / "investigacion" / "LAB_MC4_resultados.md"
INTERES = 0.08  # del préstamo, al año
TASA = INTERES / 252  # por sesión con dinero prestado; las coins tienen sesión los 365 días
QUIEBRA = 0.10  # si queda menos del 10 % de lo que puso, la cuenta se cierra
MIRA, SUBE_2, SUBE_3 = 120, 1.0, 2.0  # la escalera: estadístico t de las últimas 120 sesiones
NOMBRES = ("1x", "2x", "3x", "escalera")
NIVEL = 0.05 / 3  # tres mundos


def escalera(r: np.ndarray) -> np.ndarray:
    """Tamaño de cada sesión: 1x, 2x si las 120 anteriores ganan con t ≥ 1, 3x con t ≥ 2. Nunca mira la sesión que va a operar."""
    z = np.zeros((1, r.shape[1]))
    a, b = np.cumsum(np.vstack([z, r]), axis=0), np.cumsum(np.vstack([z, r**2]), axis=0)
    out = np.ones(r.shape)
    if len(r) > MIRA:
        s, q = a[MIRA:-1] - a[: -MIRA - 1], b[MIRA:-1] - b[: -MIRA - 1]
        with np.errstate(invalid="ignore", divide="ignore"):
            t = np.nan_to_num(s / np.sqrt(MIRA * np.maximum(q / MIRA - (s / MIRA) ** 2, 1e-18)))
        out[MIRA:] = 1 + (t >= SUBE_2) + (t >= SUBE_3)
    return out


def rinde(r: np.ndarray, uso: np.ndarray, x: np.ndarray | float, tasa: float = TASA) -> np.ndarray:
    """Rendimiento de cada sesión sobre lo que tiene la cuenta. r ya trae sus costos, que crecen igual que el tamaño; el préstamo
    es lo que se usa por encima del dinero propio. No se puede perder más de lo que hay."""
    return np.maximum(x * r - np.maximum(x * uso - 1, 0) * tasa, -1.0)


def recorrido(y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Lo que queda de cada dólar, si quebró y la peor caída, reinvirtiendo todo. Al quebrar se cierra y ahí se queda."""
    v = np.cumprod(1 + y, axis=0)
    rota = v < QUIEBRA
    quebro = rota.any(axis=0)
    i = np.where(quebro, rota.argmax(axis=0), len(v) - 1)
    fin = v[i, np.arange(v.shape[1])]
    v = np.where(np.arange(len(v))[:, None] > i, fin, v)
    return fin, quebro, (v / np.maximum(np.maximum.accumulate(v, axis=0), 1.0) - 1).min(axis=0)


def crecimiento(y: np.ndarray) -> np.ndarray:
    """Crecimiento logarítmico de cada sesión de una sola cuenta. Después de quebrar no opera más: crece 0."""
    rota = np.cumprod(1 + y) < QUIEBRA
    cerrada = np.r_[False, np.maximum.accumulate(rota)[:-1]]
    return np.where(cerrada, 0.0, np.log(np.maximum(1 + y, 1e-6)))


def cartera(r: np.ndarray, uso: np.ndarray, grupos: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Una cuenta que reparte su dinero entre las elegidas de cada ronda."""
    g = np.repeat(np.arange(len(grupos)), mi.RONDA)[: len(r)]
    return tuple(np.array([z[i, grupos[j]].mean() for i, j in enumerate(g)])[:, None] for z in (r, uso))


def mundo(titulo: str, r: np.ndarray, uso: np.ndarray, spy: np.ndarray, ops: np.ndarray, moneda: np.ndarray, corte: int, tasa: float = TASA) -> tuple[list[str], bool]:
    """r y uso: sesión × cuenta, como parte del capital. Las primeras `corte` sesiones solo sirven para elegir y para la escalera."""
    c = CAPITAL
    w = mi.caminata(r[corte:] * c, spy[corte:], ops[corte:], moneda, mi.sumas(r[:corte] * c, spy[:corte], ops[:corte]))
    tam = {"1x": 1.0, "2x": 2.0, "3x": 3.0, "escalera": escalera(r)[corte:]}
    r, uso = r[corte:], uso[corte:]
    li = [f"## {titulo}", "", f"{len(r)} sesiones de examen. Cada cuenta empieza con US$ 1.000 y reinvierte.", "",
          "| tamaño | quién | termina ganando | quiebra | la del medio termina con | la mejor | peor caída típica |", "|---|---|---:|---:|---:|---:|---:|"]
    for n in NOMBRES:
        fin, rota, cae = recorrido(rinde(r, uso, tam[n], tasa))
        for quien, z in (("con razones", ~moneda), ("monedas", moneda)):
            li.append(f"| {n} | {quien} | {100 * (fin[z] > 1).mean():.1f} % | {100 * rota[z].mean():.1f} % | US$ {1000 * np.median(fin[z]):,.0f} | US$ {1000 * fin[z].max():,.0f} | {100 * np.median(cae[z]):.0f} % |")
    p, u = cartera(r, uso, w["grupos"])
    y = {n: rinde(p, u, x, tasa) for n, x in (("1x", 1.0), ("2x", 2.0), ("3x", 3.0))}
    x = escalera(p)
    y["escalera"] = rinde(p, u, x, tasa)
    li += ["", "Una sola cuenta que reparte entre las elegidas cada 20 sesiones:", "", "| tamaño | US$ 1.000 terminan en | peor caída |", "|---|---:|---:|"]
    for n in NOMBRES:
        fin, rota, cae = recorrido(y[n])
        li.append(f"| {n} | US$ {1000 * fin[0]:,.0f}{' (quebró)' if rota[0] else ''} | {100 * cae[0]:.1f} % |")
    crece = {n: crecimiento(y[n][:, 0]) for n in NOMBRES}
    h1, h2 = prueba(crece["escalera"]), prueba(crece["escalera"] - crece["1x"])
    li += ["", f"La escalera estuvo en 2x el {100 * (x == 2).mean():.0f} % de las sesiones y en 3x el {100 * (x == 3).mean():.0f} %.", "",
           "| prueba | crece por sesión (pb) | IC 90 % | p |", "|---|---:|---|---:|"]
    li += [f"| {q} | {1e4 * h[0]:+.2f} | {1e4 * h[1]:+.2f} a {1e4 * h[2]:+.2f} | {h[3]:.3f} |" for q, h in (("H1, la escalera gana dinero", h1), ("H2, la escalera crece más que 1x", h2))]
    pasa = h1[3] <= NIVEL and h2[3] <= NIVEL
    return [*li, "", f"**{'Pasa' if pasa else 'No pasa'}** (hacen falta las dos al 1,67 %).", ""], pasa


def main(carpeta: Path) -> None:
    carpeta.mkdir(parents=True, exist_ok=True)
    s = os.environ.get("SONDEO")
    li, pasan = [], []
    for nombre in (s,) if s in hm.CASOS else ("cripto", "bolsa", "global"):
        k = hm.CASOS[nombre]
        m, fechas = hm.mercado_historico(carpeta, k)
        r, _, f, spy = hm.correr_todo(m, fechas, k)
        q, g = mi.caminos(tuple(mi.senales(m, k.u)), k.u), k.grupos[0]
        t, ok = mundo(k.titulo[0].upper() + k.titulo[1:], r["usd"][:, g] / CAPITAL, r["usado"][:, g] / CAPITAL, spy, r["ops"][:, g], q.moneda[g], int((f < k.corte).sum()), INTERES / (365 if nombre == "cripto" else 252))
        li += t
        pasan.append(ok)
        cabeza = ["# LAB-MC4 · dinero prestado, resultados", "", "Generado por `herramientas/labmc4.py`. Costos, préstamo (8 % al año) y quiebras incluidos. Examen: después del corte de cada mundo y hasta 2024.", "",
                  f"**Mundos en que pasa la escalera: {sum(pasan)} de {len(pasan)}.**", ""]
        INFORME.write_text("\n".join(cabeza + li), encoding="utf-8")  # si algo se cae después, lo ya hecho queda
        print("\n".join(t), flush=True)
        del m, r


if __name__ == "__main__":
    main(Path(sys.argv[1]))
