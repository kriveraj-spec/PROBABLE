"""LAB-10: cartera de primas de riesgo con riesgo controlado (investigacion/LAB10.md).

Cambio de objetivo aprobado por Rivera (2026-12-08): además de buscar anomalías, cobrar primas
por asumir riesgo y controlar las caídas. Cuatro primas mensuales en exceso de la tasa libre de
riesgo, con datos conocidos al cierre del mes t y rendimiento cobrado en t+1:

- ACCIONES: mercado de EE. UU. (French).
- PLAZO: bono del Tesoro a 10 años (rendimiento total reconstruido, LAB-8).
- CARRY: divisas G10 frente al dólar; compra las 3 de mayor tasa corta y vende las 3 de menor.
- VOLATILIDAD: venta de varianza del S&P 500 aproximada con el VIX y la varianza realizada
  (Carr y Wu 2009), con 1 punto de volatilidad de costo implícito.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from probable import french, lab7, lab8

PRIMAS = ["ACCIONES", "PLAZO", "CARRY", "VOLATILIDAD"]
TASAS = {"JPY": "IR3TIB01JPM156N", "GBP": "IR3TIB01GBM156N", "CAD": "IR3TIB01CAM156N",
         "CHF": "IR3TIB01CHM156N", "AUD": "IR3TIB01AUM156N", "SEK": "IR3TIB01SEM156N",
         "NOK": "IR3TIB01NOM156N", "NZD": "IR3TIB01NZM156N"}
TASA_EEUU = "IR3TIB01USM156N"
N_CARRY = 3
COSTO_VOL_PUNTOS = 0.01  # 1 punto de volatilidad anual por mes de venta de varianza
COSTO = {"ACCIONES": 0.0010, "PLAZO": 0.0010, "CARRY": 0.0010, "VOLATILIDAD": 0.0020}
VENTANA = 36  # meses para volatilidades
VOL_OBJETIVO = 0.10
TOPE = 2.0


def tasas_mensuales() -> pd.DataFrame:
    """Tasas cortas (tanto por uno) por mes. Son promedios del mes y se conocen a su cierre."""
    t = {k: lab7.fred(s) for k, s in TASAS.items()}
    t["USD"] = lab7.fred(TASA_EEUU)
    df = pd.DataFrame({k: v.groupby(v.index.to_period("M")).last() for k, v in t.items()}) / 100
    # Un mes sin dato de la OCDE (p. ej., USD en 2020-04) se cubre con el mes anterior: una tasa
    # corta conocida no cambia de golpe, y un solo hueco anulaba 36 meses de volatilidades.
    df = df.ffill(limit=1)
    return df.loc[df.index <= lab8.CORTE]


def carry(spot: pd.DataFrame, tasas: pd.DataFrame, n: int = N_CARRY) -> pd.DataFrame:
    """Rendimiento del mes t+1 (fila t+1) de la cartera de carry decidida al cierre de t.
    Cada divisa rinde su variación al contado más el diferencial de tasas del mes de decisión."""
    dif = tasas[spot.columns].sub(tasas["USD"], axis=0)
    filas = {}
    previo = pd.Series(0.0, index=spot.columns)
    for t in spot.index:
        sig = t + 1
        if sig not in spot.index or t not in dif.index:
            continue
        d = dif.loc[t].dropna()
        d = d[spot.loc[sig, d.index].notna()]
        if len(d) < 2 * n:
            continue
        orden = d.sort_values()
        w = pd.Series(0.0, index=spot.columns)
        w[orden.index[-n:]] = 1 / n
        w[orden.index[:n]] = -1 / n
        r = spot.loc[sig] + dif.loc[t] / 12
        filas[sig] = {"bruto": float((w * r.fillna(0)).sum()),
                      "rotacion": float((w - previo).abs().sum())}
        previo = w
    return pd.DataFrame(filas).T


def venta_varianza(vix: pd.Series, r_diario: pd.Series, costo: float = COSTO_VOL_PUNTOS) -> pd.Series:
    """Ganancia mensual por unidad de nocional vega de vender varianza a 1 mes al precio del VIX
    del cierre de t, liquidada con la varianza realizada en t+1:
    ((σ_imp − costo)² − σ_real²) / (2·σ_imp) / 12, con volatilidades anuales."""
    sigma = vix.groupby(vix.index.to_period("M")).last() / 100
    real = r_diario.groupby(r_diario.index.to_period("M")).apply(lambda r: float(np.sum(r ** 2)) * 12)
    pago = ((sigma - costo) ** 2 - real.shift(-1).reindex(sigma.index)) / (2 * sigma) / 12
    pago.index = pago.index + 1
    return pago.dropna()


def primas() -> tuple[pd.DataFrame, pd.Series]:
    """Rendimientos en exceso mensuales de las 4 primas y la rotación interna del carry."""
    u = lab8.universo()
    f = french.leer("F-F_Research_Data_Factors_daily_CSV.zip", None)
    spot = u[list(lab8.DIVISAS)]
    c = carry(spot, tasas_mensuales())
    df = pd.DataFrame({"ACCIONES": u["ACC_EEUU"], "PLAZO": u["UST10"], "CARRY": c["bruto"],
                       "VOLATILIDAD": venta_varianza(lab7.fred("VIXCLS"), f["Mkt-RF"] + f["RF"])})
    df = df.loc[df.index <= lab8.CORTE]
    return df, c["rotacion"].reindex(df.index).fillna(0.0)


@dataclass(frozen=True)
class Variante:
    nombre: str
    tendencia: bool = False  # mantener cada prima solo si su exceso de 12 meses es positivo
    vol_objetivo: bool = False  # escalar la cartera a 10 % anual con la volatilidad de 12 meses


def catalogo() -> list[Variante]:
    return [Variante("RP_IGUAL"), Variante("RP_TENDENCIA", tendencia=True),
            Variante("RP_VOLOBJ", vol_objetivo=True)]


def pesos(df: pd.DataFrame, v: Variante) -> pd.DataFrame:
    """Pesos decididos al cierre de t (fila t), con datos hasta t: igual riesgo entre primas."""
    vol = df.rolling(VENTANA, min_periods=VENTANA).std() * np.sqrt(12)
    w = (VOL_OBJETIVO / vol).clip(upper=TOPE).where(df.notna())
    if v.tendencia:
        doce = np.log1p(df).rolling(12, min_periods=12).sum()
        w = w.where(doce > 0, 0.0).where(w.notna())
    w = w.div(w.notna().sum(axis=1).replace(0, np.nan), axis=0)
    if v.vol_objetivo:
        historica = (w.shift(1) * df).sum(axis=1, min_count=len(PRIMAS))
        vol_c = historica.rolling(12, min_periods=12).std() * np.sqrt(12)
        w = w.mul((VOL_OBJETIVO / vol_c).clip(upper=TOPE), axis=0)
    return w


def cartera(df: pd.DataFrame, w: pd.DataFrame, rot_carry: pd.Series) -> pd.DataFrame:
    """Rendimiento neto del mes t+1 con los pesos de t (índice: mes objetivo)."""
    sig = df.shift(-1)
    completo = w.notna().all(axis=1) & sig.notna().all(axis=1)
    w = w.loc[completo]
    bruto = (w * sig.loc[completo]).sum(axis=1)
    cambio = w.diff().abs()
    cambio.iloc[0] = w.iloc[0].abs()
    costo = sum(cambio[k] * COSTO[k] for k in PRIMAS)
    costo = costo + w["CARRY"].abs() * rot_carry.shift(-1).reindex(w.index).fillna(0) * COSTO["CARRY"]
    out = pd.DataFrame({"bruto": bruto, "costo": costo})
    out["neto"] = out["bruto"] - out["costo"]
    out.index = out.index + 1
    return out
