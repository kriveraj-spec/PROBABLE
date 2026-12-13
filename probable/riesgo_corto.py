"""Riesgo de cierre a cierre para un solo activo. Aprendizaje por ventanas ya vencidas."""

from bisect import bisect_left, insort
from collections import deque
from math import erfc, exp, log, sqrt, ulp

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal

REFERENCIAS = ("historica", "reciente", "normal", "logistica", "empirica")
MODELOS = (*REFERENCIAS, "combinada")
PASO = pd.Timedelta(minutes=15)


def es_caida(retorno, umbral):
    """Excluye la igualdad y el error de redondeo del cociente de precios."""
    return retorno < -umbral - ulp(1.0)


class Aprendiz:
    """Referencias y estimadores que comparten las mismas etiquetas y magnitudes."""

    def __init__(self, umbral):
        if not 0 < umbral < 1:
            raise ValueError("umbral fuera de rango")
        self.umbral = umbral
        self.n = self.caidas = 0
        self.recientes = deque(maxlen=60)
        self.choques = []
        self.perdidas = np.zeros(len(REFERENCIAS))
        self.intercepto, self.pendiente = log(0.1 / 0.9), 0.0

    def rasgo(self, sigma):
        return float(np.clip(log(sigma / self.umbral), -3, 3))

    def estimar(self, sigma):
        if not np.isfinite(sigma) or sigma <= 0:
            raise ValueError("escala de riesgo inválida")
        base = (self.caidas + 1) / (self.n + 10)
        z = np.clip(self.intercepto + self.pendiente * self.rasgo(sigma), -30, 30)
        k = bisect_left(self.choques, (-self.umbral - ulp(1.0)) / sigma)
        pred = {
            "historica": base,
            "reciente": (sum(self.recientes) + 1) / (len(self.recientes) + 10),
            "normal": 0.5 * erfc(self.umbral / (sigma * sqrt(2))),
            "logistica": 1 / (1 + exp(-z)),
            "empirica": (k + 20 * base) / (self.n + 20),
        }

        pesos = np.exp(-(self.perdidas - self.perdidas.min()))
        pred["combinada"] = np.average([pred[m] for m in REFERENCIAS], weights=pesos)
        return pred

    def aprender(self, sigma, retorno, pronostico):
        y = int(es_caida(retorno, self.umbral))
        self.perdidas += np.array([(pronostico[m] - y) ** 2 for m in REFERENCIAS])
        self.n += 1
        self.caidas += y
        self.recientes.append(y)
        insort(self.choques, retorno / sigma)
        error = y - pronostico["logistica"]
        paso = 0.3 / sqrt(1 + self.n / 24)
        self.intercepto += paso * error
        self.pendiente += paso * (error * self.rasgo(sigma) - 0.01 * self.pendiente)


def ventanas(precios, horizonte, corte):
    """Índice diario = fecha NYSE. Intradía = inicio de barra con zona horaria."""
    corte = pd.Timestamp(corte)
    if corte.tz is None:
        raise ValueError("corte sin zona horaria")
    if not isinstance(precios.index, pd.DatetimeIndex):
        raise TypeError("se requiere índice de fechas")
    if horizonte == "hora":
        if precios.index.tz is None:
            raise ValueError("las barras de 15 minutos requieren zona horaria")
        precios = precios.copy()
        precios.index = precios.index.tz_convert("UTC") + PASO
        precios = precios.loc[precios.index <= corte]
    elif horizonte == "sesion":
        if precios.index.tz is not None or not precios.index.equals(precios.index.normalize()):
            raise ValueError("el índice diario debe contener fechas locales sin hora")
        precios = precios.loc[
            precios.index <= corte.tz_convert("America/New_York").tz_localize(None).normalize()
        ]
    else:
        raise ValueError("horizonte desconocido")
    if precios.index.has_duplicates:
        raise ValueError("fechas duplicadas")
    columnas = ["desde", "hasta", "sigma", "retorno"]
    if precios.empty:
        return pd.DataFrame(columns=columnas)
    inicio = precios.index.min().date()
    fin = corte.tz_convert("America/New_York").date() + pd.Timedelta(days=10)
    cal = mcal.get_calendar("NYSE").schedule(inicio, fin)
    precios = precios.astype(float).where(lambda x: np.isfinite(x) & (x > 0))
    if horizonte == "sesion":
        p = precios.reindex(cal.index).set_axis(pd.DatetimeIndex(cal.market_close))
        p = p.where(p.index <= corte)
        r = p.pct_change(fill_method=None)
        d = pd.DataFrame(
            {
                "desde": p.index,
                "hasta": pd.Series(p.index).shift(-1).array,
                "sigma": r.rolling(20).std().array,
                "retorno": r.shift(-1).array,
            }
        )
    else:
        filas = []
        for apertura, cierre in cal[["market_open", "market_close"]].itertuples(index=False):
            if apertura > corte:
                break
            reloj = pd.date_range(apertura + PASO, cierre, freq=PASO)
            p = precios.reindex(reloj)
            sigma = p.pct_change(fill_method=None).rolling(4).std() * 2
            # Barras de formación y ventanas siguientes dentro de una sola sesión.
            for i in range(4, len(reloj) - 4, 4):
                siguiente = p.iloc[i + 1 : i + 5]
                retorno = (
                    p.iloc[i + 4] / p.iloc[i] - 1
                    if siguiente.notna().all() and pd.notna(p.iloc[i])
                    else np.nan
                )
                filas.append((reloj[i], reloj[i + 4], sigma.iloc[i], retorno))
        d = pd.DataFrame(filas, columns=columnas)
    return d.loc[d.sigma.gt(0) & d.desde.le(corte) & d.hasta.notna()].reset_index(drop=True)


def evaluar(precios, horizonte, corte, umbral=0.05):
    d = ventanas(precios, horizonte, corte)
    modelo = Aprendiz(umbral)
    filas = []
    for desde, hasta, sigma, r in d.itertuples(index=False, name=None):
        pred = modelo.estimar(sigma)
        madura = hasta <= pd.Timestamp(corte) and pd.notna(r)
        filas.append(
            {
                "desde": desde,
                "hasta": hasta,
                "aprendidos": modelo.n,
                **pred,
                "caida": int(es_caida(r, umbral)) if madura else np.nan,
            }
        )
        if madura:
            # Las ventanas de esta secuencia nunca se solapan.
            modelo.aprender(sigma, r, pred)
    return pd.DataFrame(filas, columns=["desde", "hasta", "aprendidos", *MODELOS, "caida"])


def resumen(detalle):
    muestra = detalle.loc[detalle.aprendidos.ge(60)].dropna(subset=["caida"])
    filas = []
    for nombre in MODELOS:
        p, y = muestra[nombre], muestra.caida
        errores = (p - y) ** 2
        delta = errores - (muestra.historica - y) ** 2
        anios = muestra.hasta.map(lambda t: t.year)
        sensibilidad = [delta[anios != a].mean() for a in anios.unique() if (anios != a).any()]
        filas.append(
            {
                "modelo": nombre,
                "ventanas": len(y),
                "caidas": int(y.sum()),
                "brier": errores.mean(),
                "p_media": p.mean(),
                "frecuencia": y.mean(),
                "brier_en_caidas": errores[y == 1].mean(),
                "delta_sin_un_anio_min": min(sensibilidad, default=np.nan),
                "delta_sin_un_anio_max": max(sensibilidad, default=np.nan),
            }
        )
    return pd.DataFrame(filas)
