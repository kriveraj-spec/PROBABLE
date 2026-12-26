"""Revisión de Claude del PR 261 (CX04, laboratorio de Codex): rehace con código propio las vueltas A a E, G y H.

    uv run python -m herramientas.revision_cx04 datos

Reglas en investigacion/CX04*.md de esa rama: cuándo pasar de SPY a efectivo mirando si oro (GLD) y bonos (TLT) caen
juntos (A a D) y cuándo cambiar SPY por QQQ (E y G), y
cuánto SPY tener según sus pérdidas recientes (H). Precios de Alpaca (SIP, ajustados) en vez de Stooq. Añade dos lecturas que el informe no trae: los nueve años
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
LADO_QQQ = 3e-4
VUELTA = 2 * np.log1p(-LADO)
TRAMOS = (("2016", "2021"), ("2022", "2024"))


def precios() -> pd.DataFrame:
    from herramientas.labfd1 import barras
    b = barras(["SPY", "GLD", "TLT", "QQQ"], True)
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


def acepta_qqq(spy: np.ndarray, qqq: np.ndarray, i: int) -> bool:
    """Con 63 retornos hasta el cierre i−1: ¿QQQ gana sin sus dos mejores días, paga el cambio y no arriesga mucho más?"""
    s, q = (x[i - 63:i] / x[i - 64:i - 1] - 1 for x in (spy, qqq))
    dif = np.sort(np.log1p(q) - np.log1p(s))[:-2].sum()
    riesgo = [np.sqrt(np.mean(np.minimum(x, 0) ** 2)) for x in (q, s)]
    return bool(dif > -2 * (np.log1p(-LADO) + np.log1p(-LADO_QQQ)) and riesgo[0] <= 1.25 * riesgo[1])


def rota_mensual(c: pd.DataFrame) -> np.ndarray:
    """Vuelta E: 1 en los intervalos con QQQ. Decide en el primer cierre de cada mes y lo mantiene hasta el siguiente."""
    spy, qqq, meses = c.SPY.to_numpy(), c.QQQ.to_numpy(), c.index.to_period("M")
    w, hoy = np.zeros(len(c) - 1, int), 0
    for i in range(len(c) - 1):
        if i >= 64 and meses[i] != meses[i - 1]:
            hoy = int(acepta_qqq(spy, qqq, i))
        w[i] = hoy
    return w


def rota_a_veces(c: pd.DataFrame) -> tuple[np.ndarray, list[range]]:
    """Vuelta G: cinco sesiones en QQQ desde el segundo o el séptimo cierre del mes, si el argumento convence."""
    spy, qqq, meses = c.SPY.to_numpy(), c.QQQ.to_numpy(), c.index.to_period("M")
    w, opciones = np.zeros(len(c) - 1, int), []
    for m in meses.unique():
        k = np.flatnonzero(meses == m)
        if k[0] < 64 or len(k) < 17:
            continue
        ini = next((i for i in (k[1], k[6]) if acepta_qqq(spy, qqq, i)), None)
        if ini is not None:
            w[ini:ini + 5] = 1
            opciones.append(range(k[1], k[-2] - 5 + 1))
    return w, opciones


def cuenta_dos(q: np.ndarray, r: np.ndarray, rq: np.ndarray) -> np.ndarray:
    """Riqueza siempre invertida: 1 = QQQ, 0 = SPY. Cada cambio paga la venta de uno y la compra del otro."""
    lado = np.where(q == 1, np.log1p(-LADO_QQQ), np.log1p(-LADO))
    pasos = np.where(q == 1, np.log1p(rq), np.log1p(r))
    pasos[0] += lado[0]
    pasos[1:] += np.where(np.diff(q) != 0, np.log1p(-LADO) + np.log1p(-LADO_QQQ), 0)
    pasos[-1] += lado[-1]
    return np.exp(np.r_[0, pasos.cumsum()])


def p_calendarios(q: np.ndarray, opciones: list[range], r: np.ndarray, rq: np.ndarray, tope: int = 100_000) -> tuple[float, int]:
    """Vuelta G: ¿cuántos calendarios con los mismos meses y otro día de entrada igualan o superan el resultado?"""
    if not opciones:
        return 1.0, 1
    d = np.r_[0, (np.log1p(rq) - np.log1p(r)).cumsum()]
    sumas = np.zeros(1)
    total = int(np.prod([float(len(o)) for o in opciones]))
    meses = [np.array([d[i + 5] - d[i] for i in o]) for o in opciones]
    hecho = float((q * (np.log1p(rq) - np.log1p(r))).sum())
    if total <= tope:
        for x in meses:
            sumas = (sumas[:, None] + x).ravel()
        return float((sumas >= hecho - 1e-12).mean()), total
    azar = np.random.default_rng(26107)
    sumas = sum(azar.choice(x, tope) for x in meses)
    return float((1 + (sumas >= hecho - 1e-12).sum()) / (tope + 1)), tope


def tamanos(r: np.ndarray) -> np.ndarray:
    """Vuelta H: peso para el retorno t con datos hasta t−2 (NaN mientras no haya 63 pérdidas normalizadas)."""
    w, z = np.full(len(r), np.nan), np.full(len(r), np.nan)
    for t in range(21, len(r)):
        s = np.sqrt(np.mean(r[t - 21:t - 1] ** 2))
        previas = z[:t - 1][~np.isnan(z[:t - 1])][-126:]
        if len(previas) >= 63:
            q = max(0.0, float(np.quantile(previas, 0.9))) * s
            w[t] = max(f for f in (0, 0.25, 0.5, 0.75, 1) if f * q <= 0.01)
        z[t] = -r[t] / s
    return w


def cuenta_con_deriva(w: np.ndarray, r: np.ndarray) -> np.ndarray:
    """Riqueza que vuelve cada cierre al peso objetivo y paga solo lo negociado (la deriva también se corrige)."""
    v, tiene, out = 1.0, 0.0, [1.0]
    for x, ret in zip(w, r, strict=True):
        v *= 1 - LADO * abs(x - tiene)
        g = 1 + x * ret
        v *= g
        tiene = x * (1 + ret) / g
        out.append(v)
    out[-1] *= 1 - LADO * tiene
    return np.array(out)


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
        qqq = t.QQQ.to_numpy()
        rq = qqq[1:] / qqq[:-1] - 1
        fila["QQQ"] = lectura(cuenta_dos(np.ones(len(r), int), r, rq))
        e = rota_mensual(t)
        v = cuenta_dos(e, r, rq)
        giros = np.array([cuenta_dos(np.roll(e, i), r, rq)[-1] for i in range(len(e))])
        fila["E"] = {**lectura(v), "dias_qqq": int(e.sum()), "bloques": int((np.diff(np.r_[0, e]) == 1).sum()),
                     "p_giro": round(float((giros >= v[-1] - 1e-12).mean()), 4)}
        g, opciones = rota_a_veces(t)
        p, n = p_calendarios(g, opciones, r, rq)
        fila["G"] = {**lectura(cuenta_dos(g, r, rq)), "dias_qqq": int(g.sum()), "meses": len(opciones),
                     "p_calendario": round(p, 4), "calendarios": n}
        out[f"{a}-{z}"] = fila
    spy = c.SPY.to_numpy()
    r = spy[1:] / spy[:-1] - 1
    todo = {"SPY": lectura(cuenta(np.ones(len(r)), r))}
    for k, (w1, w2) in largas.items():
        w = np.r_[w1, 1, w2]  # la noche entre los dos tramos se pasa en SPY
        todo[k] = {**lectura(cuenta(w, r)), "dias_fuera": int((w == 0).sum()),
                   "misma_exposicion_fija": lectura(cuenta(np.full(len(r), w.mean()), r))}
    out["2016-2024 seguidos"] = todo
    w, dias = tamanos(r), c.index[1:]
    validos = np.flatnonzero(~np.isnan(w))
    # Como en CX04-H: 63 decisiones para calibrar y una de margen; el juicio no cruza el cambio de año.
    inicio = {"2016": dias[validos[64]], "2022": dias[dias >= "2022-01-01"][1]}
    for a, z in TRAMOS:
        k = (dias >= inicio[a]) & (dias <= f"{z}-12-31")
        out[f"H {a}-{z}"] = {"desde": str(inicio[a].date()), "sesiones": int(k.sum()),
                             "exposicion_pct": round(100 * float(w[k].mean()), 1),
                             "H": lectura(cuenta_con_deriva(w[k], r[k])),
                             "SPY": lectura(cuenta_con_deriva(np.ones(k.sum()), r[k])),
                             "misma_exposicion_fija": lectura(cuenta_con_deriva(np.full(k.sum(), w[k].mean()), r[k]))}
    texto = json.dumps(out, ensure_ascii=False, indent=1)
    (RAIZ / "investigacion" / "revision_cx04.json").write_text(texto + "\n", encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
