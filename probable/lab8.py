"""LAB-8: seguimiento de tendencia (time-series momentum) en muchos mercados líquidos, sin nicho
fijo (investigacion/LAB8.md). Moskowitz, Ooi y Pedersen (2012); Hurst, Ooi y Pedersen (2017).

Universo mensual (fin de mes) de 16 mercados: acciones de EE. UU. y de 4 regiones (French),
8 divisas frente al dólar, petróleo WTI y bonos del Tesoro a 2 y 10 años (FRED). Cada mes t se
decide la posición con datos hasta el cierre de t y se cobra el rendimiento de t+1."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from probable import french, lab7

CORTE = pd.Period("2024-12", "M")
VOL_OBJETIVO = 0.10  # volatilidad anual objetivo por mercado antes de promediar
APALANCAMIENTO_MAX = 2.0  # por mercado
VENTANA_VOL = 24  # meses para estimar la volatilidad
COSTO = 0.0010  # por unidad de peso que cambia: implementable con ETF (supuesto prudente)
# Divisas: (serie de FRED, True si viene como moneda extranjera por dólar y hay que invertirla).
DIVISAS = {"JPY": ("DEXJPUS", True), "GBP": ("DEXUSUK", False), "CAD": ("DEXCAUS", True),
           "CHF": ("DEXSZUS", True), "AUD": ("DEXUSAL", False), "SEK": ("DEXSDUS", True),
           "NOK": ("DEXNOUS", True), "NZD": ("DEXUSNZ", False)}
REGIONES = {"ACC_DESARR_EXUS": "Developed_ex_US", "ACC_EUROPA": "Europe", "ACC_JAPON": "Japan",
            "ACC_ASIA_EXJP": "Asia_Pacific_ex_Japan"}
BONOS = {"UST10": ("DGS10", 10), "UST2": ("DGS2", 2)}


@dataclass(frozen=True)
class Variante:
    nombre: str
    plazos: tuple[int, ...]  # meses de historia de la señal; varios = promedio de signos
    escalar: bool = True  # posición inversa a la volatilidad


def catalogo() -> list[Variante]:
    return [Variante("TSMOM_1", (1,)), Variante("TSMOM_3", (3,)), Variante("TSMOM_6", (6,)),
            Variante("TSMOM_12", (12,)), Variante("TSMOM_COMB", (1, 3, 6, 12)),
            Variante("TSMOM_12_IGUAL", (12,), escalar=False)]


# --- Construcción de rendimientos en exceso mensuales -------------------------------------

def _mes(s: pd.Series) -> pd.Series:
    return s.groupby(s.index.to_period("M")).last()


def compuesto(r_diario: pd.Series) -> pd.Series:
    return r_diario.groupby(r_diario.index.to_period("M")).apply(lambda r: float(np.prod(1 + r) - 1))


def retorno_bono(y0: float, y1: float, anos: float, mes: float = 1 / 12) -> float:
    """Rendimiento total de un bono a la par (cupón y0 semestral, vencimiento `anos`) cuando su
    tasa pasa de y0 a y1 en un mes. Tasas en tanto por uno. Precio sucio con descuento fraccional."""
    pagos = round(2 * anos)
    tiempos = np.arange(1, pagos + 1) / 2 - mes
    flujos = np.full(pagos, y0 / 2)
    flujos[-1] += 1
    return float(np.sum(flujos / (1 + y1 / 2) ** (2 * tiempos)) - 1)


def exceso_bono(tasa_diaria_pct: pd.Series, anos: float, rf: pd.Series) -> pd.Series:
    y = _mes(tasa_diaria_pct.dropna()) / 100
    r = pd.Series([retorno_bono(a, b, anos) for a, b in zip(y.shift(1), y, strict=True)], index=y.index)
    return (r - rf.reindex(r.index)).iloc[1:]


def exceso_divisa(cotizacion: pd.Series, invertir: bool) -> pd.Series:
    """Variación al contado de la moneda extranjera frente al dólar. Aproxima su exceso: omite el
    diferencial de tasas (carry), que no está disponible gratis para todo el periodo."""
    p = _mes(cotizacion.dropna())
    p = 1 / p if invertir else p
    return p.pct_change().iloc[1:]


def exceso_precio(precio: pd.Series) -> pd.Series:
    """Variación al contado de una materia prima (sin el rendimiento por rolar futuros)."""
    p = _mes(precio.dropna())
    p = p.where(p > 0)
    return p.pct_change().iloc[1:]


def universo() -> pd.DataFrame:
    """Rendimientos en exceso mensuales, una columna por mercado, hasta 2024-12."""
    f = french.leer("F-F_Research_Data_Factors_daily_CSV.zip", None)
    rf_d = f["RF"]
    rf = compuesto(rf_d)
    col = {"ACC_EEUU": compuesto(f["Mkt-RF"] + rf_d) - rf}
    for nombre, region in REGIONES.items():
        g = french.leer(f"{region}_3_Factors_Daily_CSV.zip", None)
        col[nombre] = compuesto(g["Mkt-RF"] + g["RF"]) - compuesto(g["RF"])
    for nombre, (serie, inv) in DIVISAS.items():
        col[nombre] = exceso_divisa(lab7.fred(serie), inv)
    col["PETROLEO_WTI"] = exceso_precio(lab7.fred("DCOILWTICO"))
    for nombre, (serie, anos) in BONOS.items():
        col[nombre] = exceso_bono(lab7.fred(serie), anos, rf)
    df = pd.DataFrame(col).sort_index()
    return df.loc[df.index <= CORTE]


# --- Estrategia ----------------------------------------------------------------------------

def pesos(r: pd.DataFrame, v: Variante) -> pd.DataFrame:
    """Peso de cada mercado decidido al cierre del mes t (fila t), solo con datos hasta t."""
    signos = []
    for plazo in v.plazos:
        acumulado = np.log1p(r).rolling(plazo, min_periods=plazo).sum()
        signos.append(np.sign(acumulado))
    s = sum(signos) / len(signos)
    vol = r.rolling(VENTANA_VOL, min_periods=VENTANA_VOL).std() * np.sqrt(12)
    s = s.where(vol.notna())  # mismo universo disponible en todas las variantes
    w = (s * (VOL_OBJETIVO / vol).clip(upper=APALANCAMIENTO_MAX)) if v.escalar else s
    return w


def cartera(r: pd.DataFrame, w: pd.DataFrame, costo: float = COSTO) -> pd.DataFrame:
    """Rendimiento neto del mes t+1 con los pesos de t, promediados entre mercados disponibles.
    Devuelve columnas bruto, costo, neto y n (mercados) indexadas por el mes objetivo."""
    siguiente = r.shift(-1)
    valido = w.notna() & siguiente.notna()
    n = valido.sum(axis=1)
    wp = w.where(valido).div(n.replace(0, np.nan), axis=0).fillna(0.0)
    bruto = (wp * siguiente.fillna(0.0)).sum(axis=1)
    rotacion = wp.diff().abs().sum(axis=1)
    rotacion.iloc[0] = wp.iloc[0].abs().sum()
    out = pd.DataFrame({"bruto": bruto, "costo": costo * rotacion, "n": n})
    out["neto"] = out["bruto"] - out["costo"]
    out.index = out.index + 1  # mes objetivo
    return out.loc[out["n"] > 0]


def pasiva(r: pd.DataFrame) -> pd.DataFrame:
    """Referencia descriptiva: siempre comprado en todos los mercados, escalado por volatilidad."""
    vol = r.rolling(VENTANA_VOL, min_periods=VENTANA_VOL).std() * np.sqrt(12)
    return (VOL_OBJETIVO / vol).clip(upper=APALANCAMIENTO_MAX)
