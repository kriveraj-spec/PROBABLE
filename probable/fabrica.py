"""Fábrica de hipótesis por lotes (LAB-13 en adelante).

Genera una rejilla grande de reglas, calcula sus carteras diarias netas de costos sobre el panel de
65 mercados de LAB-11 y deja que el contraste conjunto (Reality Check max-t y SPA) controle los
falsos positivos de **todas** las reglas a la vez. Así, "entrenar muchísimas veces" no fabrica
ganadores por azar: cada regla nueva sube la vara de todas.

Primer catálogo: seguimiento de tendencias (Moskowitz, Ooi y Pedersen 2012; Hurst, Ooi y Pedersen
2017). Tres familias de reglas, con varias ventanas, frecuencias de rebalanceo, ponderaciones y
universos."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product

import numpy as np
import pandas as pd

from probable import lab11

VOL_VENTANA = 60
UNIVERSOS = {"todos": None, "acciones": ("industria", "mercado"), "macro": ("divisa", "materia", "bono")}


@dataclass(frozen=True)
class Regla:
    familia: str  # "mom" (signo del rendimiento pasado), "cruce" (media rápida/lenta), "ruptura" (canal)
    parametros: tuple[int, ...]
    rebalanceo: int  # días hábiles entre decisiones
    ponderacion: str  # "vol" (inverso a la volatilidad) o "igual"
    universo: str

    @property
    def nombre(self) -> str:
        p = "-".join(map(str, self.parametros))
        return f"{self.familia}{p}_r{self.rebalanceo}_{self.ponderacion}_{self.universo}"


def catalogo_tendencia() -> list[Regla]:
    familias = [("mom", (L,)) for L in (10, 20, 60, 120, 250)]
    familias += [("cruce", fl) for fl in ((10, 50), (20, 100), (50, 200))]
    familias += [("ruptura", (n,)) for n in (20, 55, 250)]
    return [Regla(f, p, r, w, u) for (f, p), r, w, u in
            product(familias, (1, 5, 20), ("vol", "igual"), UNIVERSOS)]


def catalogo_reversion() -> list[Regla]:
    """LAB-15: reversión de corto plazo. "rev" apuesta contra el signo del rendimiento de L días
    de cada activo; "revx" contra su rendimiento relativo a la mediana del día (transversal)."""
    familias = [(f, (L,)) for f in ("rev", "revx") for L in (1, 5, 20)]
    return [Regla(f, p, r, w, u) for (f, p), r, w, u in
            product(familias, (1, 5, 20), ("vol", "igual"), UNIVERSOS)]


def catalogo_riesgo_bajo() -> list[Regla]:
    """LAB-16: anomalía de bajo riesgo (Frazzini y Pedersen 2014). "bajavol"/"bajabeta" compran el
    tercio de menor volatilidad o beta; las versiones "x" además venden el tercio de mayor."""
    familias = [(f, (L,)) for f in ("bajavol", "bajavolx", "bajabeta", "bajabetax") for L in (60, 250)]
    return [Regla(f, p, r, w, u) for (f, p), r, w, u in
            product(familias, (5, 20), ("vol", "igual"), ("acciones", "todos"))]


CATALOGOS = {"tendencia": catalogo_tendencia, "reversion": catalogo_reversion, "riesgo_bajo": catalogo_riesgo_bajo}


def _tercios(riesgo: pd.DataFrame, largo_corto: bool) -> pd.DataFrame:
    """+1 al tercio de menor riesgo del día; −1 al de mayor si largo_corto. NaN sin dato."""
    rango = riesgo.rank(axis=1, pct=True)
    s = (rango <= 1 / 3).astype(float)
    if largo_corto:
        s = s - (rango > 2 / 3).astype(float)
    return s.where(riesgo.notna())


def precios(r: pd.DataFrame) -> pd.DataFrame:
    """Índice de precio en el calendario unido: un día sin dato del activo no mueve su precio.
    Antes del primer dato del activo queda NaN."""
    p = np.exp(np.log1p(r.fillna(0.0)).cumsum())
    return p.where(r.notna().cummax())


def senal(p: pd.DataFrame, regla: Regla) -> pd.DataFrame:
    """−1, 0 o +1 por activo al cierre de cada día, usando solo precios ≤ t."""
    if regla.familia == "mom":
        (L,) = regla.parametros
        return np.sign(p / p.shift(L) - 1)
    if regla.familia == "cruce":
        f, lento = regla.parametros
        return np.sign(p.rolling(f).mean() - p.rolling(lento).mean())
    if regla.familia == "ruptura":
        (n,) = regla.parametros
        medio = (p.rolling(n).max() + p.rolling(n).min()) / 2
        return np.sign(p - medio)  # por encima del centro del canal: tendencia alcista
    if regla.familia == "rev":
        (L,) = regla.parametros
        return -np.sign(p / p.shift(L) - 1)
    if regla.familia == "revx":
        (L,) = regla.parametros
        ret = p / p.shift(L) - 1
        return -np.sign(ret.sub(ret.median(axis=1), axis=0))
    if regla.familia.startswith(("bajavol", "bajabeta")):
        (L,) = regla.parametros
        r = p.pct_change(fill_method=None)
        if regla.familia.startswith("bajavol"):
            riesgo = r.rolling(L, min_periods=L // 2).std()
        else:
            m = r.mean(axis=1)
            riesgo = r.rolling(L, min_periods=L // 2).cov(m).div(m.rolling(L, min_periods=L // 2).var(), axis=0)
        return _tercios(riesgo, regla.familia.endswith("x"))
    raise ValueError(regla.familia)


def pesos(r: pd.DataFrame, p: pd.DataFrame, clase: dict[str, str], regla: Regla) -> pd.DataFrame:
    cols = [a for a in r.columns if UNIVERSOS[regla.universo] is None or clase[a] in UNIVERSOS[regla.universo]]
    s = senal(p[cols], regla)
    vol = r[cols].rolling(VOL_VENTANA, min_periods=VOL_VENTANA // 2).std()
    base = 1 / vol if regla.ponderacion == "vol" else vol.notna().astype(float)
    w = (s * base).replace([np.inf, -np.inf], np.nan)
    w = w.div(w.abs().sum(axis=1), axis=0)
    return w.iloc[::regla.rebalanceo].dropna(how="all").fillna(0.0)


def cartera(r: pd.DataFrame, p: pd.DataFrame, clase: dict[str, str], costo: dict[str, float],
            regla: Regla, rf: pd.Series | None = None) -> pd.DataFrame:
    return lab11.rendimiento(pesos(r, p, clase, regla), r, costo, regla.rebalanceo, rf)
