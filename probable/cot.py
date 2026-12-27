"""Informe COT de la CFTC como indicador: el «índice COT» que muestran los indicadores de TradingView llamados smart money.

Mide dónde está la posición neta de un grupo frente a su rango de las últimas N semanas: 0 es lo más vendido y 100 lo más
comprado. Los comerciales (productores, bancos y empresas que se cubren) son el «dinero inteligente» de esos indicadores:
80 o más se lee como alcista y 20 o menos como bajista.

Las posiciones son del martes y se publican el viernes a las 15:30 de Nueva York. Aquí nada se usa antes de publicarse.
"""

from __future__ import annotations

import io
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

URL = "https://www.cftc.gov/files/dea/history/{}.zip"
ALTO, BAJO = 80.0, 20.0
GRUPOS = {  # informe clásico (legacy), solo futuros
    "comerciales": ("Commercial Positions-Long (All)", "Commercial Positions-Short (All)"),
    "especuladores": ("Noncommercial Positions-Long (All)", "Noncommercial Positions-Short (All)"),
    "pequeños": ("Nonreportable Positions-Long (All)", "Nonreportable Positions-Short (All)"),
}
FECHA, CODIGO = "As of Date in Form YYYY-MM-DD", "CFTC Contract Market Code"
SEMANAL = pd.Timestamp("2000-10-17")  # antes se publicaba cada dos semanas: se suma una semana de espera
# Informes que salieron con semanas de retraso: (primera posición, última posición, día en que ya estaban todos)
RETRASADOS = (("2013-10-01", "2013-11-05", "2013-11-15"),  # cierre del gobierno
              ("2018-12-24", "2019-03-05", "2019-03-15"),  # cierre del gobierno
              ("2023-01-31", "2023-03-14", "2023-03-24"),  # ataque a un proveedor de datos
              ("2025-09-30", "2025-12-23", "2026-01-09"))  # cierre del gobierno; fecha prudente
VIGENCIA = 21  # días sin informe nuevo tras los que la lectura caduca


def descargar(nombre: str, carpeta: Path, refrescar: bool = False) -> pd.DataFrame:
    """Un archivo histórico de la CFTC: `deacot1986_2016` o `deacotAAAA`."""
    ruta = carpeta / f"{nombre}.zip"
    if refrescar or not ruta.exists():
        with urllib.request.urlopen(urllib.request.Request(URL.format(nombre), headers={"Accept": "*/*"}), timeout=180) as r:
            ruta.parent.mkdir(parents=True, exist_ok=True)
            ruta.write_bytes(r.read())
    columnas = {FECHA, CODIGO, *(c for g in GRUPOS.values() for c in g)}
    with zipfile.ZipFile(io.BytesIO(ruta.read_bytes())) as z:
        t = pd.read_csv(z.open(z.namelist()[0]), low_memory=False, usecols=lambda c: c.strip() in columnas, dtype=str)
    t.columns = t.columns.str.strip()
    if faltan := columnas - set(t.columns):
        raise ValueError(f"al archivo {nombre} de la CFTC le faltan columnas: {sorted(faltan)}")
    return t


def netos(tabla: pd.DataFrame, codigos: tuple[str, ...]) -> pd.DataFrame:
    """Neto de cada grupo por fecha de posición. Con varios códigos vale el primero que tenga dato ese día."""
    codigo = tabla[CODIGO].astype(str).str.strip().str.zfill(6)
    partes = []
    for c in codigos:
        t = tabla.loc[codigo == c]
        x = pd.DataFrame({g: (pd.to_numeric(t[a].str.replace(",", "")) - pd.to_numeric(t[b].str.replace(",", ""))).to_numpy()
                          for g, (a, b) in GRUPOS.items()}, index=pd.to_datetime(t[FECHA].str.strip()))
        partes.append(x.groupby(level=0).last())
    d = partes[0]
    for x in partes[1:]:
        d = d.combine_first(x)
    return d.sort_index().astype(float)


def indice(neto: pd.Series, semanas: int) -> pd.Series:
    """0–100: lugar del neto en su rango de las últimas `semanas`, con la actual incluida."""
    lo, hi = neto.rolling(semanas, min_periods=semanas).min(), neto.rolling(semanas, min_periods=semanas).max()
    return (100 * (neto - lo) / (hi - lo)).where(hi > lo)


def publicado(posicion: pd.Timestamp) -> pd.Timestamp:
    """Día en que se conoce la posición de esa fecha: el viernes de su semana, o más tarde en los casos conocidos."""
    for a, b, listo in RETRASADOS:
        if pd.Timestamp(a) <= posicion <= pd.Timestamp(b):
            return pd.Timestamp(listo)
    viernes = posicion + pd.Timedelta(days=(4 - posicion.dayofweek) % 7)
    return viernes + pd.Timedelta(days=7 if posicion < SEMANAL else 0)


def lado(ind: pd.Series) -> pd.Series:
    """+1 en 80 o más, −1 en 20 o menos, 0 en medio."""
    return pd.Series(np.select([ind >= ALTO, ind <= BAJO], [1, -1], 0), index=ind.index)


def en_sesiones(valor: pd.Series, sesiones: pd.DatetimeIndex) -> pd.Series:
    """Último valor publicado ANTES de cada sesión; sin dato si ya caducó. El valor del viernes se usa desde el lunes."""
    v = valor.dropna()
    d = pd.DataFrame({"conocido": pd.DatetimeIndex([publicado(t) for t in v.index]), "valor": v.to_numpy()})
    d = d.drop_duplicates("conocido", keep="last").sort_values("conocido")
    k = np.searchsorted(d.conocido.to_numpy(), sesiones.to_numpy(), side="left") - 1
    out = np.full(len(sesiones), np.nan)
    ok = k >= 0
    edad = (sesiones[ok] - pd.DatetimeIndex(d.conocido.to_numpy()[k[ok]])).days
    out[ok] = np.where(edad <= VIGENCIA, d.valor.to_numpy(float)[k[ok]], np.nan)
    return pd.Series(out, index=sesiones)
