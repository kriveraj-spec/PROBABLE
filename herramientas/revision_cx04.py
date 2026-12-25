"""Revisión de Claude del PR 261 (CX04, laboratorio de Codex): rehace con código propio las vueltas A, B, C y D.

    uv run python -m herramientas.revision_cx04 datos

Reglas en investigacion/CX04*.md de esa rama: cuándo pasar de SPY a efectivo mirando si oro (GLD) y bonos (TLT) caen
juntos. Precios de Alpaca (SIP, ajustados) en vez de Stooq. Añade dos lecturas que el informe no trae: los nueve años
seguidos, y una cartera fija de SPY con la misma exposición media (si gana igual, la regla no eligió bien los días).
Es un diagnóstico sobre años ya vistos: no elige reglas ni habilita nada. Corre en laboratorio.yml (opción
`revision_cx04`). No lee precios de 2025 en adelante ni opera. Escribe investigacion/revision_cx04.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
LADO = 1.18e-4  # costo de SPY por lado, el supuesto de CX04
VUELTA = 2 * np.log1p(-LADO)
TRAMOS = (("2016", "2021"), ("2022", "2024"))


def precios() -> pd.DataFrame:
    from herramientas.labfd1 import barras
    b = barras(["SPY", "GLD", "TLT"], True)
    dia = pd.to_datetime(b.timestamp, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
    c = b.assign(dia=dia).pivot(index="dia", columns="symbol", values="close").loc["2016":"2024"]
    if c.isna().any().any():
        raise ValueError("Faltan cierres")
    return c


def refugios_caen(c: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Por sesión i, con cierres hasta i−1: ¿oro y bonos pierden en 20 sesiones y se mueven juntos? ¿SPY también pierde?"""
    n, r = len(c), c.pct_change().to_numpy()
    v, k = c.to_numpy(), {x: i for i, x in enumerate(c.columns)}
    ambos, spy = np.zeros(n, bool), np.zeros(n, bool)
    for i in range(21, n):
        pierde = v[i - 1] < v[i - 21]
        x, y = r[i - 20:i, k["GLD"]], r[i - 20:i, k["TLT"]]
        ambos[i] = pierde[k["GLD"]] and pierde[k["TLT"]] and np.corrcoef(x, y)[0, 1] > 0
        spy[i] = pierde[k["SPY"]]
    return ambos, spy


def con_memoria(fuera: np.ndarray, spy: np.ndarray) -> np.ndarray:
    """Vuelta C: obedece la salida solo si de las cinco anteriores (obedecidas o no) al menos tres ahorraron y suman."""
    dentro, ahorros, i, n = np.ones(len(spy) - 1, int), [], 0, len(spy)
    while i < n - 1:
        if not fuera[i]:
            i += 1
            continue
        j = i
        while j < n and fuera[j]:
            j += 1  # j: primer cierre de vuelta en SPY; el ahorro se conoce desde j+1
        u = ahorros[-5:]
        if len(u) == 5 and sum(a > 0 for a in u) >= 3 and sum(u) > 0:
            dentro[i:min(j, n - 1)] = 0
        if j < n:
            ahorros.append(float(np.log(spy[i] / spy[j]) + VUELTA))
        i = j
    return dentro


def con_meses(c: pd.DataFrame, archivo: dict) -> np.ndarray:
    """Vuelta D: sale el mes entero si en los meses de contexto igual salir ahorró (mediana y suma, tres o más casos)."""
    dentro, meses = np.ones(len(c) - 1, int), c.index.to_period("M")
    lista = list(meses.unique())
    ultimo = {m: np.flatnonzero(meses == m)[-1] for m in lista}
    for a, b, m in zip(lista, lista[1:], lista[2:], strict=False):
        clave = tuple(bool(x) for x in c.iloc[ultimo[b]] > c.iloc[ultimo[a]])
        ini, fin, previos = ultimo[b] + 1, ultimo[m], archivo.setdefault(clave, [])
        if len(previos) >= 3 and np.median(previos) > 0 and sum(previos) > 0:
            dentro[ini:fin] = 0
        previos.append(float(np.log(c.SPY.iloc[ini] / c.SPY.iloc[fin]) + VUELTA))
    return dentro


def cuenta(peso: np.ndarray, r: np.ndarray) -> np.ndarray:
    """Riqueza (empieza en 1) con costo en cada cambio de peso, al comprar y al liquidar."""
    cambio = np.abs(np.diff(np.r_[0, peso]))
    pasos = np.log1p(peso * r) + np.log1p(-LADO * cambio)
    pasos[-1] += np.log1p(-LADO * peso[-1])
    return np.exp(np.r_[0, pasos.cumsum()])


def lectura(v: np.ndarray) -> dict:
    return {"gana_pct": round(100 * float(v[-1] - 1), 2),
            "caida_pct": round(100 * float((1 - v / np.maximum.accumulate(v)).max()), 2)}


def main() -> None:
    c = precios()
    out: dict = {}
    largas: dict = {x: [] for x in ("A", "B", "C", "D")}
    archivo: dict = {}
    for a, z in TRAMOS:
        t = c.loc[a:z]
        spy = t.SPY.to_numpy()
        r = spy[1:] / spy[:-1] - 1
        fuera, baja = refugios_caen(t)
        pesos = {"A": (~fuera[:-1]).astype(int), "B": (~(fuera & baja)[:-1]).astype(int),
                 "C": con_memoria(fuera, spy), "D": con_meses(t, archivo)}
        fila = {"SPY": lectura(cuenta(np.ones(len(r)), r))}
        for k, w in pesos.items():
            giros = np.array([cuenta(np.roll(w, i), r)[-1] for i in range(len(w))])
            v = cuenta(w, r)
            fila[k] = {**lectura(v), "dias_fuera": int((w == 0).sum()), "p_giro": round(float((giros >= v[-1] - 1e-12).mean()), 4),
                       "misma_exposicion_fija": lectura(cuenta(np.full(len(r), w.mean()), r))}
            largas[k].append(w)
        out[f"{a}-{z}"] = fila
    spy = c.SPY.to_numpy()
    r = spy[1:] / spy[:-1] - 1
    todo = {"SPY": lectura(cuenta(np.ones(len(r)), r))}
    for k, (w1, w2) in largas.items():
        w = np.r_[w1, 1, w2]  # la noche entre los dos tramos se pasa en SPY
        todo[k] = {**lectura(cuenta(w, r)), "dias_fuera": int((w == 0).sum()),
                   "misma_exposicion_fija": lectura(cuenta(np.full(len(r), w.mean()), r))}
    out["2016-2024 seguidos"] = todo
    texto = json.dumps(out, ensure_ascii=False, indent=1)
    (RAIZ / "investigacion" / "revision_cx04.json").write_text(texto + "\n", encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
