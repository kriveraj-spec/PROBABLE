"""Laboratorio privado, sin conexión. Protocolo en investigacion/CX04.md."""

import argparse
import io
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pandas_market_calendars as mc


def cortar(f):
    yield next(f)
    for row in f:
        fecha = row.partition(b",")[0]
        if fecha > b"2024-12-31":
            raise ValueError("Falta el corte")
        if fecha >= b"2016-01-01":
            yield row
        if fecha == b"2024-12-31":
            return
    raise ValueError("Historia truncada")


def leer(d):
    calendario = mc.get_calendar("NYSE").valid_days("2016-01-01", "2024-12-31").tz_localize(None)
    panel = {}
    for a in ("spy", "gld", "tlt"):
        with (d / "stooq" / f"{a}_us_d.csv").open("rb") as f:
            x = pd.read_csv(
                io.BytesIO(b"".join(cortar(f))), parse_dates=["Date"], index_col="Date"
            ).Close
        if not x.index.equals(calendario) or not np.isfinite(x).all() or x.min() <= 0:
            raise ValueError(f"{a}: revisar sesiones {calendario.difference(x.index)[:5]}")
        panel[a] = x
    return pd.DataFrame(panel)


def posiciones(x, k):
    pasado = x.shift(1)
    cambios = pasado.pct_change(fill_method=None)
    pierde = pasado < pasado.shift(20)
    juntos = cambios.gld.rolling(20).corr(cambios.tlt) > 0
    veto = pierde.gld & pierde.tlt & juntos
    if k == 1:
        return (~veto).astype(int).to_numpy()[:-1]
    if k == 2:
        return (~(veto & pierde.spy)).astype(int).to_numpy()[:-1]
    raise ValueError(k)


def libro(w, r, m=1):
    # 0 efectivo, 1 SPY. Cerrar ambas puntas incluso en giros aleatorios.
    antes = np.r_[0, w[:-1]]
    coste = m * 0.000118
    pasos = np.log1p(w * r) + np.abs(w - antes) * np.log1p(-coste)
    pasos[-1] += w[-1] * np.log1p(-coste)
    return pasos


def resumen(y):
    v = np.exp(np.r_[0, y.cumsum()])
    return [float(100 * (v[-1] - 1)), float(100 * (1 - v / np.maximum.accumulate(v)).max())]


def medir(x, k):
    w = posiciones(x, k)
    r = x.spy.pct_change().to_numpy()[1:]
    base = np.ones_like(w)
    a, b = libro(w, r), libro(base, r)
    giros = np.array([libro(np.roll(w, i), r).sum() for i in range(len(w))])
    dif = a - b
    estres = np.sort(dif)[:-5].sum()
    doble = (libro(w, r, 2) - libro(base, r, 2)).sum()
    propio, spy = resumen(a), resumen(b)
    return {
        "regla": propio,
        "spy": spy,
        "efectivo": [0, 0],
        "azar": float(100 * np.expm1(np.median(giros))),
        "p": float(np.mean(giros >= a.sum() - 1e-12)),
        "n": len(w),
        "fuera": int(sum(w == 0)),
        "sin_cinco_pp_rel": float(100 * np.expm1(estres)),
        "doble_pp_rel": float(100 * np.expm1(doble)),
        "robusta": bool(
            propio[0] > max(0, spy[0]) and propio[1] < spy[1] and min(estres, doble) > 0
        ),
    }


def vuelta(x, k):
    a, b = [medir(x.loc[i:j], k) for i, j in [("2016", "2021"), ("2022", "2024")]]
    alfa = 0.05 / (k * (k + 1))
    return {
        "diseno": a,
        "juicio": b,
        "alfa": alfa,
        "pasa": a["robusta"] and b["robusta"] and b["p"] < alfa,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("datos", type=Path)
    p.add_argument("k", type=int)
    args = p.parse_args()
    print(json.dumps(vuelta(leer(args.datos), args.k), allow_nan=False))
