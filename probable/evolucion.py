"""Evolución de estrategias (LAB-70): una población de estrategias que compiten en miles de mundos barajados de
2016–2021, las mejores se cruzan y mutan, y al final decide el grupo de las mejores (no una sola fórmula).

Piezas («genes»), todas con lo sabido al cierre del día t; la posición se toma en la apertura de t+1 y se mantiene
hasta la apertura de t+2:
- gráficos: precio sobre su media (10–200), cruces de medias, canal de Donchian, MACD, RSI 2 y 14, Bollinger;
- impulso propio (5 a 250 sesiones), puestos entre los 79 activos, reversión de 1–5 días;
- calendario: cambio de mes y víspera de la Fed. No hay pieza «siempre comprado»: la nota ya es sobre ella, y con
  esa pieza la evolución se refugiaba en copiarla (nota 0).
Filtros («compuertas»): calma, tendencia limpia (eficiencia de Kaufman), mercado sobre o bajo su media de 200.

Una estrategia = 1 a 4 genes con signo (+ sigue, − al revés), un umbral de votos, una compuerta opcional y solo
largos o ambos lados. Posición = signo de la suma de votos si alcanza el umbral. Nota de cada mundo = retorno neto
diario (igual riesgo por activo, con costos) **sobre «siempre comprado»** en los mismos días y activos (L57: si no,
aprende la deriva). Nota de una generación = percentil 20 de los mundos (robusta). 2022–2024 solo verifica.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from probable import calendario, intradia
from probable import tendencia_movil as tm

CORTE, FIN = "2022-01-01", "2025-01-01"
INICIO = "2016-01-01"
POBLACION = 200
MUNDOS = 40
BLOQUES, BLOQUE = 15, 20
ACTIVOS_POR_MUNDO = 25
MAX_GENES = 4
SALON = 20  # tamaño del grupo de las mejores
MIN_EVALS = 5
CASTIGO_GEN = 0.02e-4  # 0,02 pb por gen: a igualdad, gana la más simple
PCT = 20


@dataclass
class Datos:
    fechas: pd.DatetimeIndex
    activos: list[str]
    genes: np.ndarray  # G × T × A en {−1, 0, 1}
    nombres_genes: list[str]
    compuertas: np.ndarray  # C × T × A en {0, 1}
    nombres_compuertas: list[str]
    ret: np.ndarray  # T × A: apertura t+1 → apertura t+2 (lo que gana la posición decidida en t)
    peso: np.ndarray  # T × A: igual riesgo (sabido en t)
    costo: np.ndarray  # A: ida y vuelta
    filas_ent: np.ndarray = field(default=None)  # filas 2016–2021
    filas_ver: np.ndarray = field(default=None)  # filas 2022–2024


def _signo(x: pd.DataFrame) -> pd.DataFrame:
    return np.sign(x).fillna(0)


def construir(p: dict[str, pd.DataFrame]) -> Datos:
    """Paneles diarios (open/high/low/close, fecha × activo) → genes, compuertas, retornos, pesos."""
    o, h, lo, c = p["open"], p["high"], p["low"], p["close"]
    g: dict[str, pd.DataFrame] = {}
    for n in (10, 20, 50, 100, 200):
        g[f"precio sobre media {n}"] = _signo(c - c.rolling(n, min_periods=n).mean())
    for a, b in ((10, 50), (20, 100), (50, 200)):
        g[f"cruce de medias {a}/{b}"] = _signo(c.rolling(a, min_periods=a).mean() - c.rolling(b, min_periods=b).mean())
    for n in (20, 55):
        arriba = c > h.shift(1).rolling(n, min_periods=n).max()
        abajo = c < lo.shift(1).rolling(n, min_periods=n).min()
        estado = (arriba.astype(float) - abajo.astype(float)).replace(0, np.nan).ffill()
        g[f"canal de Donchian {n}"] = estado.fillna(0)
    ema = lambda x, n: x.ewm(span=n, adjust=False, min_periods=n).mean()
    macd = ema(c, 12) - ema(c, 26)
    g["MACD sobre su señal"] = _signo(macd - ema(macd, 9))
    dif = c.diff()
    for n in (2, 14):
        sube = dif.clip(lower=0).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
        baja = (-dif.clip(upper=0)).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
        rsi = 100 - 100 / (1 + sube / baja.replace(0, np.nan))
        if n == 2:
            g["RSI 2 extremo (compra sobrevendido)"] = (rsi < 10).astype(float) - (rsi > 90).astype(float)
        else:
            g["RSI 14 sobre 50"] = _signo(rsi - 50)
    m20, s20 = c.rolling(20, min_periods=20).mean(), c.rolling(20, min_periods=20).std()
    g["rompe banda de Bollinger"] = (c > m20 + 2 * s20).astype(float) - (c < m20 - 2 * s20).astype(float)
    for n in (5, 20, 60, 120, 250):
        g[f"impulso {n} sesiones"] = _signo(c / c.shift(n) - 1)
    for n in (5, 20, 60):
        rk = (c / c.shift(n) - 1).rank(axis=1, pct=True)
        g[f"puesto entre activos {n}"] = (rk > 0.8).astype(float) - (rk < 0.2).astype(float)
    vol = c.pct_change(fill_method=None).rolling(20, min_periods=15).std()
    for n in (1, 3, 5):
        z = (c / c.shift(n) - 1) / (vol * np.sqrt(n))
        g[f"reversión {n} días"] = -(z > 1).astype(float) + (z < -1).astype(float)
    fechas = c.index
    pos_mes = pd.Series(1, index=fechas).groupby([fechas.year, fechas.month]).cumcount()
    resto = pd.Series(1, index=fechas).groupby([fechas.year, fechas.month]).cumcount(ascending=False)
    cambio = ((resto < 4) | (pos_mes < 3)).astype(float)
    g["cambio de mes"] = pd.DataFrame(np.repeat(cambio.to_numpy(float)[:, None], c.shape[1], 1), index=fechas,
                                      columns=c.columns)
    fomc = set(calendario.FOMC)
    sig = pd.Series(fechas[1:].tolist() + [pd.NaT], index=fechas)
    vispera = pd.Series([bool(pd.notna(s)) and (s + pd.offsets.BDay(1)).date() in fomc for s in sig], index=fechas)
    g["víspera de la Fed"] = pd.DataFrame(np.repeat(vispera.to_numpy(float)[:, None], c.shape[1], 1), index=fechas,
                                          columns=c.columns)

    _s, atr = tm.senales(p, tm.VARIANTES[0])
    cq: dict[str, pd.DataFrame] = {}
    cq["calma (volatilidad bajo lo normal)"] = (atr <= atr.rolling(100, min_periods=60).mean()).astype(float)
    cq["agitado (volatilidad sobre lo normal)"] = (atr > atr.rolling(100, min_periods=60).mean()).astype(float)
    ef = (c - c.shift(20)).abs() / c.diff().abs().rolling(20, min_periods=20).sum()
    cq["tendencia limpia (eficiencia ≥ 0,3)"] = (ef >= 0.3).astype(float)
    spy = c["SPY"] if "SPY" in c else c.mean(axis=1)
    sobre = (spy > spy.rolling(200, min_periods=200).mean()).astype(float)
    cq["mercado sobre su media de 200"] = pd.DataFrame(np.repeat(sobre.to_numpy()[:, None], c.shape[1], 1),
                                                       index=fechas, columns=c.columns)
    cq["mercado bajo su media de 200"] = 1 - cq["mercado sobre su media de 200"]

    ret = (o.shift(-2) / o.shift(-1) - 1)
    peso = (0.01 / vol).clip(upper=3)
    valido = c.notna() & ret.notna() & peso.notna()
    genes = np.stack([v.where(valido, 0).fillna(0).to_numpy(np.float32) for v in g.values()])
    comp = np.stack([v.where(valido, 0).fillna(0).to_numpy(np.float32) for v in cq.values()])
    d = Datos(fechas, list(c.columns), genes, list(g), comp, list(cq),
              ret.where(valido, 0).fillna(0).to_numpy(np.float32), peso.where(valido, 0).fillna(0).to_numpy(np.float32),
              np.array([intradia.costo_ida_vuelta(a) for a in c.columns], np.float32))
    d.filas_ent = np.flatnonzero((fechas >= INICIO) & (fechas < CORTE))
    d.filas_ver = np.flatnonzero((fechas >= CORTE) & (fechas < FIN))
    return d


# ---------- estrategias ----------

def clave(e: dict) -> str:
    return json.dumps([sorted(map(tuple, e["genes"])), e["umbral"], e["compuerta"], e["largos"]])


def nombre(e: dict, d: Datos) -> str:
    partes = [("" if w > 0 else "al revés: ") + d.nombres_genes[i] for i, w in e["genes"]]
    txt = " + ".join(partes)
    if len(e["genes"]) > 1:
        txt += f" (≥ {e['umbral']} votos)"
    if e["compuerta"] is not None:
        txt += f", solo si {d.nombres_compuertas[e['compuerta']]}"
    return txt + (", solo largos" if e["largos"] else "")


def posicion(e: dict, d: Datos) -> np.ndarray:
    v = sum(w * d.genes[i] for i, w in e["genes"])
    pos = np.where(np.abs(v) >= e["umbral"], np.sign(v), 0).astype(np.float32)
    if e["compuerta"] is not None:
        pos *= d.compuertas[e["compuerta"]]
    if e["largos"]:
        pos = np.clip(pos, 0, None)
    return pos


def neto(pos: np.ndarray, d: Datos) -> np.ndarray:
    """T × A: retorno neto con igual riesgo; el costo se paga al cambiar de posición."""
    cambio = np.abs(np.diff(pos, axis=0, prepend=0))
    return d.peso * (pos * d.ret - cambio * d.costo / 2)


def deriva(d: Datos) -> np.ndarray:
    return d.peso * d.ret


def mundos(d: Datos, rng: np.random.Generator, n: int = MUNDOS) -> tuple[np.ndarray, np.ndarray]:
    filas = d.filas_ent
    inicios = rng.integers(0, len(filas) - BLOQUE, size=(n, BLOQUES))
    idx = filas[(inicios[:, :, None] + np.arange(BLOQUE)).reshape(n, -1)]
    mascara = np.zeros((n, len(d.activos)), np.float32)
    for w in range(n):
        mascara[w, rng.choice(len(d.activos), ACTIVOS_POR_MUNDO, replace=False)] = 1
    return idx, mascara


def notas_mundos(x: np.ndarray, idx: np.ndarray, mascara: np.ndarray) -> np.ndarray:
    """Media por mundo de una matriz T × A en sus filas y activos."""
    sub = x[idx]  # W × F × A
    return (sub * mascara[:, None, :]).sum(axis=(1, 2)) / (idx.shape[1] * mascara.sum(axis=1))


def nota(e: dict, d: Datos, idx: np.ndarray, mascara: np.ndarray, base: np.ndarray) -> float:
    sobre = notas_mundos(neto(posicion(e, d), d), idx, mascara) - base
    return float(np.percentile(sobre, PCT) - CASTIGO_GEN * len(e["genes"]))


# ---------- evolución ----------

def al_azar(d: Datos, rng: np.random.Generator) -> dict:
    k = int(rng.integers(1, MAX_GENES + 1))
    genes = [[int(i), int(rng.choice([-1, 1]))] for i in rng.choice(len(d.nombres_genes), k, replace=False)]
    return {"genes": genes, "umbral": int(rng.integers(1, k + 1)),
            "compuerta": int(rng.integers(len(d.nombres_compuertas))) if rng.random() < 0.4 else None,
            "largos": bool(rng.random() < 0.3)}


def _arreglar(e: dict) -> dict:
    vistos, genes = set(), []
    for i, w in e["genes"]:
        if i not in vistos:
            vistos.add(i)
            genes.append([int(i), int(w)])
    e["genes"] = genes[:MAX_GENES] or genes[:1]
    e["umbral"] = int(min(max(e["umbral"], 1), len(e["genes"])))
    return e


def cruzar(a: dict, b: dict, rng: np.random.Generator) -> dict:
    todos = a["genes"] + b["genes"]
    k = int(rng.integers(1, min(MAX_GENES, len(todos)) + 1))
    genes = [list(todos[i]) for i in rng.choice(len(todos), k, replace=False)]
    padre = a if rng.random() < 0.5 else b
    return _arreglar({"genes": genes, "umbral": padre["umbral"], "compuerta": padre["compuerta"],
                      "largos": padre["largos"]})


def mutar(e: dict, d: Datos, rng: np.random.Generator) -> dict:
    e = json.loads(json.dumps(e))
    r = rng.random()
    if r < 0.25 and len(e["genes"]) < MAX_GENES:
        e["genes"].append([int(rng.integers(len(d.nombres_genes))), int(rng.choice([-1, 1]))])
    elif r < 0.4 and len(e["genes"]) > 1:
        e["genes"].pop(int(rng.integers(len(e["genes"]))))
    elif r < 0.6:
        e["genes"][int(rng.integers(len(e["genes"])))][0] = int(rng.integers(len(d.nombres_genes)))
    elif r < 0.7:
        g = e["genes"][int(rng.integers(len(e["genes"])))]
        g[1] = -g[1]
    elif r < 0.8:
        e["umbral"] = int(rng.integers(1, len(e["genes"]) + 1))
    elif r < 0.93:
        e["compuerta"] = None if rng.random() < 0.3 else int(rng.integers(len(d.nombres_compuertas)))
    else:
        e["largos"] = not e["largos"]
    return _arreglar(e)


class Evolucion:
    def __init__(self, semilla: int = 70):
        self.semilla = semilla
        self.generacion = 0
        self.poblacion: list[dict] = []
        self.registro: dict[str, list] = {}  # clave → [suma de notas, evaluaciones, estrategia]
        self.historia: list[dict] = []

    def rng(self) -> np.random.Generator:
        return np.random.default_rng([self.semilla, self.generacion])

    def media(self, k: str) -> float:
        s, n, _ = self.registro[k]
        return s / n

    def salon(self, n: int = SALON) -> list[dict]:
        candidatas = [k for k, (_, m, _) in self.registro.items() if m >= MIN_EVALS]
        if len(candidatas) < n:
            candidatas = sorted(self.registro, key=lambda k: -self.registro[k][1])[: max(n, 1)]
        mejores = sorted(candidatas, key=self.media, reverse=True)[:n]
        return [self.registro[k][2] for k in mejores]

    def paso(self, d: Datos, base_deriva: np.ndarray) -> dict:
        rng = self.rng()
        if not self.poblacion:
            self.poblacion = [al_azar(d, rng) for _ in range(POBLACION)]
        idx, mascara = mundos(d, rng)
        base = notas_mundos(base_deriva, idx, mascara)
        notas = np.array([nota(e, d, idx, mascara, base) for e in self.poblacion])
        for e, x in zip(self.poblacion, notas, strict=True):
            k = clave(e)
            s, n, _ = self.registro.get(k, [0.0, 0, e])
            self.registro[k] = [s + float(x), n + 1, e]
        # elite: las de mejor media acumulada que están en la población (sobreviven y se vuelven a medir)
        medias = np.array([self.media(clave(e)) for e in self.poblacion])
        orden = np.argsort(-medias)
        elite = [self.poblacion[i] for i in orden[: POBLACION // 10]]
        nueva = list(elite)
        while len(nueva) < POBLACION:
            a, b = (self.poblacion[max(rng.choice(POBLACION, 4, replace=False), key=lambda i: notas[i])]
                    for _ in range(2))
            hijo = cruzar(a, b, rng) if rng.random() < 0.7 else json.loads(json.dumps(a))
            if rng.random() < 0.8:
                hijo = mutar(hijo, d, rng)
            if rng.random() < 0.05:
                hijo = al_azar(d, rng)
            nueva.append(hijo)
        self.poblacion = nueva
        fila = {"generacion": self.generacion, "mejor": float(notas.max()), "media": float(notas.mean()),
                "mejor_acumulada": float(medias.max())}
        self.historia.append(fila)
        self.historia = self.historia[-5000:]
        self.generacion += 1
        if len(self.registro) > 20000:  # olvida las peores medidas pocas veces
            malas = sorted(self.registro, key=lambda k: (self.registro[k][1], self.media(k)))[:10000]
            for k in malas:
                del self.registro[k]
        return fila

    def a_dict(self) -> dict:
        return {"semilla": self.semilla, "generacion": self.generacion, "poblacion": self.poblacion,
                "registro": self.registro, "historia": self.historia}

    @classmethod
    def de_dict(cls, x: dict) -> Evolucion:
        e = cls(x["semilla"])
        e.generacion, e.poblacion, e.registro, e.historia = x["generacion"], x["poblacion"], x["registro"], x["historia"]
        return e


def conjunto(estrategias: list[dict], d: Datos) -> np.ndarray:
    """Posición del grupo: promedio de las posiciones (entre −1 y 1)."""
    return np.mean([posicion(e, d) for e in estrategias], axis=0)
