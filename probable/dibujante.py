"""Dibujante de PROBABLE (LAB-DB1, protocolo en investigacion/LAB_DB1.md): dibuja cómo podría seguir el gráfico, con la
probabilidad de cada dibujo, mide cuánto se pareció lo que pasó y analiza qué falló para corregirse.

Trabaja sobre las velas de 15 minutos de los ojos (`probable.ojos`), con dos plazos:
- `dia`: las 26 velas siguientes (una sesión entera, con la noche en medio), desde cuatro horas distintas.
- `semana`: las cinco sesiones siguientes, cuatro puntos por sesión, desde el cierre.

Todo recorrido se mide en «movimientos normales»: lo que ese activo suele moverse en ese plazo, ya corregido por lo
agitado que va hoy. Así un bono y NVDA se dibujan en la misma hoja. `DIBUJOS` formas típicas, aprendidas de los
recorridos reales, son el vocabulario; prever es repartir probabilidad entre ellas y fallar es que ocurra otra.

El aprendiz (`Aprendiz`) recibe cada fallo cuando ya se conoce el resultado y mueve cuatro perillas: cuánto confía en
cada experto, qué formas están saliendo más, y por activo, tamaño y rumbo.

Un dibujo probable no es una orden: aquí no se decide comprar ni vender."""

from __future__ import annotations

import copy

import numpy as np
import pandas as pd

from probable import ojos

V = ojos.VELAS
HORAS = (3, 11, 19, 25)  # cierran a las 10:30, 12:30, 14:30 y 16:00 de Nueva York
PUNTOS_SEMANA = (6, 12, 19, 25)  # 11:15, 12:45, 14:30 y 16:00
SESIONES = 5
PLAZOS = {"dia": V, "semana": SESIONES * len(PUNTOS_SEMANA)}  # puntos de cada recorrido
LEJOS = {"dia": 1, "semana": SESIONES, "mes": 21}  # sesiones que abarca; `mes` (LAB-DB2) usa un punto por cierre
DIBUJOS = 12
CERCA = 0.5  # una vela «se parece» si queda a medio movimiento normal o menos del dibujo
PARECIDO = 0.7  # el dibujo acertó si se parecieron 7 de cada 10 velas
VELAS_ATRAS = (1, 2, 3, 4, 6, 8, 10, 13, 16, 20, 26)
DIAS_ATRAS = (2, 3, 5, 10, 20, 40, 60, 120)
FORMA_PASADA = [*(f"v{j}" for j in VELAS_ATRAS), *(f"d{j}" for j in DIAS_ATRAS)]
AGITACION = ["vol_hoy", "vol_larga", "vrel", "vrel_dia", "abs_ap", "abs_v26", "spy_vol_hoy", "spy_vol_larga",
             *(f"k{k}" for k in HORAS)]
RASGOS = [*AGITACION, *FORMA_PASADA, "ap", "dvwap", "sitio", "mecha_alta", "mecha_baja", "cuerpo", "gap", "alto20", "bajo20",
          "spy_ap", "spy_v26", "spy_d5", "spy_d20", "amplitud", "amplitud_ayer", "puesto5", "puesto20", "lunes", "viernes",
          "cambio_mes"]
TOPE = 5.0
VECINOS, BIBLIOTECA, SUAVE = 500, 60_000, 200.0
AVISO = "sale de lo que suele ocurrir según lo agitado que está el mercado; mirar la forma del gráfico no lo mejoró (LAB-DB1 y LAB-DB2)"
CAUSAS = {"noche": "el salto de la noche", "mercado": "lo arrastró el mercado entero", "tamano": "se movió más o menos de lo dibujado",
          "rumbo": "fue al revés", "propio": "algo propio del activo que el gráfico no mostraba"}


# ---------------------------------------------------------------- recorridos
def recorridos(p: ojos.Panel, prf: np.ndarray, plazo: str) -> dict[str, np.ndarray]:
    """Por sesión y hora de `HORAS` (filas aplanadas): `z` recorrido real en movimientos normales, `zn` la parte acumulada
    que vino de las noches, `s` el movimiento normal, `fin` la sesión en que se conoce entero. NaN si falta alguna vela."""
    n = len(p.fechas)
    s_dia, s_resta, _ = ojos.escalas(p, prf)
    hecho = np.cumsum(prf)
    entera = p.completa & (p.velas_dia == V)
    c = np.where(entera[:, None], np.log(p.c), np.nan)
    salto = np.full(n, np.nan)
    salto[1:] = np.log(p.o[1:, 0]) - np.log(p.c[np.arange(n - 1), p.velas_dia[:-1] - 1])
    noche = pd.Series(salto**2).ewm(alpha=1 - ojos.LAM, ignore_na=True).mean().ffill().to_numpy()
    horas = HORAS if plazo == "dia" else (V - 1,)
    lejos = LEJOS[plazo]

    def corrido(x: np.ndarray, d: int) -> np.ndarray:
        y = np.full(x.shape, np.nan)
        if d < n:
            y[:n - d] = x[d:]
        return y

    partes = []
    for k in horas:
        if plazo == "dia":
            cam = np.concatenate([c[:, k + 1:], corrido(c, 1)[:, :k + 1]], axis=1)
            noc = np.concatenate([np.zeros((n, V - 1 - k)), np.repeat(corrido(salto, 1)[:, None], k + 1, axis=1)], axis=1)
            var = s_resta[:, k] ** 2 + noche + s_dia[:, k] ** 2 * hecho[k]
        elif plazo == "mes":  # solo cierres: aquí sí valen las sesiones cortas
            fin_dia = np.where(p.completa, np.log(p.c)[np.arange(n), p.velas_dia - 1], np.nan)
            cam = np.stack([corrido(fin_dia, d) for d in range(1, lejos + 1)], axis=1)
            noc = np.cumsum([corrido(salto, d) for d in range(1, lejos + 1)], axis=0).T
            var = lejos * (noche + s_dia[:, k] ** 2)
        else:
            q = len(PUNTOS_SEMANA)
            cam = np.concatenate([corrido(c, d)[:, PUNTOS_SEMANA] for d in range(1, SESIONES + 1)], axis=1)
            noc = np.repeat(np.cumsum([corrido(salto, d) for d in range(1, SESIONES + 1)], axis=0).T, q, axis=1)
            var = SESIONES * (noche + s_dia[:, k] ** 2)
        s = np.sqrt(var)
        with np.errstate(divide="ignore", invalid="ignore"):
            partes.append((np.full(n, k), (cam - c[:, [k]]) / s[:, None], noc / s[:, None], s, np.minimum(np.arange(n) + lejos, n)))
    k, z, zn, s, fin = (np.concatenate(x) for x in zip(*partes, strict=True))
    return {"k": k, "i": np.tile(np.arange(n), len(horas)), "z": z.astype(np.float32), "zn": zn.astype(np.float32), "s": s, "fin": fin}


# ---------------------------------------------------------------- lo que se ve en el gráfico
def ver(p: ojos.Panel, prf: np.ndarray) -> pd.DataFrame:
    """Rasgos por sesión y hora de `HORAS`. Solo usa velas hasta k; lo anterior a hoy, de sesiones ya cerradas."""
    n = len(p.fechas)
    s_dia, _, vol_hoy = ojos.escalas(p, prf)
    c, o, h, lo = (np.log(x) for x in (p.c, p.o, p.h, p.lo))
    ultimo = c[np.arange(n), p.velas_dia - 1]
    cierre = pd.Series(ultimo).ffill().to_numpy()
    q = pd.Series(np.where(p.completa, ojos.r2(p).sum(axis=1), np.nan))
    larga = np.sqrt(q.rolling(60, min_periods=20).mean().ffill().shift(1).to_numpy(float))
    alto20, bajo20 = (pd.Series(getattr(x, f)(axis=1)).rolling(20, min_periods=5).agg(f).shift(1).to_numpy(float)
                      for x, f in ((pd.DataFrame(h), "max"), (pd.DataFrame(lo), "min")))
    plano = pd.Series(c.ravel()).ffill().to_numpy()
    med_v, cum_v = ojos._mediana_previa(p, p.v), np.cumsum(np.nan_to_num(p.v), axis=1)
    med_cum = ojos._mediana_previa(p, cum_v)
    vwap = np.log(np.cumsum(np.nan_to_num(p.vw * p.v), axis=1) / np.where(cum_v > 0, cum_v, np.nan))
    falta = np.isnan(c)
    maxi = np.maximum.accumulate(np.where(falta, -np.inf, h), axis=1)
    mini = np.minimum.accumulate(np.where(falta, np.inf, lo), axis=1)
    sin_huecos = np.cumsum(~falta, axis=1) == np.arange(1, V + 1)[None, :]
    fechas = p.fechas.to_numpy().astype("datetime64[D]")
    mes = fechas.astype("datetime64[M]")
    van = np.busday_count(mes.astype("datetime64[D]"), fechas)
    quedan = np.busday_count(fechas, (mes + 1).astype("datetime64[D]")) - 1
    partes = []
    for k in HORAS:
        s, ck = s_dia[:, k], c[:, k]
        avance = np.sqrt((k + 1) / V)
        f = {"activo": p.activo, "fecha": p.fechas, "i": np.arange(n), "k": k, "sd": s}
        with np.errstate(divide="ignore", invalid="ignore"):
            f |= {"vol_hoy": vol_hoy[:, k], "vol_larga": np.log(s / larga), "vrel": np.log(p.v[:, k] / med_v[:, k]),
                  "vrel_dia": np.log(cum_v[:, k] / med_cum[:, k]), "ap": (ck - o[:, 0]) / (s * avance), "dvwap": (ck - vwap[:, k]) / (s * avance),
                  "sitio": np.where(maxi[:, k] > mini[:, k], (ck - mini[:, k]) / (maxi[:, k] - mini[:, k]) - 0.5, 0.0),
                  "mecha_alta": (h[:, k] - np.maximum(o[:, k], ck)) / (s / np.sqrt(V)), "mecha_baja": (np.minimum(o[:, k], ck) - lo[:, k]) / (s / np.sqrt(V)),
                  "cuerpo": (ck - o[:, k]) / (s / np.sqrt(V)), "alto20": (alto20 - ck) / s, "bajo20": (ck - bajo20) / s,
                  "gap": (o[:, 0] - np.r_[np.nan, cierre[:-1]]) / s}
            aqui = np.arange(n) * V + k
            for j in VELAS_ATRAS:
                f[f"v{j}"] = np.where(aqui >= j, ck - plano[np.maximum(aqui - j, 0)], np.nan) / (s * np.sqrt(j / V))
            for j in DIAS_ATRAS:
                f[f"d{j}"] = np.r_[np.full(min(j, n), np.nan), ck[j:] - cierre[:max(n - j, 0)]] / (s * np.sqrt(j))
        f |= {"abs_ap": np.abs(f["ap"]), "abs_v26": np.abs(f["v26"]), **{f"k{j}": float(j == k) for j in HORAS}}
        f |= {"lunes": (p.fechas.dayofweek == 0).astype(float), "viernes": (p.fechas.dayofweek == 4).astype(float),
              "cambio_mes": ((van < 3) | (quedan < 3)).astype(float)}
        t = pd.DataFrame(f)
        partes.append(t.loc[sin_huecos[:, k] & np.isfinite(s) & (s > 0) & np.isfinite(larga) & (p.velas_dia == V)])
    return pd.concat(partes, ignore_index=True)


def tabla(paneles: list[ojos.Panel], prf: np.ndarray) -> pd.DataFrame:
    """Lo que se ve en cada activo, sesión y hora, con el mercado y los demás activos en ese mismo instante."""
    t = pd.concat([ver(p, prf) for p in paneles if len(p.fechas)], ignore_index=True)
    g = [t.fecha, t.k]
    t["amplitud"] = np.sign(t.ap).groupby(g).transform("mean")
    t["amplitud_ayer"] = np.sign(t.v26).groupby(g).transform("mean")
    for j in (5, 20):
        t[f"puesto{j}"] = t[f"d{j}"].groupby(g).rank(pct=True) - 0.5
    spy = t.loc[t.activo == "SPY", ["fecha", "k", "ap", "v26", "d5", "d20", "vol_hoy", "vol_larga"]]
    t = t.merge(spy.rename(columns={x: f"spy_{x}" for x in spy.columns[2:]}), on=["fecha", "k"], how="left")
    t[RASGOS] = np.clip(np.nan_to_num(t[RASGOS].to_numpy(np.float32), nan=0.0, posinf=TOPE, neginf=-TOPE), -TOPE, TOPE)
    return t


def con_futuro(t: pd.DataFrame, paneles: list[ojos.Panel], prf: np.ndarray, plazo: str) -> dict:
    """Une lo que se vio con lo que pasó. Devuelve la tabla de los momentos con recorrido entero y sus matrices, y el
    recorrido de SPY en ese mismo tramo (para saber cuánto fue cosa del mercado)."""
    todos = {p.activo: (p, recorridos(p, prf, plazo)) for p in paneles}
    sesiones = pd.DatetimeIndex(sorted(set().union(*(p.fechas for p in paneles))))
    ts, zs, zns, spys = [], [], [], []
    spy = {}
    if "SPY" in todos:
        p, r = todos["SPY"]
        spy = {(p.fechas[i], k): j for j, (i, k) in enumerate(zip(r["i"], r["k"]))}
    for a, g in t.groupby("activo", sort=False):
        p, r = todos[a]
        n = len(p.fechas)
        horas = {int(k): j for j, k in enumerate(dict.fromkeys(r["k"].tolist()))}
        g = g.loc[g.k.isin(horas)]
        donde = g.k.map(horas).to_numpy(int) * n + g.i.to_numpy(int)
        ok = np.isfinite(r["z"][donde]).all(axis=1) & np.isfinite(r["zn"][donde]).all(axis=1) & (r["fin"][donde] < n)
        g, donde = g.loc[ok], donde[ok]
        ts.append(g.assign(s=r["s"][donde], fin=p.fechas[r["fin"][donde]]))
        zs.append(r["z"][donde])
        zns.append(r["zn"][donde])
        j = np.array([spy.get(x, -1) for x in zip(g.fecha, g.k)], int)
        m = np.zeros_like(zs[-1])
        if spy and a != "SPY":
            m[j >= 0] = np.nan_to_num(todos["SPY"][1]["z"][j[j >= 0]])
        spys.append(m)
    x = pd.concat(ts, ignore_index=True)
    orden = np.lexsort((x.activo, x.k, x.fecha))
    x = x.iloc[orden].reset_index(drop=True)
    return {"t": x, "dia": sesiones.searchsorted(x.fecha), "fin": sesiones.searchsorted(x.fin), "sesiones": sesiones,
            **{n: np.concatenate(v)[orden] for n, v in (("z", zs), ("zn", zns), ("spy", spys))}}


def cortar(d: dict, m: np.ndarray) -> dict:
    """La misma tabla con solo las filas `m`."""
    return {k: (v.loc[m].reset_index(drop=True) if k == "t" else v if k == "sesiones" else v[m]) for k, v in d.items()}


# ---------------------------------------------------------------- vocabulario de dibujos
def vocabulario(z: np.ndarray, semilla: int, muestra: int = 100_000) -> np.ndarray:
    """`DIBUJOS` formas típicas (k-medias). Se aprende con cada gráfico y su espejo, para no meter rumbo de contrabando.
    Se ordenan por dónde terminan, de la que más baja a la que más sube."""
    from sklearn.cluster import KMeans
    rng = np.random.default_rng(semilla)
    x = z[np.sort(rng.choice(len(z), min(muestra, len(z)), replace=False))]
    x = np.clip(np.concatenate([x, -x]), -TOPE, TOPE)
    c = KMeans(DIBUJOS, n_init=4, random_state=semilla).fit(x).cluster_centers_
    return c[np.argsort(c[:, -1])].astype(np.float32)


def cual(z: np.ndarray, voc: np.ndarray) -> np.ndarray:
    """El dibujo del vocabulario más cercano a cada recorrido."""
    return ((voc**2).sum(axis=1) - 2 * z @ voc.T).argmin(axis=1)


def nombre(d: np.ndarray) -> str:
    """Nombre corto de un dibujo, en palabras."""
    fin, alto, bajo = float(d[-1]), float(max(d.max(), 0)), float(min(d.min(), 0))
    if max(alto, -bajo) < 0.35:
        return "casi quieto"
    if alto - max(fin, 0) > 0.35 and alto > -bajo:
        return "sube y devuelve"
    if min(fin, 0) - bajo > 0.35 and -bajo > alto:
        return "baja y se recupera"
    fuerza = " fuerte" if abs(fin) > 1.3 else " poco" if abs(fin) < 0.5 else ""
    mitad = float(d[len(d) // 2]) / fin if abs(fin) > 1e-6 else 0.5
    cuando = " temprano" if mitad > 0.8 else " tarde" if mitad < 0.3 else ""
    return ("sube" if fin > 0 else "baja") + fuerza + cuando


def parecido(z: np.ndarray, dibujo: np.ndarray) -> np.ndarray:
    """Porcentaje (0 a 1) de velas en las que el recorrido real quedó cerca del dibujo."""
    return (np.abs(z - dibujo) <= CERCA).mean(axis=1)


# ---------------------------------------------------------------- expertos
def _suave(cuenta: np.ndarray, base: np.ndarray, peso: float) -> np.ndarray:
    return (cuenta + peso * base) / (cuenta.sum(axis=1, keepdims=True) + peso)


def frecuencias(t: pd.DataFrame, y: np.ndarray) -> dict:
    """Con qué frecuencia salió cada dibujo, por hora y activo (suavizada con la del conjunto)."""
    uno = np.eye(DIBUJOS)
    out = {}
    for k, i in t.groupby("k").indices.items():
        todos = (np.bincount(y[i], minlength=DIBUJOS) + 1.0) / (len(i) + DIBUJOS)
        out["", int(k)] = todos
        for a, j in t.iloc[i].groupby("activo").indices.items():
            out[a, int(k)] = _suave(uno[y[i[j]]].sum(axis=0)[None], todos, SUAVE)[0]
    return out


def leer_frecuencias(f: dict, t: pd.DataFrame) -> np.ndarray:
    out = np.empty((len(t), DIBUJOS), np.float32)
    for (a, k), i in t.groupby(["activo", "k"]).indices.items():
        out[i] = f.get((a, int(k)), f["", int(k)])
    return out


def red(x: np.ndarray, y: np.ndarray, ocultas: tuple, semilla: int, vueltas: int = 6) -> dict:
    """Red pequeña que reparte probabilidad entre los dibujos. Se guarda como listas de números, sin bibliotecas."""
    from sklearn.neural_network import MLPClassifier
    mu, sd = x.mean(axis=0), np.maximum(x.std(axis=0), 1e-3)
    m = MLPClassifier(ocultas, activation="tanh", alpha=20.0, batch_size=2048, learning_rate_init=1e-3, random_state=semilla)
    rng = np.random.default_rng(semilla)
    w = ((x - mu) / sd).astype(np.float32)
    for _ in range(vueltas):
        orden = rng.permutation(len(w))
        for i in np.array_split(orden, max(1, round(len(w) / 100_000))):
            m.partial_fit(w[i], y[i], classes=np.arange(DIBUJOS))
    return {"mu": mu, "sd": sd, "w": m.coefs_, "b": m.intercepts_}


def _blando(x: np.ndarray) -> np.ndarray:
    x = np.exp(x - x.max(axis=1, keepdims=True))
    return x / x.sum(axis=1, keepdims=True)


def leer_red(m: dict, x: np.ndarray) -> np.ndarray:
    a = (x - np.asarray(m["mu"])) / np.asarray(m["sd"])
    for j, (w, b) in enumerate(zip(m["w"], m["b"], strict=True)):
        a = a @ np.asarray(w) + np.asarray(b)
        if j < len(m["w"]) - 1:
            a = np.tanh(a)
    return _blando(a).astype(np.float32)


def biblioteca(t: pd.DataFrame, y: np.ndarray, semilla: int) -> dict:
    """Gráficos pasados para comparar, por hora, con el dibujo que vino después."""
    rng = np.random.default_rng(semilla)
    out = {}
    for k, i in t.groupby("k").indices.items():
        if len(i) > BIBLIOTECA:
            i = np.sort(rng.choice(i, BIBLIOTECA, replace=False))
        out[int(k)] = (t[FORMA_PASADA].to_numpy(np.float32)[i], y[i])
    return out


def parecidos(bib: dict, t: pd.DataFrame, base: np.ndarray, lote: int = 1000) -> np.ndarray:
    """Qué dibujo siguió a los `VECINOS` gráficos pasados más parecidos, frenado hacia la frecuencia de siempre."""
    out = np.array(base, np.float32)
    x, uno = t[FORMA_PASADA].to_numpy(np.float32), np.eye(DIBUJOS, dtype=np.float32)
    for k, i in t.groupby("k").indices.items():
        z, y = bib[int(k)]
        q, n = (z**2).sum(axis=1), min(VECINOS, len(z))
        todos = uno[y].mean(axis=0)
        for a in range(0, len(i), lote):
            j = i[a:a + lote]
            v = np.argpartition(q - 2 * (x[j] @ z.T), n - 1, axis=1)[:, :n]
            cuenta = np.stack([(y[v] == c).sum(axis=1) for c in range(DIBUJOS)], axis=1)
            # Se corrige la base por lo que hicieron los parecidos frente a todos: así no se pierde lo propio del activo.
            p = base[j] * _suave(cuenta, todos, SUAVE) / np.maximum(todos, 1e-6)
            out[j] = p / p.sum(axis=1, keepdims=True)
    return out


def aprender(d: dict, voc: np.ndarray, semilla: int, vueltas: int = 6) -> dict:
    t, y = d["t"], cual(d["z"], voc)
    return {"frecuencia": frecuencias(t, y), "biblioteca": biblioteca(t, y, semilla),
            "riesgo": red(t[AGITACION].to_numpy(np.float32), y, (32,), semilla, vueltas),
            "lineal": red(t[RASGOS].to_numpy(np.float32), y, (), semilla, vueltas),
            "red": red(t[RASGOS].to_numpy(np.float32), y, (32,), semilla, vueltas)}


BASES = ("frecuencia", "riesgo")  # no miran el dibujo
FORMAS = ("lineal", "red", "parecidos", "mezcla")
FRENOS = (0.1, 0.25, 0.5, 0.75, 1.0)  # cuánto se le cree a una red frente a la frecuencia de siempre


def frenar(f: np.ndarray, p: np.ndarray, cuanto: float) -> np.ndarray:
    """Entre la frecuencia (0) y la red (1): una red que exagera se queda a medio camino."""
    return _blando((1 - cuanto) * np.log(np.maximum(f, 1e-6)) + cuanto * np.log(np.maximum(p, 1e-6))).astype(np.float32)


def elegir_frenos(sabe: dict, t: pd.DataFrame, y: np.ndarray, dia: np.ndarray) -> dict[str, float]:
    """El freno de cada red con el que menos se equivocó en unos momentos que no vio al aprender."""
    f = leer_frecuencias(sabe["frecuencia"], t)
    out = {}
    for n in ("riesgo", "lineal", "red"):
        p = leer_red(sabe[n], t[AGITACION if n == "riesgo" else RASGOS].to_numpy(np.float32))
        notas = {c: pd.Series(perdida(frenar(f, p, c), y)).groupby(dia).mean().mean() for c in FRENOS}
        out[n] = min(notas, key=notas.get)
    return out


def prever(sabe: dict, t: pd.DataFrame, frenos: dict[str, float]) -> dict[str, np.ndarray]:
    """Probabilidad de cada dibujo según cada experto (momentos × DIBUJOS)."""
    f = leer_frecuencias(sabe["frecuencia"], t)
    p = {"frecuencia": f}
    for n in ("riesgo", "lineal", "red"):
        p[n] = frenar(f, leer_red(sabe[n], t[AGITACION if n == "riesgo" else RASGOS].to_numpy(np.float32)), frenos[n])
    p["parecidos"] = parecidos(sabe["biblioteca"], t, p["riesgo"])
    p["mezcla"] = (p["lineal"] + p["red"] + p["parecidos"]) / 3
    return p


def perdida(p: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Sorpresa: −log de la probabilidad que se le dio a lo que pasó. Cero si lo daba por seguro."""
    return -np.log(np.maximum(p[np.arange(len(y)), y], 1e-9))


# ---------------------------------------------------------------- aprender de los fallos
class Aprendiz:
    """Corrige a los expertos con cada fallo ya conocido. Perillas: confianza en cada experto (`w`), dibujos que están
    saliendo más de lo dicho (`b`) y, por activo, tamaño (`tam`) y rumbo (`rum`). `olvido`: parte que vuelve a cero
    por sesión, para que un mal día no pese para siempre."""

    def __init__(self, voc: np.ndarray, expertos: tuple[str, ...], elegido: str, paso: float, olvido: float):
        self.expertos, self.paso, self.olvido = expertos, paso, olvido
        self.w = np.array([float(e == elegido) for e in expertos])
        self.b = np.zeros(DIBUJOS)
        tam = np.sqrt((voc**2).mean(axis=1))
        self.f_tam, self.f_rum = tam - tam.mean(), voc.mean(axis=1) - voc.mean()
        self.tam: dict[str, float] = {}
        self.rum: dict[str, float] = {}

    def _entradas(self, ps: dict[str, np.ndarray]) -> np.ndarray:
        x = np.stack([np.log(np.maximum(ps[e], 1e-6)) for e in self.expertos])
        return x - x.mean(axis=2, keepdims=True)

    def sin_corregir(self) -> Aprendiz:
        """El mismo, con la confianza en los expertos que ya tenía y sin las correcciones del momento."""
        a = copy.deepcopy(self)
        a.b, a.tam, a.rum = np.zeros(DIBUJOS), {}, {}
        return a

    def opinar(self, ps: dict[str, np.ndarray], activos: np.ndarray) -> np.ndarray:
        a, r = (np.array([m.get(x, 0.0) for x in activos])[:, None] for m in (self.tam, self.rum))
        return _blando(np.tensordot(self.w, self._entradas(ps), 1) + self.b + a * self.f_tam + r * self.f_rum)

    def corregir(self, ps: dict[str, np.ndarray], activos: np.ndarray, y: np.ndarray) -> None:
        """Un paso contra el error de una sesión: vuelve a opinar con lo que sabe hoy y se mueve hacia lo que pasó."""
        e = np.eye(DIBUJOS)[y] - self.opinar(ps, activos)
        g = (self._entradas(ps) * e).sum(axis=2).mean(axis=1)
        self.w = np.maximum(self.w + self.paso * g, 0.0)
        self.b = (1 - self.olvido) * self.b + self.paso * e.mean(axis=0)
        for m, f in ((self.tam, self.f_tam), (self.rum, self.f_rum)):
            v = e @ f
            for x in m:
                m[x] *= 1 - self.olvido
            for x in np.unique(activos):
                m[x] = m.get(x, 0.0) + self.paso * float(v[activos == x].mean())


def recorrer(ap: Aprendiz, d: dict, ps: dict[str, np.ndarray], voc: np.ndarray, corregir: bool = True) -> np.ndarray:
    """Vive la historia sesión a sesión: opina primero, y solo después aprende de lo que ese día terminó de conocerse."""
    out = np.empty((len(d["dia"]), DIBUJOS), np.float32)
    y, act = cual(d["z"], voc), d["t"].activo.to_numpy()
    por_fin = pd.Series(np.arange(len(y))).groupby(d["fin"]).indices
    por_dia = pd.Series(np.arange(len(y))).groupby(d["dia"]).indices
    for s in range(int(d["dia"].min()), int(d["fin"].max()) + 1):
        if s in por_dia:
            i = por_dia[s]
            out[i] = ap.opinar({e: ps[e][i] for e in ap.expertos}, act[i])
        if corregir and s in por_fin:
            i = por_fin[s]
            ap.corregir({e: ps[e][i] for e in ap.expertos}, act[i], y[i])
    return out


# ---------------------------------------------------------------- qué falló
def lazo(d: dict) -> dict[str, float]:
    """Cuánto acompaña cada activo a SPY (en movimientos normales): pendiente de su recorrido sobre el del mercado."""
    num = (d["z"] * d["spy"]).sum(axis=1)
    den = (d["spy"] ** 2).sum(axis=1)
    g = pd.DataFrame({"a": d["t"].activo.to_numpy(), "n": num, "d": den}).groupby("a").sum()
    return (g.n / g.d.where(g.d > 0)).fillna(0.0).to_dict()


def causas(z: np.ndarray, dibujo: np.ndarray, zn: np.ndarray, spy: np.ndarray, lazos: np.ndarray, minimo: float = 0.3) -> tuple[np.ndarray, pd.DataFrame]:
    """¿Qué falló? Repite el examen sabiendo de antemano una sola cosa y mira cuánto baja el error (0 a 1). Gana la que
    más lo baja; si ninguna llega a `minimo`, fue algo propio del activo."""
    def ecm(a, b):
        return ((a - b) ** 2).mean(axis=1)
    e0 = np.maximum(ecm(z, dibujo), 1e-9)
    a = np.clip((z * dibujo).sum(axis=1) / np.maximum((dibujo**2).sum(axis=1), 1e-9), 0, 3)[:, None]
    baja = pd.DataFrame({"noche": 1 - ecm(z - zn, dibujo) / e0, "mercado": 1 - ecm(z - lazos[:, None] * spy, dibujo) / e0,
                         "tamano": 1 - ecm(z, a * dibujo) / e0, "rumbo": 1 - ecm(z, -dibujo) / e0})
    m = baja.to_numpy()
    return np.where(m.max(axis=1) >= minimo, np.array(baja.columns)[m.argmax(axis=1)], "propio"), baja
