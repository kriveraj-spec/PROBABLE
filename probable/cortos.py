"""Pieza de información fuera del precio del cerebro (LAB-63): volumen vendido en corto que FINRA publica cada día.

FINRA publica, hacia las 18:00 de Nueva York, cuánto del volumen fuera de bolsa (TRF/ADF/ORF) de cada valor fue venta
en corto (archivo consolidado CNMSshvol AAAAMMDD.txt, desde agosto de 2018). Lo que se usa es si hoy se vendió en corto
más de lo normal para ese activo: z del cociente corto/total frente a sus 60 sesiones previas. La literatura (Diether,
Lee y Werner 2009; Boehmer, Jones y Zhang 2008) encuentra que más venta en corto anticipa rendimientos algo menores.
"""

from __future__ import annotations

import io

import numpy as np
import pandas as pd

URL = "https://cdn.finra.org/equity/regsho/daily/CNMSshvol{:%Y%m%d}.txt"
VENTANA = 60
UMBRAL = 1.0


def leer(texto: str, simbolos: set[str]) -> pd.DataFrame:
    """Filas de los símbolos pedidos de un archivo diario (separado por |; la última línea es un pie)."""
    d = pd.read_csv(io.StringIO(texto), sep="|", dtype={"Date": str})
    d = d.loc[d.Symbol.isin(simbolos) & d.Date.str.fullmatch(r"\d{8}")]
    return pd.DataFrame({"fecha": pd.to_datetime(d.Date, format="%Y%m%d").dt.date, "activo": d.Symbol,
                         "corto": d.ShortVolume.astype(float), "total": d.TotalVolume.astype(float)})


def senal(t: pd.DataFrame) -> pd.DataFrame:
    """z del cociente corto/total de cada día frente a las VENTANA sesiones anteriores (sin incluir el día)."""
    t = t.sort_values(["activo", "fecha"]).copy()
    t["cociente"] = t.corto / t.total.where(t.total > 0)
    g = t.groupby("activo").cociente
    media = g.transform(lambda s: s.shift(1).rolling(VENTANA, min_periods=40).mean())
    sd = g.transform(lambda s: s.shift(1).rolling(VENTANA, min_periods=40).std())
    t["z"] = (t.cociente - media) / sd.where(sd > 0)
    t["dir"] = np.where(t.z > UMBRAL, -1, np.where(t.z < -UMBRAL, 1, 0))
    return t
