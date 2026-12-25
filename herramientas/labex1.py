"""LAB-EX1 · examen final del cerebro entero en miles de caminos. Pre-registro: investigacion/LAB_EX1.md.

Remuestrea meses enteros de 2016–2024 (activos y señales alineados) y en cada camino corre la cuenta completa: base en
SPY con defensa de tendencia y, encima, lo que decide `probable.consejo`, con pesos que aprenden de lo vivido en ese
camino. La compara con solo SPY, con la moneda y con el cerebro sin cada pieza. No prueba que las ventajas existan:
mide qué pasaría si existen, si son lo que el consejo cree o si son cero. Solo simulación; 2025+ sellado.

Uso: uv run python -m herramientas.labex1 datos
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import ndtr

from herramientas.lab39 import costo
from herramientas.lab74 import meses
from herramientas.lab75 import PARES
from probable import consejo as co

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_EX1_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labex1_resumen.json"
OTRAS = RAIZ / "calibraciones" / "examen"
CAPITAL, SEMILLA, CAMINOS, TANDA = 12_000.0, 20261223, 10_000, 1_000
BLOQUE, PREVIO, HORIZONTES = 3, 12, (12, 36)  # meses
FIN = date(2025, 1, 1)
PIEZAS = ("rebalanceo", "rebalanceo_pares", "fed", "empleo", "subastas")
INDICES = ("SPY", "QQQ", "IWM", "DIA")
TRAMOS = {"2016–21": ((2016, 1), (2021, 12)), "2022–24": ((2022, 1), (2024, 12))}
VENTAJAS = ("medida", "encogida", "cero")
FALTA = 0.20
DERIVA_FLOJA = 0.05
IGUALES = dict.fromkeys(PIEZAS, 0.25)
LIBRO_REAL = {"rebalanceo": 0.25, "rebalanceo_pares": 0.50, "fed": 0.50, "empleo": 0.0, "subastas": 0.125}


@dataclass(frozen=True)
class Escenario:
    meses: tuple[tuple[int, int], ...] | None = None  # None: todos
    floja: bool = False
    costos: float = 1.0
    demora: bool = False
    faltan: bool = False


def _anios(*a: int) -> tuple[tuple[int, int], ...]:
    return tuple((y, m) for y in a for m in range(1, 13))


CRISIS = ((2018, 10), (2018, 11), (2018, 12), (2020, 2), (2020, 3), *((2022, m) for m in range(1, 11)))
ESCENARIOS = {
    "general": Escenario(),
    "subida": Escenario(_anios(2017, 2019, 2021, 2023, 2024)),
    "bajada": Escenario(_anios(2018, 2022)),
    "crisis": Escenario(CRISIS),
    "mercado flojo": Escenario(floja=True),
    "costos dobles": Escenario(costos=2.0),
    "demora": Escenario(demora=True),
    "datos faltantes": Escenario(faltan=True),
    "todo mal": Escenario(floja=True, costos=2.0, demora=True, faltan=True),
}


@dataclass
class Historia:
    """Serie diaria por mes. `u[p]`: rendimiento bruto diario por unidad de pata; `primero[p]`: el del primer día de
    cada operación (lo que se pierde al entrar tarde); `n[p]`: operaciones que terminan ese día; `dia[p]`: fracción
    del evento que cae ese día (reparte el ajuste de ventaja)."""
    dias: list[date]
    spy: np.ndarray
    u: dict[str, np.ndarray]
    primero: dict[str, np.ndarray]
    n: dict[str, np.ndarray]
    dia: dict[str, np.ndarray]
    costos: dict[str, float]
    base_pb: dict[str, float]
    mes: np.ndarray = field(init=False)  # índice de mes de cada día
    meses: list[tuple[int, int]] = field(init=False)

    def __post_init__(self) -> None:
        clave = [(d.year, d.month) for d in self.dias]
        self.meses = sorted(set(clave))
        pos = {m: i for i, m in enumerate(self.meses)}
        self.mes = np.array([pos[c] for c in clave])


# ---------------------------------------------------------------- historia
def construir(c: pd.DataFrame, ev: pd.DataFrame, empleo: list[date]) -> Historia:
    """`c`: cierres diarios (índice de fechas); `ev`: eventos de LAB-62 (Fed y subastas)."""
    c = c.loc[[d < FIN for d in c.index]]
    ses, T = list(c.index), len(c)
    pos = {d: i for i, d in enumerate(ses)}
    r = c.pct_change().fillna(0)
    u, primero, n, dia = ({p: np.zeros(T) for p in PIEZAS} for _ in range(4))

    def rebalanceo(pares: list[tuple[str, str]], p: str) -> None:
        for a, b in pares:
            x = c[[a, b]].rename(columns={a: "SPY", b: "TLT"})
            for m in meses(x).itertuples():
                i, j = pos[m.senal], pos[m.mes]
                s = -1.0 if m.mtd > 0 else 1.0  # como `consejo.calificar`
                g = s * (r[a].to_numpy()[i + 1:j + 1] - r[b].to_numpy()[i + 1:j + 1]) / len(pares)
                u[p][i + 1:j + 1] += g
                primero[p][i + 1] += g[0]
                n[p][j] = 1
                dia[p][i + 1:j + 1] = 1 / (j - i)

    rebalanceo([("SPY", "TLT")], "rebalanceo")
    rebalanceo(PARES, "rebalanceo_pares")
    for f in ev.itertuples():
        p = "fed" if f.tipo == "fed" else "subastas"
        j = pos.get(f.salida)
        if j is not None:
            u[p][j] += f.dir * f.r
            n[p][j] += 1
            dia[p][j] = 1
    spy = c.SPY.to_numpy()
    for d in empleo:
        j = pos.get(d)
        # Entra al cierre de j−1; el filtro usa los 50 cierres que terminan en j−2, como el consejo.
        if j is None or j < 51 or not spy[j - 2] > spy[j - 51:j - 1].mean():
            continue
        u["empleo"][j] = r.SPY.iloc[j] - r.TLT.iloc[j]
        n["empleo"][j] = dia["empleo"][j] = 1
    regla = {p["id"]: p.get("regla") or {} for p in co.leer_piezas()}
    costos = {"rebalanceo": costo("SPY") + costo("TLT"),
              "rebalanceo_pares": float(np.mean([costo(a) + costo(b) for a, b in PARES])),
              "fed": float(np.mean([costo(a) for a in INDICES])), "empleo": costo("SPY") + costo("TLT"),
              "subastas": costo("TLT")}
    return Historia(ses, r.SPY.to_numpy(), u, primero, n, dia, costos,
                    {p: regla.get(p, {}).get("base_pb", 0.0) for p in PIEZAS})


def ajuste(h: Historia, ventaja: str, dentro: np.ndarray) -> dict[str, float]:
    """Cuánto sumar a cada operación para que su media neta (sobre el índice) sea la supuesta."""
    w = co.pesos(co.leer_piezas(), [], **co.PRIMERA)
    out = {}
    for p in PIEZAS:
        n = h.n[p][dentro].sum()
        if ventaja == "medida" or not n:
            out[p] = 0.0
            continue
        base = h.base_pb[p] / 1e4
        media = h.u[p][dentro].sum() / n - h.costos[p] - base
        meta = {"encogida": min(media, w[p]["peso"] / 1e4), "cero": -h.costos[p], "al revés": -w[p]["peso"] / 1e4}[ventaja]
        out[p] = meta - media
    return out


# ---------------------------------------------------------------- pesos que aprenden (consejo.pesar, en paralelo)
def tamanos(pieza: dict, n: np.ndarray, media: np.ndarray, error: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(peso, tamaño) de una pieza que pasó su prueba, para muchos caminos a la vez. Igual que `consejo.pesar`."""
    m0, e0 = pieza["evidencia"]["media_pb"], co.error_pb(pieza["evidencia"])
    vive = (n >= 5) & np.isfinite(error) & (error > 0)
    e2 = np.where(vive, np.where(vive, error, 1.0) ** -2.0, 0.0)
    prec = 1 / co.TAU_INICIAL**2 + e0**-2 + e2
    esp = (m0 / e0**2 + np.where(vive, media, 0.0) * e2) / prec
    prob = ndtr(esp * np.sqrt(prec))
    corte = 0.5 ** len(pieza.get("dudas") or [])
    vota = (prob >= co.VOTA_DESDE) & (esp > 0)
    return np.where(vota, esp * corte, 0.0), np.where(vota, co.TAMANO_MAX * corte * (2 * prob - 1), 0.0)


def decidir(g: np.ndarray, k: np.ndarray, ini: int, aprende: bool = True) -> np.ndarray:
    """Tamaño por camino, mes y pieza. `g`: ganancia neta sobre el índice (pb) sumada por mes; `k`: operaciones. Un
    mes decide solo con lo terminado en meses anteriores. Del fin de mes manda la versión que más pesa."""
    piezas = {p["id"]: p for p in co.leer_piezas()}
    activas = [i for i, p in enumerate(PIEZAS) if piezas[p].get("paso") is True]
    N, M, P = g.shape
    s = np.zeros((N, M, P))
    n, s1, s2 = np.zeros((N, P)), np.zeros((N, P)), np.zeros((N, P))
    for t in range(ini, M):
        with np.errstate(divide="ignore", invalid="ignore"):
            med = s1 / n
            err = np.sqrt(np.maximum(s2 - n * med**2, 0) / (n - 1) / n)
        w = np.zeros((N, P))
        for i in activas:
            w[:, i], s[:, t, i] = tamanos(piezas[PIEZAS[i]], n[:, i], med[:, i], err[:, i])
        mandan_pares = w[:, 1] >= w[:, 0]
        s[mandan_pares, t, 0] = 0.0
        s[~mandan_pares, t, 1] = 0.0
        if aprende:
            n, s1, s2 = n + k[:, t], s1 + g[:, t], s2 + g[:, t] ** 2
    return s


# ---------------------------------------------------------------- caminos
def sortear(rng: np.random.Generator, n: int, largo: int, bolsa: np.ndarray, total: int) -> np.ndarray:
    """Meses encadenados: sigue el mes siguiente de la historia y, con probabilidad 1/BLOQUE, salta a otro."""
    dentro = np.zeros(total + 1, bool)
    dentro[bolsa] = True
    out = np.empty((n, largo), int)
    out[:, 0] = rng.choice(bolsa, n)
    for t in range(1, largo):
        sig = out[:, t - 1] + 1
        salta = (rng.random(n) < 1 / BLOQUE) | ~dentro[sig]
        out[:, t] = np.where(salta, rng.choice(bolsa, n), sig)
    return out


def _dias_de(h: Historia, M: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Índice de día de cada camino (−1: relleno al final) y a qué mes del camino pertenece."""
    ini = np.searchsorted(h.mes, np.arange(len(h.meses) + 1))
    largos = (ini[1:] - ini[:-1])[M]
    T = int(largos.sum(1).max())
    D, Q = np.full((len(M), T), -1), np.full((len(M), T), M.shape[1] - 1)
    for i, fila in enumerate(M):
        d = np.concatenate([np.arange(ini[m], ini[m + 1]) for m in fila])
        D[i, :len(d)] = d
        Q[i, :len(d)] = np.repeat(np.arange(M.shape[1]), largos[i])
    return D, Q


def defensa(r: np.ndarray) -> np.ndarray:
    """1, o 0,5 si la media 50 está bajo la 200, con cierres hasta el día anterior (`lab75.pesos_base`)."""
    c = np.cumsum(np.cumprod(1 + r, axis=1), axis=1)
    c = np.concatenate([np.zeros((len(r), 1)), c], axis=1)
    w = np.ones_like(r)
    if r.shape[1] > 200:
        t = np.arange(200, r.shape[1])  # el día t usa los cierres t−200…t−1
        w[:, 200:] = np.where((c[:, t] - c[:, t - 50]) / 50 >= (c[:, t] - c[:, t - 200]) / 200, 1.0, 0.5)
    return w


def simular(h: Historia, M: np.ndarray, previo: int, esc: Escenario, suma: dict[str, float], rng: np.random.Generator,
            otras: dict[str, np.ndarray] | None = None, quiero: tuple[str, ...] | None = None,
            frenos: dict[str, dict[str, np.ndarray]] | None = None, multiplos: tuple[int, ...] = ()) -> dict[str, dict[str, np.ndarray]]:
    """Cada variante en los mismos caminos: riqueza y peor caída a cada horizonte, y operaciones ganadas."""
    N, L = M.shape
    D, Q = _dias_de(h, M)
    hay = D >= 0
    r = np.where(hay, h.spy[D], 0.0)
    if esc.floja:
        r = np.where(hay, r - (np.log1p(h.spy).mean() - np.log1p(DERIVA_FLOJA) / 252), 0.0)
    filas = np.arange(N)[:, None]
    viva = hay & (Q >= previo)
    P = len(PIEZAS)
    U = np.zeros((P, *D.shape))  # bruto diario por unidad
    K, G = np.zeros((N, L, P)), np.zeros((N, L, P))
    plano = (filas * L + Q).ravel()
    for i, p in enumerate(PIEZAS):
        tarde = esc.demora and p in ("fed", "empleo")  # una sesión tarde: el evento ya pasó
        x = np.zeros(len(h.spy)) if tarde else h.u[p] + suma[p] * h.dia[p]
        if esc.demora and not tarde:
            x = np.where(h.primero[p] != 0, 0.0, x)
        k = np.zeros(len(h.spy)) if tarde else h.n[p]
        U[i] = np.where(viva, x[D], 0.0)
        K[:, :, i] = np.bincount(plano, np.where(viva, k[D], 0.0).ravel(), N * L).reshape(N, L)
    if esc.faltan:
        llega = rng.random((N, L, P)) >= FALTA
        K *= llega
        U *= np.moveaxis(llega[filas, Q], -1, 0)
    for i in range(P):
        G[:, :, i] = np.bincount(plano, U[i].ravel(), N * L).reshape(N, L)
    cst = esc.costos * np.array([h.costos[p] for p in PIEZAS])
    base = np.array([h.base_pb[p] for p in PIEZAS]) / 1e4
    neto = G - K * cst
    pb = 1e4 * (neto - K * base)
    aprende, fijo = decidir(pb, K, previo), decidir(pb, K, previo, aprende=False)
    moneda = np.where(rng.random((N, L, P)) < 0.5, -1.0, 1.0)
    ultimo = np.zeros_like(U)  # el costo se cobra el último día del mes en que termina la operación
    fin_mes = np.zeros(D.shape, bool)
    fin_mes[:, :-1] = Q[:, :-1] != Q[:, 1:]
    fin_mes[np.arange(N), hay.sum(1) - 1] = True
    for i in range(P):
        ultimo[i] = np.where(fin_mes & viva, K[:, :, i][filas, Q] * cst[i], 0.0)
    w = np.where(viva, defensa(r), 0.0)
    entero = viva.astype(float)

    def sin(*q: str) -> np.ndarray:
        return aprende * np.array([p not in q for p in PIEZAS], float)

    def fijos(t: dict[str, float]) -> np.ndarray:
        return np.broadcast_to(np.array([t[p] for p in PIEZAS]), K.shape)

    nada = np.zeros_like(K)
    mas = aprende + np.array([0.125 if p == "subastas" else 0.0 for p in PIEZAS])
    variantes: dict[str, tuple] = {
        "cerebro": (w, aprende, None), "solo SPY": (entero, nada, None), "moneda": (w, aprende, moneda),
        "sin señales (solo defensa)": (w, nada, None), "sin defensa": (entero, aprende, None),
        "sin rebalanceo": (w, sin("rebalanceo", "rebalanceo_pares"), None), "sin Fed": (w, sin("fed"), None),
        "sin empleo": (w, sin("empleo"), None), "sin aprender": (w, fijo, None), "con subastas": (w, mas, None),
        "todas por igual (25 %)": (w, fijos(IGUALES), None), "tamaños del libro real": (w, fijos(LIBRO_REAL), None)}
    for k, serie in (otras or {}).items():
        variantes[f"con {k}"] = (w, aprende, None, np.where(viva, serie[D], 0.0))
    for k, marca in (frenos or {}).items():  # LAB-EX2: operaciones que ese freno se habría saltado
        libre = np.stack([np.bincount(plano, np.where(viva, marca[p][D], 0.0).ravel(), N * L).reshape(N, L) == 0 for p in PIEZAS], 2)
        variantes[k] = (w, aprende * libre, None)
    for k in multiplos:  # LAB-EX4: los mismos tamaños, k veces más grandes
        variantes[f"×{k}"], variantes[f"×{k} sin defensa"] = (w, k * aprende, None), (entero, k * aprende, None)
    fuera = {}
    for nombre, (b, s, signo, *extra) in variantes.items():
        if quiero and nombre not in quiero:
            continue
        x = b * r
        if b is w:
            x[:, 1:] -= np.abs(np.diff(w, axis=1)) * np.where(viva[:, :-1], esc.costos * costo("SPY") / 2, 0.0)
        for i in range(P):
            si = s[:, :, i]
            if si.any():
                x += (si if signo is None else si * signo[:, :, i])[filas, Q] * U[i] - si[filas, Q] * ultimo[i]
        if extra:
            x += 0.25 * extra[0]
        v = np.cumprod(1 + x, axis=1)
        caida = np.maximum.accumulate(1 - v / np.maximum(1.0, np.maximum.accumulate(v, axis=1)), axis=1)
        op = (s > 0) & (K > 0)
        gan = (neto if signo is None else G * signo - K * cst) > 0
        res = {"ops": op.sum((1, 2)), "ganadas": (op & gan).sum((1, 2))}
        for hz in sorted({*[z for z in HORIZONTES if previo + z <= L], L - previo}):
            c = np.maximum((hay & (Q < previo + hz)).sum(1) - 1, 0)
            res[f"final_{hz}"], res[f"caida_{hz}"] = v[np.arange(N), c], caida[np.arange(N), c]
        fuera[nombre] = res
    return fuera


# ---------------------------------------------------------------- resumen
def _q(x: np.ndarray, q: float) -> float:
    return float(np.quantile(x, q))


def resumir(v: dict[str, dict[str, np.ndarray]], hz: int) -> dict[str, dict]:
    spy, mon = v["solo SPY"][f"final_{hz}"], v.get("moneda", v["solo SPY"])[f"final_{hz}"]
    out = {}
    for k, x in v.items():
        f = x[f"final_{hz}"]
        ops = x["ops"].sum()
        out[k] = {"mediana_us": CAPITAL * _q(f, 0.5), "p5_us": CAPITAL * _q(f, 0.05), "p95_us": CAPITAL * _q(f, 0.95),
                  "media_us": CAPITAL * float(f.mean()), "caida_mediana_%": 100 * _q(x[f"caida_{hz}"], 0.5),
                  "caida_p95_%": 100 * _q(x[f"caida_{hz}"], 0.95), "pierde_%": 100 * float((f < 1).mean()),
                  "peor_que_spy_%": 100 * float((f < spy).mean()), "gana_a_moneda_%": 100 * float((f > mon).mean()),
                  "dif_mediana_spy_us": CAPITAL * _q(f - spy, 0.5),
                  "acierto_%": 100 * float(x["ganadas"].sum() / ops) if ops else None}
    return out


def _bolsa(h: Historia, quiero: tuple[tuple[int, int], ...] | None) -> np.ndarray:
    todos = [i for i, m in enumerate(h.meses) if (2016, 1) <= m <= (2024, 12)]
    return np.array([i for i in todos if quiero is None or h.meses[i] in set(quiero)])


def correr(h: Historia, esc: Escenario, ventaja: str, caminos: int, semilla: int, otras=None, bolsa=None,
           quiero=None, frenos=None, multiplos=()) -> dict[int, dict]:
    todos = _bolsa(h, None)
    suma = ajuste(h, ventaja, np.isin(h.mes, todos))
    bolsa = _bolsa(h, esc.meses) if bolsa is None else bolsa
    hz = 12 if esc.meses else 36
    partes = []
    for i in range(0, caminos, TANDA):
        n = min(TANDA, caminos - i)
        rng = np.random.default_rng([semilla, i])  # la misma semilla en cada combinación: mismos caminos
        M = np.hstack([sortear(rng, n, PREVIO, todos, len(h.meses)), sortear(rng, n, hz, bolsa, len(h.meses))])
        partes.append(simular(h, M, PREVIO, esc, suma, rng, otras, quiero, frenos, multiplos))
    v = {k: {c: np.concatenate([p[k][c] for p in partes]) for c in partes[0][k]} for k in partes[0]}
    return {z: resumir(v, z) for z in HORIZONTES if z <= hz}


def real(h: Historia, tramo: tuple[tuple[int, int], tuple[int, int]], otras=None, sorteos: int = CAMINOS) -> dict:
    """La historia tal cual, y cuántos repartos de sentido a la suerte igualan lo que sumaron las señales."""
    ids = [i for i, m in enumerate(h.meses) if tramo[0] <= m <= tramo[1]]
    previo = min(PREVIO, ids[0])
    M = np.array([list(range(ids[0] - previo, ids[-1] + 1))])
    cero = dict.fromkeys(PIEZAS, 0.0)
    v = simular(h, M, previo, Escenario(), cero, np.random.default_rng(SEMILLA), otras)
    out = {"variantes": resumir(v, len(ids)), "piezas": {}}
    rng = np.random.default_rng(SEMILLA)
    dentro = np.isin(h.mes, ids)
    for p in PIEZAS:
        n = np.bincount(h.mes[dentro], h.n[p][dentro], len(h.meses))
        g = np.bincount(h.mes[dentro], h.u[p][dentro], len(h.meses))
        g, n = g[n > 0], n[n > 0]
        if not len(n):
            continue
        x = g - n * (h.costos[p] + h.base_pb[p] / 1e4)
        bruto = g - n * h.base_pb[p] / 1e4
        azar = np.where(rng.random((sorteos, len(g))) < 0.5, -1, 1) @ bruto
        out["piezas"][p] = {"n": int(n.sum()), "media_pb": 1e4 * float(x.sum() / n.sum()),
                            "acierto_%": 100 * float((g - n * h.costos[p] > 0).mean()),
                            "p_moneda": float((1 + (azar >= bruto.sum()).sum()) / (1 + sorteos))}
    K = np.stack([np.bincount(h.mes, h.n[p], len(h.meses)) for p in PIEZAS], 1)
    U = np.stack([np.bincount(h.mes, h.u[p], len(h.meses)) for p in PIEZAS], 1)
    cst, base = np.array([h.costos[p] for p in PIEZAS]), np.array([h.base_pb[p] for p in PIEZAS]) / 1e4
    k, u = K[M[0]][None], U[M[0]][None]
    s = decidir(1e4 * (u - k * (cst + base)), k, previo)[0]
    e = (s * (u[0] - k[0] * base))[previo:].ravel()
    e = e[e != 0]
    azar = np.where(rng.random((sorteos, len(e))) < 0.5, -1, 1) @ e
    out["senales_p_moneda"] = float((1 + (azar >= e.sum()).sum()) / (1 + sorteos))
    return out


def veredicto(r: dict) -> dict:
    g, c = r["general"]["encogida"][36], r["costos dobles"]["encogida"][36]
    pruebas = {
        "gana a solo SPY (mediana, general)": g["cerebro"]["dif_mediana_spy_us"] > 0,
        "gana a solo SPY con costos dobles": c["cerebro"]["dif_mediana_spy_us"] > 0,
        "cae menos que solo SPY": g["cerebro"]["caida_mediana_%"] < g["solo SPY"]["caida_mediana_%"],
        "le gana a la moneda en ≥60 % de los caminos": g["cerebro"]["gana_a_moneda_%"] >= 60}
    return {"pruebas": pruebas, "aprueba": all(pruebas.values())}


SIN = {"defensa": ("sin defensa", None), "rebalanceo": ("sin rebalanceo", ("rebalanceo_pares",)),
       "Fed": ("sin Fed", ("fed",)), "empleo": ("sin empleo", ("empleo",)), "aprender": ("sin aprender", None)}


def aportes(r: dict, hist: dict) -> dict:
    out = {}
    for k, (var, piezas) in SIN.items():
        d = {e: r[e]["encogida"][36]["cerebro"]["media_us"] - r[e]["encogida"][36][var]["media_us"]
             for e in ("general", "costos dobles")}
        if piezas:
            real_ok = all(hist[t]["piezas"][p]["media_pb"] > 0 for t in hist for p in piezas)
        else:
            real_ok = all(hist[t]["variantes"]["cerebro"]["media_us"] > hist[t]["variantes"][var]["media_us"] for t in hist)
        out[k] = {"general_us": d["general"], "costos_dobles_us": d["costos dobles"], "positiva_en_los_dos_tramos": real_ok,
                  "aporta": d["general"] > 0 and d["costos dobles"] > 0 and real_ok}
    return out


# ---------------------------------------------------------------- informe
def _tabla(v: dict[str, dict]) -> list[str]:
    t = ["| cuenta | final mediano US$ | 5 % malo | 5 % bueno | caída mediana % | termina perdiendo % | peor que SPY % | gana a la moneda % | acierto % |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k, x in v.items():
        ac = "—" if x["acierto_%"] is None else f"{x['acierto_%']:.0f}"
        t.append(f"| {k} | {x['mediana_us']:,.0f} | {x['p5_us']:,.0f} | {x['p95_us']:,.0f} | {x['caida_mediana_%']:.1f} | "
                 f"{x['pierde_%']:.1f} | {x['peor_que_spy_%']:.0f} | {x['gana_a_moneda_%']:.0f} | {ac} |")
    return t


def informe(s: dict) -> str:
    r, v = s["escenarios"], s["veredicto"]
    L = ["# LAB-EX1 · examen final del cerebro", "",
         (f"Generado por `herramientas/labex1.py` con el plan `investigacion/LAB_EX1.md`. {s['caminos']:,} caminos por combinación, "
         f"{s['total']:,} en total. US$ {CAPITAL:,.0f} ficticios. Retrospectivo: las señales se eligieron con estos mismos años."), "",
         f"**Veredicto: {'APRUEBA' if v['aprueba'] else 'NO APRUEBA'}.**", ""]
    L += [f"- {'sí' if ok else 'no'}: {k}" for k, ok in v["pruebas"].items()]
    L += ["", "## Escenario general, ventaja encogida (el central)", ""]
    for z in HORIZONTES:
        L += [f"**{z} meses**", "", *_tabla(r["general"]["encogida"][z]), ""]
    L += ["## Cerebro contra solo SPY en cada escenario", "",
          "| escenario | ventaja | meses | cerebro US$ | SPY US$ | dif. mediana US$ | caída cerebro / SPY % | pierde cerebro / SPY % | peor que SPY % |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for e, x in r.items():
        for a, y in x.items():
            z = max(y)
            c, q = y[z]["cerebro"], y[z]["solo SPY"]
            L.append(f"| {e} | {a} | {z} | {c['mediana_us']:,.0f} | {q['mediana_us']:,.0f} | {c['dif_mediana_spy_us']:+,.0f} | "
                     f"{c['caida_mediana_%']:.1f} / {q['caida_mediana_%']:.1f} | {c['pierde_%']:.1f} / {q['pierde_%']:.1f} | {c['peor_que_spy_%']:.0f} |")
    L += ["", "## Qué aporta cada pieza (36 meses, ventaja encogida, US$ de media)", "",
          "| pieza | general | costos dobles | positiva en 2016–21 y 2022–24 | aporta |", "|---|---:|---:|---|---|"]
    L += [f"| {k} | {x['general_us']:+,.0f} | {x['costos_dobles_us']:+,.0f} | {'sí' if x['positiva_en_los_dos_tramos'] else 'no'} | "
          f"{'sí' if x['aporta'] else 'no'} |" for k, x in s["aportes"].items()]
    L += ["", "Ojos, footprint y rango de 2 h no votan dirección: aporte cero por construcción.", "", "## La historia real", ""]
    for t, x in s["historia"].items():
        L += [f"**{t}** · lo que sumaron las señales frente a 10.000 repartos de sentido a la suerte: p {x['senales_p_moneda']:.4f}", "",
              "| cuenta | final US$ | caída % | acierto % |", "|---|---:|---:|---:|"]
        L += [f"| {k} | {y['mediana_us']:,.0f} | {y['caida_mediana_%']:.1f} | {'—' if y['acierto_%'] is None else format(y['acierto_%'], '.0f')} |"
              for k, y in x["variantes"].items() if k != "moneda"]
        L += ["", "| señal | operaciones | neto medio (pb, sobre el índice) | acierto % | p contra la moneda |", "|---|---:|---:|---:|---:|"]
        L += [f"| {p} | {y['n']} | {y['media_pb']:+.1f} | {y['acierto_%']:.0f} | {y['p_moneda']:.4f} |" for p, y in x["piezas"].items()]
        L.append("")
    if s["otras"]:
        L += ["## Piezas de otros hilos (25 % del capital encima del cerebro, tal como salieron)", "",
              "| pieza | meses que cubre | dif. media con el cerebro solo, 36 meses US$ | gana al cerebro solo | caída mediana con / sin % |", "|---|---|---:|---|---:|"]
        L += [f"| {k} | {x['desde']} a {x['hasta']} | {x['dif_media_us']:+,.0f} | {'sí' if x['dif_media_us'] > 0 else 'no'} | "
              f"{x['caida_con_%']:.1f} / {x['caida_sin_%']:.1f} |" for k, x in s["otras"].items()]
    return "\n".join(L) + "\n"


def leer_otras(h: Historia, carpeta: Path = OTRAS) -> dict[str, dict]:
    out = {}
    for f in sorted(carpeta.glob("*.json")):
        p = json.loads(f.read_text(encoding="utf-8"))
        serie = np.array([p["diario"].get(d.isoformat(), np.nan) for d in h.dias], float) / 1e4
        cubre = [i for i in _bolsa(h, None) if np.isfinite(serie[h.mes == i]).mean() >= 0.9]
        if len(cubre) >= 12:
            out[p["pieza"]] = {"serie": np.nan_to_num(serie), "bolsa": np.array(cubre)}
    return out


def _mes(h: Historia, i: int) -> str:
    y, m = h.meses[i]
    return f"{y}-{m:02d}"


def examen(h: Historia, caminos: int = CAMINOS, carpeta: Path = OTRAS) -> dict:
    esc = {}
    for e, x in ESCENARIOS.items():
        esc[e] = {a: correr(h, x, a, caminos, SEMILLA) for a in VENTAJAS}
        print(e, {a: round(esc[e][a][max(esc[e][a])]["cerebro"]["dif_mediana_spy_us"]) for a in VENTAJAS}, flush=True)
    hist = {t: real(h, x) for t, x in TRAMOS.items()}
    otras = {}
    for k, x in leer_otras(h, carpeta).items():
        y = correr(h, Escenario(), "encogida", caminos, SEMILLA, {k: x["serie"]}, x["bolsa"],
                   ("cerebro", "solo SPY", f"con {k}"))[36]
        a, b = y[f"con {k}"], y["cerebro"]
        otras[k] = {"desde": _mes(h, x["bolsa"][0]), "hasta": _mes(h, x["bolsa"][-1]),
                    "dif_media_us": a["media_us"] - b["media_us"], "caida_con_%": a["caida_mediana_%"], "caida_sin_%": b["caida_mediana_%"]}
    return {"caminos": caminos, "total": caminos * len(ESCENARIOS) * len(VENTAJAS), "veredicto": veredicto(esc),
            "aportes": aportes(esc, hist), "escenarios": esc, "historia": hist, "otras": otras}


def cargar(d: Path) -> tuple[Historia, pd.DataFrame]:
    from herramientas import lab62, lab65
    from herramientas.lab71 import rendimientos
    from probable import calendario

    c = (1 + rendimientos(lab65.barras(d), ["SPY", "TLT", "IEF", "QQQ", "IWM", "EFA"]).fillna(0)).cumprod()
    return construir(c, lab62.cargar(d), list(calendario.EMPLEO)), c


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    s = examen(cargar(Path(carpeta))[0])
    RESUMEN.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    RESULTADOS.write_text(informe(s), encoding="utf-8")
    print(informe(s))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
