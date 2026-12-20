"""El estimando es la media por evento. El azar se simula por mes completo."""

from itertools import product

import numpy as np
import pandas as pd

BLOQUES = {"diseño": (2016, 2021), "juicio": (2022, 2024)}
SEMILLA = 20261220


def mensual(neto: pd.Series) -> float:
    x = neto.dropna()
    if x.empty:
        return 1.0
    m = x.groupby(x.index.to_period("M")).sum().to_numpy()
    corte = m.sum()
    if len(m) <= 16:
        signos = np.array(list(product((-1, 1), repeat=len(m))), dtype=np.int8)
        extra = 0
    else:
        signos = np.random.default_rng(SEMILLA).choice([-1, 1], (20000, len(m)))
        extra = 1
    extremos = ((signos * m).sum(axis=1) >= corte).sum()
    return float((extremos + extra) / (len(signos) + extra))


def holm(ps):
    if any(not 0 <= p <= 1 for p in ps.values()):
        raise ValueError("p fuera de rango")
    anterior = 0
    ajustados = {}
    for i, k in enumerate(sorted(ps, key=ps.get)):
        anterior = min(1.0, max(anterior, (len(ps) - i) * ps[k]))
        ajustados[k] = anterior
    return ajustados


def resumen(m):
    x = m.dropna(subset=["bruto", "coste"])
    neto = x.bruto - x.coste
    anual = neto.groupby(neto.index.year)
    return {
        "n": len(x),
        "bruto": x.bruto.mean(),
        "coste": x.coste.mean(),
        "neto": neto.mean(),
        "doble": (neto - x.coste).mean(),
        "acierto": (neto > 0).mean() * 100,
        "sin_mejor": neto.sort_values().iloc[:-1].mean(),
        "sin_decil_superior": neto.sort_values().iloc[: int(len(neto) * 0.90)].mean(),
        "peor": neto.min(),
        "anual": anual.mean().to_dict(),
        "sin_un_anio": {a: neto[neto.index.year != a].mean() for a in anual.groups},
    }


def familia(casos):
    if set(casos) != set(range(1, 7)):
        raise ValueError("Se requieren seis hipótesis")
    resultado, ps = {}, {}
    for k, df in casos.items():
        if not df.index.is_unique or not df.index.year.isin(range(2016, 2025)).all():
            raise ValueError("Fechas repetidas o fuera del protocolo")
        suficiente = True
        bloques = {}
        for nombre, (a, b) in BLOQUES.items():
            m = df[(df.index.year >= a) & (df.index.year <= b)]
            valido = np.isfinite(m[["bruto", "coste"]]).all(axis=1)
            x = m.loc[valido & m.get("activo", True)]
            suficiente &= bool(len(x) and valido.mean() >= 0.9)
            bloques[nombre] = resumen(x) | {"previstos": len(m), "validos": int(valido.sum())}
        ps[k] = mensual(x.bruto - x.coste) if suficiente else 1.0
        resultado[k] = bloques | {"p": ps[k], "cobertura": suficiente}
    for k, p in holm(ps).items():
        r = resultado[k]
        r.update(holm=p, pasa=bool(p <= 0.05 and all(r[t]["neto"] > 0 for t in BLOQUES)))
    return resultado
