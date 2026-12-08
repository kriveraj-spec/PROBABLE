"""G01: ¿el volumen ayuda a distinguir una ruptura que se sostiene? (protocolos v1 y v2)

Funciones puras sobre barras de 15 minutos de un activo. Reglas en investigacion/G01_v1.md y
investigacion/G01_v2.md (v2 excluye la vela de apertura como ruptura: excluir_franjas=("09:30",)).
No lee la red ni el periodo de prueba final: recibe DataFrames ya filtrados.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal

ET = "America/New_York"
DURACION = pd.Timedelta("15min")
HORIZONTE = pd.Timedelta("4h")
VENTANA_NIVEL = 20
SESIONES_VOLUMEN = 20
UMBRAL_VOLUMEN = 1.5


def sesion_regular(barras: pd.DataFrame) -> pd.DataFrame:
    """Deja solo barras regulares NYSE. Espera columnas timestamp (inicio, UTC), open, high,
    low, close, volume. Añade sesion, cierre_sesion, disponible_desde y franja (hora ET)."""
    b = barras.copy()
    b["timestamp"] = pd.to_datetime(b["timestamp"], utc=True)
    inicio, fin = b["timestamp"].min().date(), b["timestamp"].max().date()
    cal = mcal.get_calendar("NYSE").schedule(start_date=inicio, end_date=fin)
    cal = cal.assign(sesion=cal.index.date)
    b["sesion"] = b["timestamp"].dt.tz_convert(ET).dt.date
    b = b.merge(cal[["sesion", "market_open", "market_close"]], on="sesion", how="inner")
    dentro = (b["timestamp"] >= b["market_open"]) & (b["timestamp"] + DURACION <= b["market_close"])
    b = b[dentro].sort_values("timestamp").reset_index(drop=True)
    b["disponible_desde"] = b["timestamp"] + DURACION
    b["franja"] = b["timestamp"].dt.tz_convert(ET).dt.strftime("%H:%M")
    return b.rename(columns={"market_close": "cierre_sesion"}).drop(columns="market_open")


def volumen_relativo(b: pd.DataFrame) -> pd.Series:
    """Volumen / mediana del mismo tramo ET en las 20 sesiones previas. NaN si faltan datos."""
    piv = b.pivot_table(index="sesion", columns="franja", values="volume", aggfunc="first")
    base = piv.shift(1).rolling(SESIONES_VOLUMEN, min_periods=SESIONES_VOLUMEN).median()
    base = base.where(base > 0)
    largo = base.stack(future_stack=True).rename("base").reset_index()
    m = b[["sesion", "franja", "volume"]].merge(largo, on=["sesion", "franja"], how="left")
    return pd.Series((m["volume"] / m["base"]).to_numpy(), index=b.index)


def oportunidades(b: pd.DataFrame, excluir_franjas: tuple[str, ...] = ()) -> pd.DataFrame:
    """Calendario de oportunidades de la regla A con reserva de 4 h desde cada decisión.

    Las franjas excluidas no generan rupturas, pero sí cuentan para el nivel y el volumen."""
    b = b.copy()
    b["nivel"] = b["high"].shift(1).rolling(VENTANA_NIVEL, min_periods=VENTANA_NIVEL).max()
    b["ruptura"] = b["close"] > b["nivel"]
    b["decision"] = b["disponible_desde"]
    b["salida"] = b["decision"] + HORIZONTE
    b["ventana_completa"] = b["salida"] <= b["cierre_sesion"]
    b["vol_rel"] = volumen_relativo(b)
    b["rango"] = (b["high"] - b["low"]) / b["close"]

    cand = b[b["ruptura"] & b["ventana_completa"] & ~b["franja"].isin(excluir_franjas)]
    elegidas, libre_desde = [], pd.Timestamp.min.tz_localize("UTC")
    for i, fila in cand.iterrows():
        if fila["decision"] >= libre_desde:
            elegidas.append(i)
            libre_desde = fila["salida"]
    out = b.loc[elegidas, ["sesion", "timestamp", "franja", "decision", "salida", "nivel",
                           "close", "vol_rel", "rango"]].reset_index(drop=True)
    out["volumen_suficiente"] = out["vol_rel"].notna()
    out["regla_b"] = out["vol_rel"] >= UMBRAL_VOLUMEN
    return out


def control_igual_frecuencia(op: pd.DataFrame, r: pd.Series, n_rep: int = 1000,
                             semilla: int = 20261208, por: str = "franja") -> np.ndarray:
    """Media de r en subconjuntos aleatorios de A con tantas operaciones como B por estrato."""
    rng = np.random.default_rng(semilla)
    grupos = {f: np.flatnonzero(op[por].to_numpy() == f) for f in op[por].unique()}
    cuota = op[op["regla_b"]].groupby(por).size()
    rv = r.to_numpy()
    medias = np.empty(n_rep)
    for k in range(n_rep):
        idx = np.concatenate([rng.choice(grupos[f], size=n, replace=False)
                              for f, n in cuota.items()])
        medias[k] = rv[idx].mean()
    return medias


def placebo_rango(op: pd.DataFrame, r: pd.Series, por: str = "franja") -> float:
    """Media de r al elegir, por estrato, las rupturas de mayor rango con la frecuencia de B."""
    elegidos = []
    for f, n in op[op["regla_b"]].groupby(por).size().items():
        elegidos.extend(op[op[por] == f].nlargest(n, "rango").index)
    return float(r.loc[elegidos].mean())


def efecto_b_agrupado(op: pd.DataFrame, r: pd.Series) -> tuple[float, float]:
    """Contraste principal de v2: r ~ B + efectos fijos de estrato, errores agrupados por sesión.

    Devuelve (coeficiente de B, p-valor de una cola para coeficiente > 0). El agrupamiento por
    sesión corrige que varios activos rompan el mismo día por el mismo movimiento de mercado."""
    import statsmodels.api as sm
    from scipy.stats import norm

    fijos = pd.get_dummies(op["estrato"], drop_first=True, dtype=float)
    x = sm.add_constant(pd.concat([op["regla_b"].astype(float).rename("b"), fijos], axis=1))
    grupos = pd.factorize(op["sesion"])[0]
    ajuste = sm.OLS(r.to_numpy(dtype=float), x.to_numpy()).fit(
        cov_type="cluster", cov_kwds={"groups": grupos})
    coef, ee = float(ajuste.params[1]), float(ajuste.bse[1])
    return coef, float(norm.sf(coef / ee))
