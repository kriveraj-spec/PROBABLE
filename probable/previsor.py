"""Previsor de PROBABLE (LAB-PV1, protocolo en investigacion/LAB_PV1.md): qué precios tocará el gráfico y cuándo.

Trabaja sobre las mismas velas de 15 minutos que los ojos (`probable.ojos`). A una hora del día se pregunta, para cada
distancia por arriba y por abajo: ¿llegará el precio hasta ahí antes del cierre de hoy?, ¿y antes del de mañana?

Las distancias se miden en «movimientos normales»: lo que ese activo suele moverse en el tiempo que queda. Lo de abajo es
lo de arriba con el gráfico de cabeza. Formas de contestar:
- `curva`: cuántas veces llegó ese activo tan lejos, a esa hora y en ese sentido. Solo mira distancia, hora y activo.
- `riesgo`: la curva corregida por cuánto se mueve y se negocia hoy, sin mirar el dibujo. `curva_riesgo` promedia ambas.
- `parecidos`: busca los momentos más parecidos de otros días y activos y cuenta cuántas veces llegaron.
- `modelo`: árboles que aprenden qué detalles del gráfico cambian esa cuenta.
- `mezcla`: promedio de los dos anteriores.

Saber hasta dónde puede llegar es información de riesgo y de plazos; no dice hacia dónde irá primero."""

from __future__ import annotations

import numpy as np
import pandas as pd

from probable import ojos

HORAS = (3, 7, 11, 15, 19, 22)  # velas que cierran a las 10:30, 11:30, 12:30, 13:30, 14:30 y 15:15 de Nueva York
PLAZOS = ("hoy", "manana")
REJILLA = np.round(np.arange(0.05, 2.51, 0.05), 2)  # distancias, en movimientos normales
NOTA = (0.25, 0.5, 1.0, 1.5, 2.0)  # las que se califican
BARRERA = 0.5  # «¿qué toca primero?»: igual de lejos por arriba que por abajo, hasta el cierre de mañana
LAM = 0.94
PARECE = ["d", "d_opuesto", "ap", "r1", "r4", "dvwap", "vol_hoy", "gap", "ayer", "dia_previo", "vrel_dia", "spy_ap"]
RASGOS = ["d", *ojos.DETALLES]
AGITACION = ["vol_hoy", "vrel", "vrel_dia"]  # cuánto se mueve y se negocia hoy, sin la forma del gráfico
VECINOS, BIBLIOTECA = 1000, 120_000
SUAVE = 100.0  # momentos del conjunto que pesan en la curva de cada activo
BASES = ("curva", "riesgo", "curva_riesgo")  # lo que ya se sabe sin mirar el dibujo
FORMAS = ("parecidos", "modelo", "mezcla")


# ---------------------------------------------------------------- resultados
def futuros(p: ojos.Panel, prf: np.ndarray, lado: int) -> pd.DataFrame:
    """Una fila por sesión y hora de `HORAS`, con el movimiento normal de cada plazo (`s`, `sm`), lo más lejos que llegó
    en el sentido de `lado` (`sube`, `subem`), dónde cerró hoy (`fin`) y qué barrera tocó primero (`primero`: 1 la de su
    lado, 0 la contraria, NaN ninguna o las dos en la misma vela). Todo en logaritmos con el signo del lado."""
    s_dia, s_resta, _ = ojos.escalas(p, prf)
    c = lado * np.log(p.c)
    h = np.log(p.h) if lado > 0 else -np.log(p.lo)
    lo = np.log(p.lo) if lado > 0 else -np.log(p.h)
    n = len(p.fechas)
    entera = p.completa & (p.velas_dia == ojos.VELAS)
    sigue = np.append(entera[1:], False) & entera  # la sesión siguiente también está entera
    # La noche: varianza típica entre el cierre de una sesión y la apertura de la siguiente, sin mirar la de hoy a mañana.
    noche = np.full(n, np.nan)
    noche[1:] = (np.log(p.o[1:, 0]) - np.log(p.c[np.arange(n - 1), p.velas_dia[:-1] - 1])) ** 2
    noche = pd.Series(noche).ewm(alpha=1 - LAM, ignore_na=True).mean().ffill().to_numpy()
    partes = []
    for k in HORAS:
        hoy_h, hoy_l = h[:, k + 1:], lo[:, k + 1:]
        man_h, man_l = np.full((n, ojos.VELAS), np.nan), np.full((n, ojos.VELAS), np.nan)
        man_h[:-1], man_l[:-1] = h[1:], lo[1:]
        sube = np.max(np.where(entera[:, None], hoy_h, np.nan), axis=1) - c[:, k]
        subem = np.maximum(sube, np.max(np.where(sigue[:, None], man_h, np.nan), axis=1) - c[:, k])
        sm = np.sqrt(s_resta[:, k] ** 2 + noche + s_dia[:, k] ** 2)
        ch, cl = np.concatenate([hoy_h, man_h], axis=1), np.concatenate([hoy_l, man_l], axis=1)
        a = ch - c[:, [k]] >= BARRERA * sm[:, None]
        b = c[:, [k]] - cl >= BARRERA * sm[:, None]
        lejos = ch.shape[1]
        ia = np.where(a.any(axis=1), a.argmax(axis=1), lejos)
        ib = np.where(b.any(axis=1), b.argmax(axis=1), lejos)
        prim = np.where(sigue & (ia != ib), (ia < ib).astype(float), np.nan)
        partes.append(pd.DataFrame({"activo": p.activo, "fecha": p.fechas, "k": k, "sm": sm, "subem": subem,
                                    "fin": np.where(entera, c[:, -1] - c[:, k], np.nan), "primero": prim}))
    return pd.concat(partes, ignore_index=True)


def tabla(paneles: list[ojos.Panel], prf: np.ndarray, lado: int) -> pd.DataFrame:
    """Los rasgos de los ojos en las horas del previsor, con los resultados de los dos plazos."""
    t = ojos.tabla(paneles, prf, lado)
    t = t.loc[t.k.isin(HORAS) & t.y.notna() & (t.franja == t.k)]
    t = t.merge(pd.concat([futuros(p, prf, lado) for p in paneles], ignore_index=True), on=["activo", "fecha", "k"])
    t["u_hoy"], t["u_manana"] = t.sube / t.s, t.subem / t.sm
    t["lado"] = lado
    num = t.select_dtypes("float64").columns
    return t.astype({x: "float32" for x in num})


# ---------------------------------------------------------------- la curva: solo distancia, hora y activo
def curva(t: pd.DataFrame, plazo: str) -> dict:
    """(activo, k, lado) → frecuencia de llegar a cada distancia de la rejilla, suavizada con la del conjunto."""
    out = {}
    for (k, lado), g in t.loc[t[f"u_{plazo}"].notna()].groupby(["k", "lado"]):
        lleg = g[f"u_{plazo}"].to_numpy()[:, None] >= REJILLA
        todos = lleg.mean(axis=0)
        out["", int(k), int(lado)] = todos
        for a, i in g.groupby("activo").indices.items():
            out[a, int(k), int(lado)] = (lleg[i].sum(axis=0) + SUAVE * todos) / (len(i) + SUAVE)
    return out


def leer_curva(cv: dict, t: pd.DataFrame) -> np.ndarray:
    """Matriz fila × rejilla."""
    out = np.empty((len(t), len(REJILLA)), np.float32)
    for (a, k, lado), i in t.groupby(["activo", "k", "lado"]).indices.items():
        out[i] = cv.get((a, int(k), int(lado)), cv["", int(k), int(lado)])
    return out


# ---------------------------------------------------------------- gráficos parecidos
def _lugar(t: pd.DataFrame, mu: np.ndarray, sd: np.ndarray) -> np.ndarray:
    return ((t[PARECE].to_numpy(np.float32) - mu) / sd).astype(np.float32)


def biblioteca(t: pd.DataFrame, plazo: str, rng: np.random.Generator) -> dict:
    """Momentos pasados para comparar, por hora. Junta los dos sentidos: un gráfico al revés también enseña."""
    x = t.loc[t[f"u_{plazo}"].notna()]
    mu = x[PARECE].mean().to_numpy(np.float32)
    sd = np.maximum(x[PARECE].std().to_numpy(np.float32), 1e-6)
    out = {"mu": mu, "sd": sd, "k": {}}
    for k, g in x.groupby("k"):
        if len(g) > BIBLIOTECA:
            g = g.iloc[np.sort(rng.choice(len(g), BIBLIOTECA, replace=False))]
        u = g[f"u_{plazo}"].to_numpy(np.float32)
        out["k"][int(k)] = {"z": _lugar(g, mu, sd), "u": u, "todos": (u[:, None] >= REJILLA).mean(axis=0)}
    return out


def vecinos(z: np.ndarray, donde: np.ndarray, n: int, lote: int = 1000) -> np.ndarray:
    """Índices de los n momentos más cercanos de `donde` a cada fila de `z`."""
    n = min(n, len(donde))
    q = (donde**2).sum(axis=1)
    out = np.empty((len(z), n), np.int32)
    for i in range(0, len(z), lote):
        d = q - 2 * (z[i:i + lote] @ donde.T)
        out[i:i + lote] = np.argpartition(d, n - 1, axis=1)[:, :n]
    return out


def parecidos(bib: dict, t: pd.DataFrame, base: np.ndarray) -> np.ndarray:
    """La curva del activo, corregida por lo que hicieron los gráficos parecidos frente a lo que hicieron todos."""
    out = np.empty_like(base)
    for k, i in t.groupby("k").indices.items():
        b = bib["k"][int(k)]
        orden = np.sort(b["u"][vecinos(_lugar(t.iloc[i], bib["mu"], bib["sd"]), b["z"], VECINOS)], axis=1)
        for j, x in enumerate(REJILLA):
            out[i, j] = base[i, j] + (orden >= x).mean(axis=1) - b["todos"][j]
    return np.clip(out, 0.001, 0.999)


# ---------------------------------------------------------------- modelo
def _logit(p: np.ndarray) -> np.ndarray:
    p = np.clip(p, 1e-3, 1 - 1e-3)
    return np.log(p / (1 - p))


def _entrada(t: pd.DataFrame, base: np.ndarray, x: np.ndarray, rasgos: list[str]) -> np.ndarray:
    return np.column_stack([x, _logit(base), t.k.to_numpy(float), t.lado.to_numpy(float), t[rasgos].to_numpy(np.float32)]
                           ).astype(np.float32)


def ajustar(t: pd.DataFrame, plazo: str, base: np.ndarray, rng: np.random.Generator, vueltas: int = 250, hoja: int = 2000,
            rasgos: list[str] = RASGOS):
    """P(llegar) con árboles. Más lejos nunca es más probable; más frecuente en la curva nunca es menos probable."""
    from sklearn.ensemble import HistGradientBoostingClassifier
    u = t[f"u_{plazo}"].to_numpy()
    vale = np.isfinite(u)
    xs, ys = [], []
    for _ in range(2):  # dos distancias al azar por momento
        j = rng.integers(0, len(REJILLA), len(t))
        xs.append(_entrada(t, base[np.arange(len(t)), j], REJILLA[j], rasgos)[vale])
        ys.append((u >= REJILLA[j])[vale])
    m = HistGradientBoostingClassifier(max_iter=vueltas, learning_rate=0.06, max_leaf_nodes=31, min_samples_leaf=hoja,
                                       l2_regularization=10.0, early_stopping=False, random_state=0,
                                       monotonic_cst=[-1, 1] + [0] * (2 + len(rasgos)))
    return m.fit(np.concatenate(xs), np.concatenate(ys))


def aplicar(m, t: pd.DataFrame, base: np.ndarray, cuales: np.ndarray, rasgos: list[str] = RASGOS) -> np.ndarray:
    """Matriz fila × rejilla con las columnas de `cuales` rellenas (las demás, NaN)."""
    out = np.full_like(base, np.nan)
    for j in cuales:
        out[:, j] = m.predict_proba(_entrada(t, base[:, j], np.full(len(t), REJILLA[j]), rasgos))[:, 1]
    return out


# ---------------------------------------------------------------- todo junto
def aprender(t: pd.DataFrame, plazo: str, semilla: int, **ajuste) -> dict:
    rng = np.random.default_rng(semilla)
    cv = curva(t, plazo)
    base = leer_curva(cv, t)
    return {"plazo": plazo, "curva": cv, "biblioteca": biblioteca(t, plazo, rng), "modelo": ajustar(t, plazo, base, rng, **ajuste),
            "riesgo": ajustar(t, plazo, base, rng, **ajuste, rasgos=AGITACION)}


def prever(sabe: dict, t: pd.DataFrame, cuales: np.ndarray | None = None) -> dict[str, np.ndarray]:
    """P(llegar) de cada forma: matrices fila × rejilla."""
    cuales = np.arange(len(REJILLA)) if cuales is None else cuales
    base = leer_curva(sabe["curva"], t)
    out = {"curva": base, "parecidos": parecidos(sabe["biblioteca"], t, base), "modelo": aplicar(sabe["modelo"], t, base, cuales),
           "riesgo": aplicar(sabe["riesgo"], t, base, cuales, AGITACION)}
    out["curva_riesgo"] = (out["curva"] + out["riesgo"]) / 2
    out["mezcla"] = (out["parecidos"] + out["modelo"]) / 2
    return out


def donde(x: float) -> int:
    """Columna de la rejilla de una distancia."""
    return int(np.argmin(np.abs(REJILLA - x)))


def ajustar_primero(t: pd.DataFrame, vueltas: int = 100, hoja: int = 5000):
    """P(toca primero la barrera de arriba). Aprende solo de momentos en los que alguna se tocó."""
    from sklearn.ensemble import HistGradientBoostingClassifier
    g = t.loc[(t.lado == 1) & t.primero.notna()]
    m = HistGradientBoostingClassifier(max_iter=vueltas, learning_rate=0.03, max_leaf_nodes=15, min_samples_leaf=hoja,
                                       l2_regularization=100.0, early_stopping=False, random_state=0)
    return m.fit(g[["k", *RASGOS]].to_numpy(np.float32), g.primero.to_numpy() == 1), float(g.primero.mean())


def esperar(t: pd.DataFrame, p: np.ndarray, minimo: float = 0.6, roce: float = 1e-4) -> pd.DataFrame:
    """¿Entrar ya o dejar una orden a mejor precio? Para comprar, el mejor precio está abajo: es la fila de `lado` −1 (y la
    de +1 para vender). La orden va en la distancia más lejana (hasta 1) con P(llegar) ≥ `minimo`; se cumple solo si el
    precio la pasa por `roce`; si no, se entra al cierre. `gana` = mejora del precio en pb frente a entrar ya."""
    sirve = (p >= minimo) & (REJILLA <= 1.0)
    hay = sirve.any(axis=1)
    j = np.where(hay, len(REJILLA) - 1 - sirve[:, ::-1].argmax(axis=1), 0)
    mejor = REJILLA[j] * t.s.to_numpy(float)
    llego = hay & (t.sube.to_numpy(float) >= mejor + roce)
    gana = np.where(hay, np.where(llego, mejor, t.fin.to_numpy(float)), 0.0)
    return pd.DataFrame({"activo": t.activo.to_numpy(), "fecha": t.fecha.to_numpy(), "lado": t.lado.to_numpy(),
                         "espera": hay, "llego": llego, "promete": np.where(hay, p[np.arange(len(t)), j], np.nan),
                         "gana": 1e4 * gana})
