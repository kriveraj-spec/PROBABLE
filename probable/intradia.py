"""Pronóstico de rango y riesgo a un par de horas (8 barras de 15 minutos) dentro de la sesión regular.

Escala fijada a priori: s² = σ²_diaria/252 · Σ perfil(franja) sobre las 8 franjas siguientes, donde
σ_diaria es la del cierre anterior (VIX para acciones; volatilidad propia para bonos y oro, como en el
pronóstico diario) y el perfil
es la fracción de la varianza diaria que cae en cada franja de 15 minutos (la apertura y el cierre
se mueven más que el mediodía). Nunca cruza la noche: solo se pronostica si el horizonte acaba
antes del cierre."""

from __future__ import annotations

import heapq
from datetime import timedelta

import numpy as np
import pandas as pd

from probable import pronostico as pn

BARRAS = 8  # 8 × 15 min = 2 horas
VELA = timedelta(minutes=15)
HORIZONTE = BARRAS * VELA
CAIDA = -0.01  # caída de más de 1 % en dos horas
ZONA = "America/New_York"
# Medio spread mediano medido (SIP, 2016–2024, cotizaciones de G01 v2), en fracción del precio.
MEDIO_SPREAD = {"SPY": 0.18e-4, "QQQ": 0.28e-4, "IWM": 0.32e-4, "DIA": 0.30e-4, "XLE": 0.73e-4,
                "XLF": 1.57e-4, "XLK": 0.55e-4, "XLV": 0.48e-4, "TLT": 0.41e-4, "GLD": 0.33e-4}
DESLIZAMIENTO = 1e-4  # margen por ejecución (1 punto básico) además del spread; la comisión de Alpaca es 0


TARIFA_CRIPTO = 0.0025  # comisión de Alpaca por lado en cripto (nivel inicial, tomador)
MEDIO_SPREAD_CRIPTO = 5e-4  # supuesto prudente sin historia de cotizaciones; la ficha usa la cotización en vivo


class MemoriaEscala:
    """Incorpora los errores de cada activo a partir del cierre de su vela objetivo."""

    def __init__(self, z: np.ndarray):
        self.calibracion = z
        self.pendientes = []
        self.vencidos = []
        self.ultimo = None
        self.factor = 1.0

    def registrar(self, inicio: pd.Timestamp, retorno: float, escala: float) -> None:
        if not np.isfinite(retorno) or not np.isfinite(escala) or escala <= 0:
            raise ValueError("Resultado o escala inválidos")
        heapq.heappush(self.pendientes, (inicio + HORIZONTE, retorno / escala))

    def ajuste(self, inicio: pd.Timestamp) -> float:
        if self.ultimo is not None and inicio < self.ultimo:
            raise ValueError("La memoria requiere decisiones en orden cronológico")
        self.ultimo = inicio
        cantidad = len(self.vencidos)
        while self.pendientes and self.pendientes[0][0] <= inicio:
            _, error = heapq.heappop(self.pendientes)
            self.vencidos.append(error)
        if len(self.vencidos) > cantidad:
            self.factor = pn.ajuste_aprendido(self.calibracion, np.asarray(self.vencidos))
        return self.factor


ALFA_RANGO = 0.10  # rango 5–95 %: la pérdida de Winkler castiga con 2/α cada salida


def winkler(lo, hi, r):
    """Pérdida de intervalo (ancho + castigo por quedar fuera); menor es mejor."""
    return (hi - lo) + 2 / ALFA_RANGO * np.maximum(lo - r, 0) + 2 / ALFA_RANGO * np.maximum(r - hi, 0)


def pesos_mezcla(fechas, perdida_base, perdida_memoria) -> tuple[dict, float]:
    """Peso de la memoria por sesión, aprendido con las sesiones anteriores (PR 106, revisado por Claude).

    Cada sesión vota una vez con su Winkler medio de la escala fija frente a la escala con memoria.
    El peso de una sesión se fija antes de su primera vela; arranca en 0,5 y queda entre 0,005 y 0,995.
    Devuelve el peso usado en cada sesión y el que tocaría a la sesión siguiente.
    Réplica en 16 activos (2018–21 y 2022–24): la mezcla mejora a la escala fija en 30 de 32 casos y a la
    memoria sola en 30 de 32 (coordinacion/Respuesta_Claude_04.md)."""
    tabla = pd.DataFrame({"fecha": list(fechas), "base": list(perdida_base), "memoria": list(perdida_memoria)})
    pesos, peso = {}, 0.5
    for fecha, base, memoria in tabla.groupby("fecha")[["base", "memoria"]].mean().itertuples():
        pesos[fecha] = peso
        if base != memoria:
            razon = np.exp((base - memoria) / (base + memoria))
            posterior = peso * razon / (1 - peso + peso * razon)
            peso = 0.99 * posterior + 0.005
    return pesos, peso


def costo_ida_vuelta(activo: str) -> float:
    """Costo de entrar y salir: cruzar dos veces el medio spread más el margen de deslizamiento en cada lado
    (y la comisión en cripto)."""
    if "/" in activo:
        return 2 * (MEDIO_SPREAD_CRIPTO + DESLIZAMIENTO + TARIFA_CRIPTO)
    return 2 * (MEDIO_SPREAD.get(activo, 2e-4) + DESLIZAMIENTO)


def decidir(ventaja: float, activo: str) -> tuple[bool, str]:
    """Solo 'entrar' si la ganancia esperada supera el costo de ida y vuelta."""
    c = costo_ida_vuelta(activo)
    if ventaja > c:
        return True, f"la ventaja esperada ({1e4 * ventaja:.1f} pb) supera el costo ({1e4 * c:.1f} pb)"
    return False, f"la ventaja esperada ({1e4 * ventaja:.1f} pb) no cubre el costo ({1e4 * c:.1f} pb)"


def sesion(barras: pd.DataFrame, cripto: bool = False) -> pd.DataFrame:
    """Barras con columnas fecha, franja, inicio y close. Acciones: sesión regular 9:30–16:00 ET (franjas 0..25).
    Cripto (opera siempre): día UTC completo (franjas 0..95); el horizonte no cruza la medianoche UTC."""
    d = barras.copy()
    if cripto:
        t = pd.to_datetime(d["timestamp"], utc=True)
        minutos = t.dt.hour * 60 + t.dt.minute
        d = d.assign(fecha=t.dt.normalize().dt.tz_localize(None), franja=minutos // 15, inicio=t)
        return d.loc[minutos % 15 == 0, ["fecha", "franja", "inicio", "close"]]
    t = pd.to_datetime(d["timestamp"], utc=True).dt.tz_convert(ZONA)
    minutos = t.dt.hour * 60 + t.dt.minute - (9 * 60 + 30)
    d = d.assign(fecha=t.dt.normalize().dt.tz_localize(None), franja=minutos // 15, inicio=t)
    return d.loc[(minutos >= 0) & (minutos < 390) & (minutos % 15 == 0), ["fecha", "franja", "inicio", "close"]]


def perfil(s: pd.DataFrame) -> pd.Series:
    """Fracción de la varianza intradía por franja (suma 1), con rendimientos dentro de cada día."""
    r = s.sort_values("inicio").groupby("fecha")["close"].pct_change()
    v = (r**2).groupby(s["franja"]).mean()
    # En la apertura no hay retorno previo de la misma sesión.
    if 0 in v.index:
        v.loc[0] = 0.0
    return v / v.sum()


def partes_dos_horas(prf: pd.Series) -> pd.Series:
    """Suma las ocho franjas posteriores. Admite perfiles antiguos con NaN en apertura."""
    perfil_ordenado = prf.reindex(range(int(prf.index.max()) + 1))
    return perfil_ordenado.rolling(BARRAS).sum().shift(-BARRAS)



def sigma_diaria(activo: str, cierres_diarios: pd.Series, vix: pd.Series, vol_propia: set[str]) -> pd.Series:
    """Volatilidad anual (fracción) conocida al cierre de cada día: el VIX para acciones, la propia para bonos y oro."""
    return (pn.vol_propia(cierres_diarios) if activo in vol_propia else vix) / 100


def rv_sesion(s: pd.DataFrame) -> pd.Series:
    """Suma acumulada de rendimientos² de 15 minutos dentro de la sesión hasta cada vela cerrada (0 en la apertura)."""
    s = s.sort_values("inicio")
    r2 = np.log(s["close"]).groupby(s["fecha"]).diff() ** 2
    return r2.fillna(0.0).groupby(s["fecha"]).cumsum()


def peso_sesion(prf: pd.Series) -> pd.Series:
    """λ(f): fracción del perfil horario ya transcurrida al cierre de la vela f (LAB-38)."""
    return prf.reindex(range(int(prf.index.max()) + 1)).fillna(0.0).cumsum().clip(0, 1)


def sigma_en_curso(sigma_previa, rv, lam):
    """LAB-38 (adoptado): la varianza diaria mezcla la del cierre previo con la que lleva la sesión,
    (1 − λ)·σ_prev² + λ·252·RV/λ. Con λ = 0 (apertura) es σ_prev."""
    sigma_previa, rv, lam = np.asarray(sigma_previa, float), np.asarray(rv, float), np.asarray(lam, float)
    hoy = np.where(lam > 0, 252 * rv / np.where(lam > 0, lam, 1.0), 0.0)
    return np.sqrt((1 - lam) * sigma_previa**2 + lam * hoy)


def tabla(s: pd.DataFrame, sigma: pd.Series, prf: pd.Series, en_curso: bool = False) -> pd.DataFrame:
    """Una fila por barra que permite un horizonte completo de 2 horas el mismo día:
    escala s (conocida al cierre de la barra) y rendimiento r a 8 barras. `sigma`: sigma_diaria.
    Con `en_curso`, la escala suma lo que ya se movió la sesión (LAB-38)."""
    sig = sigma.shift(1)  # solo la del cierre anterior
    s = s.sort_values("inicio").copy()
    s["rv"] = rv_sesion(s)
    g = s.groupby("fecha")
    s["futuro"] = g["close"].shift(-BARRAS)
    s["franja_fin"] = g["franja"].shift(-BARRAS)
    s = s.loc[s["futuro"].notna() & (s["franja_fin"] - s["franja"] == BARRAS)]
    s["parte"] = s["franja"].map(partes_dos_horas(prf))
    s = s.loc[np.isfinite(s["parte"]) & (s["parte"] > 0)]
    s["sigma_d"] = s["fecha"].map(sig)
    if en_curso:
        s["sigma_d"] = sigma_en_curso(s["sigma_d"], s["rv"], s["franja"].map(peso_sesion(prf)))
    s["s"] = s["sigma_d"] * np.sqrt(s["parte"] / 252)
    s["r"] = s["futuro"] / s["close"] - 1
    s["z"] = s["r"] / s["s"]
    return s.dropna(subset=["z"])


def validar(t: pd.DataFrame, fin_cal: str, inicio: str, fin: str) -> dict:
    cal, pr = t.loc[t["fecha"] <= fin_cal], t.loc[(t["fecha"] >= inicio) & (t["fecha"] <= fin)]
    lo, hi = np.quantile(cal["z"], [0.05, 0.95])
    dentro = (pr["z"] >= lo) & (pr["z"] <= hi)
    rlo, rhi = np.quantile(cal["r"], [0.05, 0.95])  # referencia: rango fijo de rendimientos crudos
    dentro_fijo = (pr["r"] >= rlo) & (pr["r"] <= rhi)
    zc = np.sort(cal["z"].to_numpy())
    p = np.searchsorted(zc, (CAIDA / pr["s"]).to_numpy()) / len(zc)
    y = (pr["r"] < CAIDA).astype(float).to_numpy()
    if t["franja"].max() > 25:  # cripto: tercios del día UTC
        tramo = pd.cut(pr["franja"], [-1, 31, 63, 95], labels=["00–08 UTC", "08–16 UTC", "16–24 UTC"])
    else:
        tramo = pd.cut(pr["franja"], [-1, 3, 10, 17], labels=["apertura", "media mañana", "mediodía"])
    return {"ventanas": len(pr), "cobertura": float(dentro.mean()), "cobertura_fija": float(dentro_fijo.mean()),
            "por_tramo": {k: float(dentro[tramo == k].mean()) for k in tramo.cat.categories},
            "por_tramo_fija": {k: float(dentro_fijo[tramo == k].mean()) for k in tramo.cat.categories},
            "caidas": float(y.mean()), "brier": float(np.mean((p - y) ** 2)),
            "brier_fijo": float(np.mean((float(np.mean(cal["r"] < CAIDA)) - y) ** 2))}
