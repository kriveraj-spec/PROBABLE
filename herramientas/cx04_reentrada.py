"""CX04-M. Sólo simulación retrospectiva. Ver investigacion/CX04-M.md."""

import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import cx04_riesgo as lab
from herramientas.cx04 import leer, presupuesto


def reentrada(r, q, alarma):
    """La fila t mide el retorno t. El último conocido al decidir es t-2."""
    if not (r.index.equals(q.index) and r.index.equals(alarma.index)) or alarma.isna().any():
        raise ValueError("Series incompatibles")
    inicio = alarma & ~alarma.shift(fill_value=False)
    episodio = inicio.cumsum().where(alarma, 0)
    edad = alarma.groupby(episodio).cumsum()
    dentro = (-r <= q) & alarma
    # No heredar una observación del episodio anterior ni del día previo.
    visto = (edad >= 3) & dentro.shift(2, fill_value=False)
    regreso = visto.groupby(episodio).cummax() & alarma
    h = lab.dimensionar(q)
    return pd.DataFrame(
        {
            "r": r,
            "q": q,
            "h": h,
            "i": h.mask(alarma, 0.0),
            "w": h.mask(alarma & ~regreso, 0.0),
            "episodio": episodio,
            "edad": edad,
            "elegible": (edad >= 3) & (h > 0),
        }
    )


def preparar(spy):
    base = lab.preparar(spy, 8)
    return reentrada(base.r, base.q, lab.vetar(base.r, base.q))


def grupos(df):
    """Celdas de intercambio. Sólo días elegibles con pesos variables."""
    bloques = []
    for idx in df.groupby([df.index.year, "h"]).indices.values():
        ii = idx[df.elegible.to_numpy()[idx]]
        k = int((df.w.to_numpy()[ii] > 0).sum())
        if 0 < k < len(ii):
            bloques.append((ii, k))
    return bloques


def calendarios(w, h, bloques, exacto):
    if exacto:
        opciones = (itertools.combinations(ii, k) for ii, k in bloques)
        for seleccion in itertools.product(*opciones):
            candidato = w.copy()
            for (ii, _), elegido in zip(bloques, seleccion, strict=True):
                candidato[ii] = 0
                candidato[list(elegido)] = h[ii[0]]
            yield candidato
    else:
        rng = np.random.default_rng(26113)
        for _ in range(lab.SORTEOS):
            candidato = w.copy()
            for ii, _ in bloques:
                candidato[ii] = rng.permutation(w[ii])
            yield candidato


def giro(r, w):
    """Importe negociado como suma de fracciones de la riqueza de cada fecha."""
    deriva = w * (1 + r) / (1 + w * r)
    antes = np.zeros_like(w)
    antes[..., 1:] = deriva[..., :-1]
    return np.abs(lab.negociar(antes, w)).sum(axis=-1) + deriva[..., -1]


def azar(df):
    r, w, h = (df[c].to_numpy() for c in ("r", "w", "h"))
    bloques = grupos(df)
    n = math.prod(math.comb(len(ii), k) for ii, k in bloques)
    exacto = n <= lab.SORTEOS
    netos, brutos, giros = [], [], []
    generador = calendarios(w, h, bloques, exacto)
    while lote := list(itertools.islice(generador, 256)):
        m = np.stack(lote)
        netos.extend(lab.cartera(r, m).sum(axis=1))
        brutos.extend(np.log1p(r * m).sum(axis=1))
        giros.extend(giro(r, m))
    mejores = int(np.sum(np.array(netos) >= lab.cartera(r, w).sum() - 1e-12))
    ajuste = int(not exacto)
    limite = presupuesto(13, min(n, lab.SORTEOS + 1))
    return {
        "posibles": n,
        "exacto": exacto,
        "evaluados": len(netos),
        "igualan": mejores,
        "p": (mejores + ajuste) / (len(netos) + ajuste),
        **limite,
        "azar": float(100 * np.median(np.expm1(netos))),
        "azar_bruto": float(100 * np.median(np.expm1(brutos))),
        "regla_bruto": float(100 * np.expm1(np.log1p(r * w).sum())),
        "giro_azar": float(np.median(giros)),
        "giro_regla": float(giro(r, w)),
    }


def episodios(df, exceso):
    """Agrupar por alarma. Atribuir también el coste del retorno común a H."""
    cambio = df.w > df.i
    saldos = []
    for e in df.episodio[cambio].unique():
        dias = df.episodio.eq(e).to_numpy(copy=True)
        fin = np.flatnonzero(dias)[-1]
        if fin + 1 < len(dias):
            dias[fin + 1] = True
        saldos.append(float(exceso[dias].sum()))
    return {
        "dias_recuperados": int(cambio.sum()),
        "subidas": int(sum(cambio & (df.r > 0))),
        "bajadas": int(sum(cambio & (df.r < 0))),
        "episodios": len(saldos),
        "positivos": int(sum(x > 0 for x in saldos)),
        "relativo_i": float(100 * np.expm1(exceso.sum())),
        "sin_mejor_relativo_i": float(100 * np.expm1(exceso.sum() - max(saldos, default=0))),
    }


def medir(df, peso, peso_diseno=None):
    r, w, h, i = (df[c].to_numpy() for c in ("r", "w", "h", "i"))
    m, referencia, veto = (lab.cartera(r, x) for x in (w, h, i))
    spy = lab.mantener(r, 1.0)
    controles = {"spy": spy, "h": referencia, "i": veto, "pasivo": lab.mantener(r, peso)}
    if peso_diseno is not None:
        controles["pasivo_diseno"] = lab.mantener(r, peso_diseno)
    datos = {k: lab.estadisticas(v) for k, v in controles.items()}
    regla = lab.estadisticas(m)
    placebo = azar(df)
    doble = lab.cartera(r, w, 2 * lab.COSTE) - lab.cartera(r, np.ones_like(w), 2 * lab.COSTE)
    sin5 = np.sort(m - spy)[:-5].sum()
    robusta = (
        regla["neto"] > max(0, placebo["azar"], *(v["neto"] for v in datos.values()))
        and regla["caida"] < min(datos["spy"]["caida"], datos["h"]["caida"])
        and min(doble.sum(), sin5) > 0
        and placebo["regla_bruto"] > placebo["azar_bruto"]
    )
    return {
        "desde": str(df.index[0].date()),
        "hasta": str(df.index[-1].date()),
        "n": len(df),
        "esperas": int(sum(w == 0)),
        "elegibles": int(df.elegible.sum()),
        "exposicion": float(w.mean() * 100),
        "regla": regla,
        "efectivo": 0.0,
        **datos,
        **episodios(df, m - veto),
        **placebo,
        "doble_rel": float(100 * np.expm1(doble.sum())),
        "sin5_rel": float(100 * np.expm1(sin5)),
        "robusta": bool(robusta),
    }


def laboratorio(datos):
    spy = leer(datos).spy
    df = preparar(spy)
    cal = df.loc["2016"].dropna(subset=["r", "q"]).iloc[:63]
    if len(cal) != 63 or cal.r.std() == 0:
        raise ValueError("Calibración insuficiente")
    peso = float(np.clip((cal.r * cal.w).std() / cal.r.std(), 0, 1))
    inicio = df.index.get_loc(cal.index[-1]) + 2
    diseno = medir(df.iloc[inicio:].loc[:"2021"], peso)
    fijo = min(1.0, diseno["regla"]["vol"] / diseno["spy"]["vol"])
    juicio = medir(df.loc["2022":"2024"].iloc[1:], peso, fijo)
    return {
        "peso_pasivo": peso,
        "peso_diseno": fijo,
        "diseno": diseno,
        "juicio": juicio,
        "pasa": bool(
            diseno["robusta"]
            and juicio["robusta"]
            and juicio["resolucion_suficiente"]
            and juicio["p"] < juicio["alfa"]
        ),
        "sha256_spy": hashlib.sha256(spy.to_csv(lineterminator="\n").encode()).hexdigest(),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("datos", type=Path)
    print(json.dumps(laboratorio(parser.parse_args().datos), indent=2, allow_nan=False))
