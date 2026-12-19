"""Seguidor de tendencia con salida móvil (LAB-66). Lo que no se había probado: las pruebas de tendencia anteriores
(LAB-8, 13, 14, 65) medían plazos fijos o carteras que se rebalancean. Un seguidor de tendencia de verdad corta rápido
lo que va mal y deja correr lo que va bien: la ganancia está en la forma de salir, no solo en la de entrar.

Reglas (todo con lo sabido al cierre; se opera en la apertura siguiente):
- Entra cuando el cierre rompe el máximo (o mínimo) de las N sesiones anteriores. Con «tres escalas», además el
  precio debe estar del mismo lado de sus medias de 20, 60 y 120 sesiones.
- Sale cuando el cierre cruza el stop móvil: el mejor cierre desde la entrada menos k rangos verdaderos medios
  (ATR de 20 sesiones) para un largo, y al revés para un corto. El stop solo se mueve a favor.
- Placebo: las mismas salidas, pero la entrada se sortea (mismo número de entradas y misma parte de largos).
  Si el seguidor no gana al placebo, la ventaja está en la salida o en la deriva, no en leer la tendencia.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from probable import intradia

RIESGO = 0.002  # cada posición arriesga ~0,2 % del capital por ATR (igual riesgo entre activos)
TOPE_PESO = 3.0


@dataclass(frozen=True)
class Regla:
    canal: int  # sesiones del canal de ruptura
    k: float  # ATR del stop móvil
    escalas: bool  # exige tendencia en 20, 60 y 120 sesiones
    lados: str = "ambos"  # ambos | largos
    filtro: str = ""  # LAB-69: "", eficiencia, r2, calma o combinaciones con «+»

    @property
    def nombre(self) -> str:
        return f"canal {self.canal}, stop {self.k:g} ATR{', 3 escalas' if self.escalas else ''}" + (
            ", solo largos" if self.lados == "largos" else "") + (f", filtro {self.filtro}" if self.filtro else "")


VARIANTES = [Regla(c, k, e) for c in (20, 55) for k in (2.0, 3.0) for e in (False, True)]
# LAB-69: la misma ruptura, pero solo si la tendencia es «limpia» o el mercado está en calma
UMBRAL_EFICIENCIA = 0.3  # Kaufman: desplazamiento neto / camino recorrido en el canal
UMBRAL_R2 = 0.5  # ajuste del logaritmo del precio a una recta en 60 sesiones
VENTANA_R2 = 60
FILTROS = ("eficiencia", "r2", "calma", "eficiencia+calma")
VARIANTES_69 = [Regla(c, 3.0, False, filtro=f) for c in (20, 55) for f in FILTROS]


def filtros(c: pd.DataFrame, atr: pd.DataFrame, r: Regla) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Máscaras (deja largos, deja cortos) de los filtros de LAB-69, con lo sabido al cierre."""
    arriba = pd.DataFrame(True, index=c.index, columns=c.columns)
    abajo = arriba.copy()
    for f in [x for x in r.filtro.split("+") if x]:
        if f == "eficiencia":
            neto = (c - c.shift(r.canal)).abs()
            camino = c.diff().abs().rolling(r.canal, min_periods=r.canal).sum()
            ok = (neto / camino.replace(0, np.nan)) >= UMBRAL_EFICIENCIA
            arriba &= ok
            abajo &= ok
        elif f == "r2":
            lc = np.log(c)
            t = pd.DataFrame(np.arange(len(c), dtype=float)[:, None].repeat(c.shape[1], axis=1), index=c.index,
                             columns=c.columns)
            rho = lc.rolling(VENTANA_R2, min_periods=VENTANA_R2).corr(t)
            arriba &= (rho**2 >= UMBRAL_R2) & (rho > 0)
            abajo &= (rho**2 >= UMBRAL_R2) & (rho < 0)
        elif f == "calma":
            tr_largo = atr.rolling(100, min_periods=60).mean()
            ok = atr <= tr_largo
            arriba &= ok
            abajo &= ok
        else:
            raise ValueError(f"filtro desconocido: {f}")
    return arriba.fillna(False).astype(bool), abajo.fillna(False).astype(bool)


def paneles(barras: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """barras diarias (symbol, timestamp, open, high, low, close) → paneles fecha × activo."""
    b = barras.assign(fecha=pd.to_datetime(barras.timestamp, utc=True).dt.tz_convert(intradia.ZONA).dt.normalize()
                      .dt.tz_localize(None))
    return {c: b.pivot_table(index="fecha", columns="symbol", values=c) for c in ("open", "high", "low", "close")}


def senales(p: dict[str, pd.DataFrame], r: Regla) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(señal al cierre: +1 rompe arriba, −1 rompe abajo, 0 nada; ATR de 20 sesiones al cierre)."""
    _o, h, lo, c = p["open"], p["high"], p["low"], p["close"]
    tr = pd.concat({"a": h - lo, "b": (h - c.shift(1)).abs(), "c": (lo - c.shift(1)).abs()}).groupby(level=1).max()
    tr = tr.reindex(c.index)
    atr = tr.rolling(20, min_periods=15).mean()
    arriba = c > h.shift(1).rolling(r.canal, min_periods=r.canal).max()
    abajo = c < lo.shift(1).rolling(r.canal, min_periods=r.canal).min()
    if r.escalas:
        medias = [c.rolling(n, min_periods=n).mean() for n in (20, 60, 120)]
        arriba &= np.logical_and.reduce([c > m for m in medias])
        abajo &= np.logical_and.reduce([c < m for m in medias])
    if r.filtro:
        fa, fb = filtros(c, atr, r)
        arriba &= fa
        abajo &= fb
    s = arriba.astype(int) - abajo.astype(int)
    if r.lados == "largos":
        s = s.clip(lower=0)
    return s.where(c.notna(), 0), atr


def recorrer(o: np.ndarray, c: np.ndarray, atr: np.ndarray, s: np.ndarray, k: float, costo: float,
             entradas: np.ndarray | None = None) -> tuple[np.ndarray, list[tuple]]:
    """Un activo, día a día. Devuelve el retorno diario de la posición (dirección × movimiento, costo en los días de
    entrada y salida, sin peso) y la lista de operaciones (día de entrada, día de salida, dirección, retorno neto).
    `entradas` (placebo) reemplaza a la señal: dirección sorteada o 0."""
    n = len(c)
    dia = np.zeros(n)
    ops = []
    pos, mejor, stop, ent, i0, previo = 0, 0.0, 0.0, 0.0, -1, np.nan
    pendiente = 0  # orden para la apertura siguiente: +1/−1 entrar, 2 salir
    for t in range(n):
        if not (np.isfinite(o[t]) and np.isfinite(c[t])):
            continue
        if pendiente == 2 and pos != 0:  # salida en la apertura
            dia[t] += pos * (o[t] / previo - 1) - costo / 2
            ops.append((i0, t, pos, pos * (o[t] / ent - 1) - costo))
            pos, pendiente = 0, 0
        elif pendiente in (1, -1) and pos == 0:  # entrada en la apertura
            pos, ent, i0, pendiente = pendiente, o[t], t, 0
            mejor = c[t]
            stop = -np.inf if pos > 0 else np.inf
            dia[t] += pos * (c[t] / o[t] - 1) - costo / 2
        elif pos != 0:
            dia[t] += pos * (c[t] / previo - 1)
        previo = c[t]
        if pos != 0 and np.isfinite(atr[t]):
            mejor = max(mejor, c[t]) if pos > 0 else min(mejor, c[t])
            nuevo = mejor - pos * k * atr[t]
            stop = max(stop, nuevo) if pos > 0 else min(stop, nuevo)
            if (pos > 0 and c[t] < stop) or (pos < 0 and c[t] > stop):
                pendiente = 2
        elif pos == 0:
            senal = entradas[t] if entradas is not None else s[t]
            if senal != 0 and np.isfinite(atr[t]):
                pendiente = int(np.sign(senal))
    return dia, ops


@dataclass
class Resultado:
    diario: pd.Series  # retorno diario neto de la cartera (igual riesgo por posición, promedio entre activos)
    ops: pd.DataFrame  # activo, entrada, salida, i0, i1 (posición de sesión), dir, neto


def cartera(p: dict[str, pd.DataFrame], r: Regla, placebo: np.random.Generator | None = None,
            guia: pd.DataFrame | None = None) -> Resultado:
    """Corre la regla en todos los activos. Con `placebo`, sortea entradas con la misma tasa y la misma parte de
    largos que las operaciones de `guia` (las reales) en cada activo."""
    s, atr = senales(p, r)
    o, c = p["open"], p["close"]
    peso = (RIESGO / (atr / c)).clip(upper=TOPE_PESO).shift(1)  # peso con lo sabido el día anterior
    filas, total = [], pd.DataFrame(0.0, index=c.index, columns=c.columns)
    for a in c.columns:
        ent = None
        if placebo is not None:
            g = guia.loc[guia.activo == a] if guia is not None else guia
            libres = max(int(c[a].notna().sum()) - (int((g.i1 - g.i0).sum()) if len(g) else 0), 1)
            tasa = len(g) / libres if len(g) else 0.0
            largos = float((g.dir > 0).mean()) if len(g) else 0.5
            sorteo = placebo.random(len(c)) < tasa
            ent = np.where(sorteo, np.where(placebo.random(len(c)) < largos, 1, -1), 0)
        dia, ops = recorrer(o[a].to_numpy(float), c[a].to_numpy(float), atr[a].to_numpy(float),
                            s[a].to_numpy(int), r.k, intradia.costo_ida_vuelta(a), ent)
        total[a] = dia * peso[a].fillna(0).to_numpy()
        filas += [(a, c.index[i], c.index[j], i, j, d, x) for i, j, d, x in ops]
    vivos = c.notna().sum(axis=1).replace(0, np.nan)
    return Resultado(total.sum(axis=1) / vivos, pd.DataFrame(filas, columns=["activo", "entrada", "salida", "i0", "i1", "dir", "neto"]))


def comprar_y_mantener(p: dict[str, pd.DataFrame]) -> pd.Series:
    """Referencia: todos los activos siempre comprados, con el mismo peso por riesgo."""
    c = p["close"]
    _, atr = senales(p, VARIANTES[0])
    peso = (RIESGO / (atr / c)).clip(upper=TOPE_PESO).shift(1)
    return (c.pct_change(fill_method=None) * peso).sum(axis=1) / c.notna().sum(axis=1).replace(0, np.nan)


def sharpe(x: pd.Series) -> float:
    x = x.dropna()
    return float(x.mean() / x.std() * np.sqrt(252)) if len(x) > 20 and x.std() > 0 else float("nan")
