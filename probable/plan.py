"""El plan de un gráfico: niveles, líneas, figuras, y si se entrara, dónde entrar, dónde cortar y hasta dónde (LAB-PL1).

Pedido de Rivera (27-dic-2026): que PROBABLE tenga en cuenta lo que muestra una app de análisis. Lo que ya leía (plazos de
mes a 5 minutos en `temporalidades`, MACD, medias, Fibonacci y velas en `estrategias_diarias`) no se repite aquí.

Todo sale de velas diarias ya cerradas. Un giro (máximo o mínimo local) supera a las `Q` velas de cada lado y solo se
conoce `Q` velas después. `leer` mira el gráfico al cierre de una sesión; `planear` saca el plan para la sesión siguiente;
`chances` lanza miles de futuros con los propios días del activo y cuenta cuántos llegan al objetivo antes que al stop.

El plan describe y mide riesgo. No abre operaciones: eso lo decide el consejo con señales que ganaron su voto."""

from __future__ import annotations

import numpy as np
import pandas as pd

Q = 3  # velas a cada lado de un giro
VENTANA = 120  # sesiones que se miran
MINIMO = 210  # sesiones que hacen falta
JUNTOS = 0.5  # giros a menos de medio ATR son el mismo nivel
PLAZO = 10  # sesiones que dura el plan
COLCHON = 0.25  # el stop va un cuarto de ATR más allá del nivel
STOP = (1.0, 3.0)  # el stop queda entre 1 y 3 ATR de la entrada; sin nivel, a 1,5
SIN_NIVEL = 1.5
TP1, TP2 = (1.0, 2.0, 1.5), (1.5, 3.0, 2.5)  # objetivos en riesgos: mínimo, máximo y sin nivel
CAMINOS, BLOQUE, HISTORIA = 2000, 5, 500
LAM = 0.94
VOTOS = ("semana", "día", "estructura", "macd", "figura")


def atr(h: np.ndarray, lo: np.ndarray, c: np.ndarray, n: int = 14) -> np.ndarray:
    ant = np.r_[c[0], c[:-1]]
    tr = np.maximum(h, ant) - np.minimum(lo, ant)
    return pd.Series(tr).rolling(n).mean().to_numpy()


def giros(h: np.ndarray, lo: np.ndarray, q: int = Q) -> tuple[np.ndarray, np.ndarray]:
    """Posiciones de los máximos y mínimos locales. El de la vela i se conoce al cierre de i + q."""
    n = len(h)
    if n < 2 * q + 1:
        return np.array([], int), np.array([], int)
    vh, vl = (np.lib.stride_tricks.sliding_window_view(x, 2 * q + 1) for x in (h, lo))
    alto = (vh[:, q] > vh[:, :q].max(axis=1)) & (vh[:, q] >= vh[:, q + 1:].max(axis=1))
    bajo = (vl[:, q] < vl[:, :q].min(axis=1)) & (vl[:, q] <= vl[:, q + 1:].min(axis=1))
    return np.flatnonzero(alto) + q, np.flatnonzero(bajo) + q


def juntar(precios: np.ndarray, ancho: float) -> list[tuple[float, int]]:
    """(precio, cuántas veces giró ahí), de abajo hacia arriba."""
    out: list[list[float]] = []
    for x in np.sort(precios):
        if out and x - out[-1][-1] <= ancho:
            out[-1].append(float(x))
        else:
            out.append([float(x)])
    return [(float(np.mean(g)), len(g)) for g in out]


def _signo(x: float) -> int:
    return int(x > 0) - int(x < 0)


def preparar(d: pd.DataFrame) -> dict[str, np.ndarray]:
    """Series que solo miran hacia atrás. `d`: open, high, low, close por sesión, en orden, con fechas en el índice."""
    o, h, lo, c = (d[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    s = pd.Series(c)
    m20 = s.rolling(20).mean()
    macd = s.ewm(span=12, adjust=False).mean() - s.ewm(span=26, adjust=False).mean()
    hist = (macd - macd.ewm(span=9, adjust=False).mean()).to_numpy()
    # Semana: la media de 10 semanas con las semanas cerradas y el precio de hoy como la semana en curso.
    sem = pd.DatetimeIndex(pd.to_datetime(d.index)).to_period("W").asi8
    fin = np.flatnonzero(np.r_[sem[1:] != sem[:-1], False])
    previas = np.searchsorted(fin, np.arange(len(c)))  # semanas cerradas antes de hoy
    cw = np.r_[0.0, np.cumsum(c[fin])]
    m10 = np.full(len(c), np.nan)
    hay = previas >= 10
    m10[hay] = (cw[previas[hay]] - cw[previas[hay] - 9] + c[hay]) / 10
    antes = np.full(len(c), np.nan)
    antes[hay] = (cw[previas[hay]] - cw[previas[hay] - 10]) / 10
    ant = np.r_[c[0], c[:-1]]
    r = np.log(c / ant)
    vol = np.sqrt(pd.Series(r**2).ewm(alpha=1 - LAM).mean().to_numpy())
    return {"o": o, "h": h, "l": lo, "c": c, "atr": atr(h, lo, c), "m20": m20.to_numpy(), "m20_5": m20.shift(5).to_numpy(),
            "m50": s.rolling(50).mean().to_numpy(), "m200": s.rolling(200).mean().to_numpy(), "hist": hist, "m10s": m10,
            "m10s_antes": antes, "vol": vol, "giros": giros(h, lo), "dias": np.log(np.stack([o, h, lo, c], axis=1) / ant[:, None])}


def _linea(i: np.ndarray, y: np.ndarray, t: int) -> tuple[float, float]:
    """(valor hoy, pendiente por sesión) de la recta por los dos últimos giros."""
    b = (y[i[-1]] - y[i[-2]]) / (i[-1] - i[-2])
    return float(y[i[-1]] + b * (t - i[-1])), float(b)


def leer(p: dict[str, np.ndarray], t: int) -> dict | None:
    """Qué se ve al cierre de la sesión t, sin nada posterior."""
    if t < MINIMO - 1 or not p["atr"][t] > 0 or not np.isfinite(p["m10s_antes"][t]):
        return None
    h, lo, c, a = p["h"], p["l"], p["c"][t], p["atr"][t]
    ih, il = ((g[(g <= t - Q) & (g > t - VENTANA)]) for g in p["giros"])
    ns = juntar(np.r_[h[ih], lo[il]], JUNTOS * a)
    abajo = [x for x in ns if x[0] < c - COLCHON * a][::-1]
    arriba = [x for x in ns if x[0] > c + COLCHON * a]
    desde = t - VENTANA + 1
    tope, piso = float(h[desde:t + 1].max()), float(lo[desde:t + 1].min())
    figura, nombre = 0, ""
    linea_sop = linea_res = None
    estructura = 0
    if len(ih) >= 2 and len(il) >= 2:
        hh, ll = h[ih], lo[il]
        estructura = 1 if hh[-1] > hh[-2] and ll[-1] > ll[-2] else -1 if hh[-1] < hh[-2] and ll[-1] < ll[-2] else 0
        if ll[-1] > ll[-2]:
            linea_sop = _linea(il, lo, t)[0]
        if hh[-1] < hh[-2]:
            linea_res = _linea(ih, h, t)[0]
        if linea_sop and linea_res:
            nombre = "triángulo (se está cerrando)"
        if linea_sop and c < linea_sop - COLCHON * a:
            figura, nombre = -1, "rompió hacia abajo su línea de mínimos"
        elif linea_res and c > linea_res + COLCHON * a:
            figura, nombre = 1, "rompió hacia arriba su línea de máximos"
        if abs(hh[-1] - hh[-2]) < JUNTOS * a and c < lo[ih[-2]:ih[-1] + 1].min():
            figura, nombre = -1, "doble techo"
        elif abs(ll[-1] - ll[-2]) < JUNTOS * a and c > h[il[-2]:il[-1] + 1].max():
            figura, nombre = 1, "doble suelo"
        if len(ih) >= 3 and hh[-2] > max(hh[-1], hh[-3]) and abs(hh[-1] - hh[-3]) < a and c < lo[ih[-3]:ih[-1] + 1].min():
            figura, nombre = -1, "hombro-cabeza-hombro"
        elif len(il) >= 3 and ll[-2] < min(ll[-1], ll[-3]) and abs(ll[-1] - ll[-3]) < a and c > h[il[-3]:il[-1] + 1].max():
            figura, nombre = 1, "hombro-cabeza-hombro invertido"
    hist, k = p["hist"], 1
    while k < 30 and t - k > 0 and _signo(hist[t - k + 1] - hist[t - k]) == _signo(hist[t] - hist[t - 1]):
        k += 1
    votos = {"semana": _signo(c - p["m10s"][t]) if _signo(c - p["m10s"][t]) == _signo(p["m10s"][t] - p["m10s_antes"][t]) else 0,
             "día": _signo(c - p["m20"][t]) if _signo(c - p["m20"][t]) == _signo(p["m20"][t] - p["m20_5"][t]) else 0,
             "estructura": estructura, "macd": _signo(hist[t]), "figura": figura}
    return {"cierre": float(c), "atr": float(a), "soportes": abajo, "resistencias": arriba, "maximo": tope, "minimo": piso,
            "linea_soporte": linea_sop, "linea_resistencia": linea_res, "figura": nombre, "votos": votos,
            "sesgo": _signo(sum(votos.values())), "macd_seguidas": (k - 1) * _signo(hist[t] - hist[t - 1]),
            "medias": {n: float(p[f"m{n}"][t]) for n in (20, 50, 200)}}


def planear(v: dict, lado: int | None = None) -> dict | None:
    """Si se entrara hacia `lado` (por defecto, el del sesgo): entrada, stop, dos objetivos y beneficio/riesgo. La entrada de
    referencia es el cierre; de verdad se entraría en la apertura siguiente."""
    lado = v["sesgo"] if lado is None else lado
    if not lado:
        return None
    c, a = v["cierre"], v["atr"]
    contra, favor = (v["soportes"], v["resistencias"]) if lado > 0 else (v["resistencias"], v["soportes"])
    riesgo = float(np.clip(lado * (c - contra[0][0]) + COLCHON * a, STOP[0] * a, STOP[1] * a)) if contra else SIN_NIVEL * a
    lejos = [lado * (x - c) for x, _ in favor]
    lejos += [x for x in (lado * ((v["maximo"] if lado > 0 else v["minimo"]) - c),) if x > 0 and x not in lejos]

    def meta(regla: tuple[float, float, float], desde: float) -> float:
        x = [z for z in sorted(lejos) if z >= max(regla[0] * riesgo, desde)]
        return min(x[0], regla[1] * riesgo) if x else max(regla[2] * riesgo, desde)
    m1 = meta(TP1, 0.0)
    m2 = meta(TP2, m1 + JUNTOS * a)
    if c - max(riesgo, m2) <= 0:
        return None
    return {"lado": lado, "entrada": c, "stop": c - lado * riesgo, "objetivo1": c + lado * m1, "objetivo2": c + lado * m2,
            "riesgo_pct": 100 * riesgo / c, "beneficio_riesgo": m1 / riesgo, "beneficio_riesgo2": m2 / riesgo, "sesiones": PLAZO}


def seguir(pl: dict, dias: np.ndarray) -> dict | None:
    """Qué pasó con el plan en las sesiones siguientes (`dias`: filas open, high, low, close). Entra en la primera apertura; si ya
    abrió más allá del stop o del objetivo, no entra. Mitad sale en cada objetivo; lo que quede, en el stop o al cierre
    del plazo. Si en un día caben los dos, cuenta el stop. `r` en riesgos y `pct` en fracción, sin costos."""
    d, stop, t1, t2 = pl["lado"], pl["stop"], pl["objetivo1"], pl["objetivo2"]
    o = float(dias[0, 0])
    if d * (o - stop) <= 0 or d * (t1 - o) <= 0:
        return None
    queda, gana, fin = 1.0, 0.0, "tiempo"
    toco1 = False
    for ab, h, lo, _ in dias:
        peor, mejor = (lo, h) if d > 0 else (h, lo)
        if d * (stop - peor) >= 0:
            sale = ab if d * (stop - ab) > 0 else stop
            gana += queda * d * (sale - o)
            queda, fin = 0.0, "objetivo" if toco1 else "stop"
            break
        if not toco1 and d * (mejor - t1) >= 0:
            toco1, fin = True, "objetivo"
            gana += 0.5 * d * (t1 - o)
            queda = 0.5
        if toco1 and d * (mejor - t2) >= 0:
            gana += queda * d * (t2 - o)
            queda = 0.0
            break
    gana += queda * d * (float(dias[-1, 3]) - o)
    return {"fin": fin, "pct": gana / o, "r": gana / abs(pl["entrada"] - stop)}


def chances(p: dict[str, np.ndarray], t: int, pl: dict, semilla: int = 0, caminos: int = CAMINOS,
            al_cierre: bool = False) -> dict[str, float] | None:
    """Con bloques de días pasados del activo, a la volatilidad de hoy y sin tendencia: qué parte de los futuros toca primero el
    objetivo 1, el stop o ninguno en el plazo. Un plan se compra en la apertura siguiente y no entra si ya abre pasado un nivel;
    con `al_cierre` se cuenta desde el cierre, con todos los futuros."""
    ini = max(30, t - HISTORIA + 1)
    x = p["dias"][ini:t + 1]
    if len(x) < 150:
        return None
    x = x / p["vol"][ini - 1:t, None]
    x = x - x[:, 3].mean()  # sin tendencia: no supone que lo que subió seguirá subiendo
    x = x * p["vol"][t]
    rng = np.random.default_rng(semilla)
    k = -(-PLAZO // BLOQUE)
    j = (rng.integers(0, len(x) - BLOQUE + 1, (caminos, k))[:, :, None] + np.arange(BLOQUE)).reshape(caminos, -1)[:, :PLAZO]
    z = x[j]
    antes = np.cumsum(z[:, :, 3], axis=1) - z[:, :, 3]
    h, lo = antes + z[:, :, 1], antes + z[:, :, 2]
    c, d = pl["entrada"], pl["lado"]
    s, m = abs(np.log(pl["stop"] / c)), abs(np.log(pl["objetivo1"] / c))
    ab = antes[:, 0] + z[:, 0, 0]
    entra = np.full(len(ab), True) if al_cierre else (d * ab > -s) & (d * ab < m)
    mal, bien = (lo <= -s, h >= m) if d > 0 else (h >= s, lo <= -m)
    im = np.where(mal.any(axis=1), mal.argmax(axis=1), PLAZO)
    ib = np.where(bien.any(axis=1), bien.argmax(axis=1), PLAZO)
    n = max(int(entra.sum()), 1)
    ob, st = float((entra & (ib < im)).sum() / n), float((entra & (im <= ib) & (im < PLAZO)).sum() / n)
    return {"objetivo": ob, "stop": st, "ninguno": 1 - ob - st}


def mirar(d: pd.DataFrame) -> dict | None:
    """Todo para un activo al último cierre de `d`: lectura, plan del sesgo y sus probabilidades."""
    if len(d) < MINIMO:
        return None
    p = preparar(d)
    v = leer(p, len(d) - 1)
    if v is None:
        return None
    pl = planear(v)
    return {**v, "plan": pl, "chances": chances(p, len(d) - 1, pl) if pl else None}


def resumen(d: pd.DataFrame) -> dict:
    """Lo mismo en el formato que guarda el cerebro. `d` son velas diarias ya cerradas. Con `lado` 0 no hay plan y
    `sin_plan` dice por qué. La `base` es lo que daría el azar puro con esas distancias: sin ventaja, se empata."""
    fecha = str(pd.Timestamp(d.index[-1]).date()) if len(d) else ""
    v = mirar(d)
    if v is None:
        return {"fecha": fecha, "lado": 0, "sin_plan": f"hacen falta {MINIMO} sesiones con datos completos"}
    pl, ch = v["plan"], v["chances"]
    r2 = lambda x: None if x is None else round(float(x), 4)
    out = {"fecha": fecha, "cierre": r2(v["cierre"]), "atr": r2(v["atr"]), "lado": 0, "votos": v["votos"], "figura": v["figura"],
           "soportes": [{"precio": r2(x), "toques": n} for x, n in v["soportes"][:4]],
           "resistencias": [{"precio": r2(x), "toques": n} for x, n in v["resistencias"][:4]],
           "maximo": r2(v["maximo"]), "minimo": r2(v["minimo"]), "linea_soporte": r2(v["linea_soporte"]),
           "linea_resistencia": r2(v["linea_resistencia"]), "palabras": contar(v)}
    if not pl:
        return out | {"sin_plan": "las lecturas del gráfico se anulan entre sí y no hay un lado claro"}
    return out | {"lado": pl["lado"], "entrada": r2(pl["entrada"]), "stop": r2(pl["stop"]), "objetivos": [r2(pl["objetivo1"]), r2(pl["objetivo2"])],
                  "riesgo_pct": r2(pl["riesgo_pct"]), "beneficio_riesgo": [r2(pl["beneficio_riesgo"]), r2(pl["beneficio_riesgo2"])],
                  "sesiones": pl["sesiones"], "chances": {k: r2(x) for k, x in ch.items()} if ch else None,
                  "base": r2(1 / (1 + pl["beneficio_riesgo"]))}


def contar(v: dict) -> list[str]:
    """La lectura en palabras, sin mandar a comprar ni a vender."""
    pal = {1: "sube", -1: "baja", 0: "nada claro"}

    def veces(x: tuple[float, int]) -> str:
        return f"{x[0]:,.2f} ({x[1]} {'giro' if x[1] == 1 else 'giros'})"
    out = [f"Sesgo del gráfico: {({1: 'alcista', -1: 'bajista', 0: 'sin sesgo'})[v['sesgo']]}. " + ", ".join(f"{k} {pal[x]}" for k, x in v["votos"].items()) + "."]
    sop, res = (veces(v[k][0]) if v[k] else "no veo" for k in ("soportes", "resistencias"))
    out.append(f"Soporte: {sop}; resistencia: {res}. En {VENTANA} sesiones: máximo {v['maximo']:,.2f}, mínimo {v['minimo']:,.2f}.")
    out.append(f"Figura: {v['figura'] or 'ninguna clara'}.")
    pl, ch = v.get("plan"), v.get("chances")
    if pl:
        out.append(f"Si se {'comprara' if pl['lado'] > 0 else 'vendiera'}: entrada {pl['entrada']:,.2f}, stop {pl['stop']:,.2f}, objetivos {pl['objetivo1']:,.2f} y "
                   f"{pl['objetivo2']:,.2f}. Riesgo {pl['riesgo_pct']:.2f} %, beneficio/riesgo {pl['beneficio_riesgo']:.2f}:1.")
        if ch:
            out.append(f"En {CAMINOS:,} futuros simulados a {PLAZO} sesiones: {100 * ch['objetivo']:.0f} % toca antes el objetivo 1, "
                       f"{100 * ch['stop']:.0f} % el stop y {100 * ch['ninguno']:.0f} % ninguno.")
    return out
