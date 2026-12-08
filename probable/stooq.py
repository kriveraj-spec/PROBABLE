"""Lectura de los CSV diarios de Stooq que Rivera descargó a mano en datos/stooq/.

Precios ajustados por dividendos y divisiones según Stooq. Se descarta todo lo posterior al
2024-12-31 al leer: la prueba final de PROBABLE (desde 2025) sigue sellada."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

DIR = Path(__file__).resolve().parents[1] / "datos" / "stooq"
CORTE = pd.Timestamp("2024-12-31")


def leer(simbolo: str, directorio: Path = DIR) -> pd.DataFrame:
    df = pd.read_csv(directorio / f"{simbolo.lower()}_us_d.csv", parse_dates=["Date"], index_col="Date")
    df = df.loc[df.index <= CORTE, ["Open", "High", "Low", "Close", "Volume"]]
    df.columns = ["apertura", "maximo", "minimo", "cierre", "volumen"]
    if df.index.has_duplicates or not df.index.is_monotonic_increasing:
        raise ValueError(f"{simbolo}: fechas duplicadas o desordenadas")
    if (df[["apertura", "cierre"]] <= 0).any().any():
        raise ValueError(f"{simbolo}: precios no positivos")
    return df
