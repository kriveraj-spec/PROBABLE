"""Réplicas sin importar el código original. Resultados monetarios en puntos básicos."""

import numpy as np
import pandas as pd

from .datos import INDICES, INV, coste, validar
from .eventos import par
from .inferencia import BLOQUES, holm, mensual, resumen

OMITIDAS = ["2017-02-01", "2017-11-01", "2018-08-01", "2023-02-01", "2023-11-01"]
ANOMALAS = ["2019-06-21", "2019-11-05", "2021-12-02"]


def bloques(x):
    return {
        "total": x,
        **{k: x[(x.index.year >= a) & (x.index.year <= b)] for k, (a, b) in BLOQUES.items()},
    }


def estadisticas(x):
    return {k: resumen(m) | {"p_mes": mensual(m.bruto - m.coste)} for k, m in bloques(x).items()}


def bootstrap(rng, x, n):
    v = x.to_numpy()
    if not len(v):
        return np.full(n, np.nan)
    return v[rng.integers(0, len(v), size=(n, len(v)))].mean(axis=1)


def fed(datos, fechas, activos=INDICES, entrada="c1400", salida="c1345", saltar=False):
    rend = {}
    for a in activos:
        d = datos[a][list(dict.fromkeys([entrada, salida]))]
        if saltar:  # sólo para reconstruir los pares de sesiones de LAB-44
            d = d.dropna()
        rend[a] = 1e4 * (d[salida] / d[entrada].shift(1) - 1)
    v = pd.DataFrame(rend).mean(axis=1, skipna=saltar).dropna()
    muestra = pd.DataFrame(
        {"bruto": v.loc[v.index.isin(fechas)], "coste": np.mean([coste(a) for a in activos])}
    )
    return muestra, v.loc[~v.index.isin(fechas)]


def evaluar_fed(datos, fechas, **opciones):
    m, resto = fed(datos, fechas, **opciones)
    if m.empty or resto.empty:
        return {"faltan": len(fechas)}
    bs = bootstrap(np.random.default_rng(20261213), m.bruto, 4000)
    # Comparación contemporánea por reunión. Los días de control son sólo para inferencia.
    control = resto.groupby(resto.index.to_period("M")).mean()
    exceso = m.bruto - control.reindex(m.index.to_period("M")).to_numpy()
    return estadisticas(m) | {
        "resto": resto.mean(),
        "p_neto": (bs <= m.coste.mean()).mean(),
        "p_resto": (bs <= resto.mean()).mean(),
        "faltan": len(fechas) - len(m),
        "exceso_juicio": exceso.loc["2022":].mean(),
        "p_exceso_juicio": mensual(exceso.loc["2022":]),
        "sin_mejor": m.bruto.sort_values().iloc[:-1].mean() - m.coste.mean(),
    }


def pruebas_fed(datos, externos):
    f = pd.DatetimeIndex(pd.read_csv(INV / "flujo_fomc.csv", parse_dates=["fecha"]).fecha)
    validar(f)
    if len(f) != 71 or not f.isin(datos["SPY"].index).all():
        raise ValueError("Calendario FOMC")
    antes = f.difference(pd.to_datetime(OMITIDAS))
    fijo = {"entrada": "fijo_c1400", "salida": "fijo_c1345", "saltar": True}
    casos = {
        "LAB44": evaluar_fed(datos, antes, **fijo),
        "71_salto": evaluar_fed(datos, f, **fijo),
        "estricto": evaluar_fed(datos, f),
    }
    for t in ("c1345", "c1415", "close"):
        casos[t] = evaluar_fed(datos, f, entrada=t)
    for a in INDICES:
        casos[a] = evaluar_fed(datos, f, activos=[a])
    for a in ("SPY", "QQQ", "VOO"):
        casos["noche_" + a] = evaluar_fed(externos, f, activos=[a], entrada="close", salida="open")
    return casos


def marcas(idx, anuncios, k=5, *, causal=False, posterior=False, desplazar=0):
    validar(idx)
    posiciones = idx.get_indexer(anuncios.index)
    if (posiciones < 0).any():
        raise ValueError("Subasta en día inhábil")
    fin = posiciones + desplazar
    inicio = fin - k + 1
    if posterior:
        inicio, fin = fin + 1, fin + k
    elif causal:
        # La primera entrada admisible es el cierre de la sesión TRAS el aviso.
        # El primer retorno diario devengado se etiqueta al cierre siguiente.
        inicio = np.maximum(inicio, idx.searchsorted(anuncios.anuncio, side="right") + 1)
    marca = np.zeros(len(idx), dtype=bool)
    for i, j in zip(inicio, fin):
        if 0 <= j < len(idx) and i <= j:
            marca[max(1, i) : j + 1] = True
    return pd.Series(marca, index=idx)


def tramos(c, marca, activo):
    """Una sola exposición durante cada unión de intervalos adyacentes."""
    if not c.index.equals(marca.index) or marca.iloc[0]:
        raise ValueError("Sin precio base")
    ini = np.flatnonzero(marca & ~marca.shift(1, fill_value=False)) - 1
    fin = np.flatnonzero(marca & ~marca.shift(-1, fill_value=False))
    dias = (c.index[fin] - c.index[ini]).days.to_numpy()
    bruto = 1e4 * (1 - c.to_numpy()[fin] / c.to_numpy()[ini])
    return pd.DataFrame(
        {"bruto": bruto, "coste": coste(activo) + 100 * dias / 365, "entrada": c.index[ini]},
        index=c.index[fin],
    )


def diferencial(c, marca, signo=-1, replicar=False):
    r = c.pct_change(fill_method=None).dropna() * 1e4
    ev, ctrl = r[marca.loc[r.index]], r[~marca.loc[r.index]]
    salida = {
        "n": len(ev),
        "evento": ev.mean(),
        "resto": ctrl.mean(),
        "dif": signo * (ev.mean() - ctrl.mean()),
    }
    if replicar:
        rng = np.random.default_rng(20261213)
        d = bootstrap(rng, ev, 10000) - bootstrap(rng, ctrl, 10000)
        salida["p"] = (signo * d <= 0).mean()
    return salida


def pruebas_subastas(c, externos):
    sub = pd.read_csv(
        INV / "flujo_anuncios_tesoro.csv", parse_dates=["fecha", "anuncio"], index_col="fecha"
    )
    validar(sub.index)
    if (sub.anuncio > sub.index).any() or sub.anuncio.isna().any():
        raise ValueError("Anuncio imposible")
    nominales = sub.loc[sub.tipo == "nominal"]
    variantes = {
        "LAB50": {},
        "posterior": {"k": 3, "posterior": True},
        "t3": {"k": 3},
        "t6": {"k": 6},
        "t7": {"k": 7},
        "desfase": {"desplazar": 1},
        "anuncio": {"causal": True},
    }
    banderas = {k: marcas(c.index, sub, **v) for k, v in variantes.items()}
    banderas["nominales"] = marcas(c.index, nominales)
    banderas["sin_anomalas"] = marcas(c.index, sub.drop(pd.to_datetime(ANOMALAS)))
    banderas["depurado"] = marcas(
        c.index, nominales.drop(pd.to_datetime(ANOMALAS), errors="ignore"), causal=True
    )
    out = {}
    for k, m in banderas.items():
        out[k] = diferencial(c, m, 1 if k == "posterior" else -1, k in ("LAB50", "posterior"))
        if k != "posterior":
            out[k]["tramos"] = estadisticas(tramos(c, m, "TLT"))
    for a in ("IEF", "TLT"):
        for k in ("LAB50", "anuncio"):
            serie = externos[a].close
            m = banderas[k]
            out[a + "_" + k] = diferencial(serie, m) | {"tramos": estadisticas(tramos(serie, m, a))}
    out["holm"] = holm({k: out[k]["p"] for k in ("LAB50", "posterior")})
    return out


def pruebas_mes(diarias, sip):
    def evaluar(x):
        resultado = estadisticas(x)
        for bloque, m in bloques(x).items():
            bs = bootstrap(np.random.default_rng(74), (m.bruto - m.coste).dropna(), 20000)
            resultado[bloque]["p_boot"] = (bs <= 0).mean() if np.isfinite(bs).all() else None
        return resultado

    salida = {
        "LAB74": evaluar(par(diarias, prestamo=False)),
        "intradía": evaluar(par(sip, prestamo=False)),
        "t5": evaluar(par(diarias)),
        "literal_t6": evaluar(par(diarias, k=6)),
        "senal_previa": evaluar(par(diarias, anticipo=1)),
        "siguiente": evaluar(par(diarias, apertura=True)),
        "sip": evaluar(par(sip, anticipo=1)),
    }
    for k in (3, 6, 7):
        salida[f"t{k}"] = evaluar(par(diarias, k=k, anticipo=1))
    for a, b in (("SPY", "TLT"), ("QQQ", "TLT"), ("SPY", "IEF"), ("VOO", "TLT"), ("VOO", "IEF")):
        salida[a + "_" + b] = evaluar(par(diarias, (a, b), anticipo=1))
    raw = {k: v.assign(close=v.close_raw) for k, v in diarias.items()}
    salida["sin_dividendos"] = evaluar(par(raw, anticipo=1))
    return salida
