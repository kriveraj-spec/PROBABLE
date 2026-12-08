"""Lectura de la biblioteca de datos de Kenneth French (Dartmouth), descargada en datos/french/.

Los archivos son rendimientos diarios en porcentaje, de cierre a cierre. Se descarta todo lo
posterior al 2024-12-31 al leer: la prueba final de PROBABLE (desde 2025) sigue sellada."""

from __future__ import annotations

import io
import zipfile
from pathlib import Path

import pandas as pd

DIR = Path(__file__).resolve().parents[1] / "datos" / "french"
CORTE = pd.Timestamp("2024-12-31")


def _seccion(texto: str, titulo: str | None, faltantes: str = "error") -> pd.DataFrame:
    lineas = texto.splitlines()
    if titulo is None:
        ini = next(i for i, l in enumerate(lineas) if l.startswith(","))
    else:
        ini = next(i for i, l in enumerate(lineas) if l.strip() == titulo) + 1
    fin = next((i for i in range(ini + 1, len(lineas)) if not lineas[i].strip()), len(lineas))
    df = pd.read_csv(io.StringIO("\n".join(lineas[ini:fin])), index_col=0)
    df.index = pd.to_datetime(df.index.astype(str).str.strip(), format="%Y%m%d")
    df.columns = df.columns.str.strip()
    if (df <= -99.99).any().any():
        if faltantes != "nan":
            raise ValueError("faltan datos (-99.99): revisar antes de usar")
        df = df.mask(df <= -99.99)  # carteras que aún no existían: sin dato, no pérdida total
    return df.loc[df.index <= CORTE] / 100


def leer(nombre: str, titulo: str | None = None, directorio: Path = DIR,
         faltantes: str = "error") -> pd.DataFrame:
    with zipfile.ZipFile(directorio / nombre) as z:
        texto = z.read(z.namelist()[0]).decode("latin-1")
    return _seccion(texto, titulo, faltantes)


def mercado(directorio: Path = DIR) -> pd.Series:
    """Rendimiento diario total del mercado de EE. UU. (Mkt-RF + RF), ponderado por valor."""
    f = leer("F-F_Research_Data_Factors_daily_CSV.zip", None, directorio)
    return (f["Mkt-RF"] + f["RF"]).rename("mercado")


def mercado_region(region: str, directorio: Path = DIR) -> pd.Series:
    """Rendimiento diario total en USD (Mkt-RF + RF) de una región: Developed_ex_US, Europe,
    Japan o Asia_Pacific_ex_Japan. Datos de Bloomberg desde 1990."""
    f = leer(f"{region}_3_Factors_Daily_CSV.zip", None, directorio)
    return (f["Mkt-RF"] + f["RF"]).rename(region)


def industrias(n: int = 10, directorio: Path = DIR, faltantes: str = "error") -> pd.DataFrame:
    return leer(f"{n}_Industry_Portfolios_Daily_CSV.zip", "Average Value Weighted Returns -- Daily",
                directorio, faltantes)
