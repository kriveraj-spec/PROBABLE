"""Únicamente archivos históricos permitidos. Toda selección usa el reloj de NYSE."""

from pathlib import Path

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal

INV = Path(__file__).resolve().parents[1]
LOCAL = INV.parent / "salidas" / "flujo_01"
NY = "America/New_York"
MEDIO = {"SPY": 0.18, "QQQ": 0.28, "IWM": 0.32, "DIA": 0.30, "TLT": 0.41}
INDICES = ("SPY", "QQQ", "IWM", "DIA")


def coste(*activos):
    return sum(2 * (1 + MEDIO.get(a, 2)) for a in activos)


def horarios():
    return mcal.get_calendar("NYSE").schedule("2016-01-01", "2024-12-31", tz=NY)


def validar(idx):
    if not (
        idx.is_unique and idx.is_monotonic_increasing and idx.year.isin(range(2016, 2025)).all()
    ):
        raise ValueError("Fechas repetidas, desordenadas o fuera de 2016–2024")


def leer(p, *tiempos, columnas=None):
    limites = ((">=", "2016-01-01"), ("<", "2025-01-01"))
    filtros = [(t, op, pd.Timestamp(d, tz="UTC")) for t in tiempos for op, d in limites]
    return pd.read_parquet(p, columns=columnas, engine="pyarrow", filters=filtros)


def alinear(b, h):
    validar(h.index)
    b = b.set_index("timestamp").sort_index()
    validar(b.index)
    if not np.isfinite(b[["open", "close"]]).all().all() or (b[["open", "close"]] <= 0).any().any():
        raise ValueError("Precio inválido")
    # Las barras se etiquetan al inicio. Usar la última barra regular, incluso a las 13 h.
    diario = pd.DataFrame(index=h.index)
    for nombre, minutos, campo in [
        ("open", 0, "open"),
        ("c1345", 240, "close"),
        ("c1400", 255, "close"),
        ("c1415", 270, "close"),
        ("c1515", 330, "close"),
        ("o1530", 360, "open"),
    ]:
        t = h.market_open + pd.Timedelta(minutes=minutos)
        diario[nombre] = b[campo].reindex(t).to_numpy()
        if nombre in ("c1345", "c1400"):
            diario["fijo_" + nombre] = diario[nombre]
        diario.loc[t >= h.market_close, nombre] = np.nan
    ny = b.index.tz_convert(NY)
    dentro = b.close.set_axis(ny).between_time("09:30", "16:00", inclusive="left")
    diario["fijo_close"] = dentro.groupby(dentro.index.tz_localize(None).normalize()).last()
    diario["close"] = b.close.reindex(h.market_close - pd.Timedelta(minutes=15)).to_numpy()
    diario["completa"] = (h.market_close - h.market_open) == pd.Timedelta(minutes=390)
    return diario


def sip(carpeta, h):
    salida = {}
    for a in MEDIO:
        b = leer(
            carpeta / f"{a.lower()}_15m_sip_20160101_20250101.parquet",
            "timestamp",
            columnas=["timestamp", "symbol", "open", "close"],
        )
        if set(b.symbol) != {a}:
            raise ValueError(a)
        salida[a] = alinear(b, h)
    return salida


def externo(a, idx):
    path = LOCAL / f"{a}.csv"
    if not path.exists():
        return pd.DataFrame(
            index=idx, columns=["close", "open", "close_raw", "open_raw", "volume"], dtype=float
        )
    fechas = pd.read_csv(path, usecols=["fecha"], parse_dates=["fecha"])
    validar(pd.DatetimeIndex(fechas.fecha))
    df = pd.read_csv(path, parse_dates=["fecha"], index_col="fecha")
    cols = ["open", "close", "open_raw", "close_raw", "volume"]
    if (
        not df.index.isin(idx).all()
        or not np.isfinite(df[cols]).all().all()
        or (df[cols] <= 0).any().any()
    ):
        raise ValueError(f"Registro diario incompatible en {a}")
    return df.reindex(idx)


def cotizaciones(carpeta):
    q = leer(carpeta / "g01v2_cotizaciones_sip.parquet", "instante", "hora_cot")
    edad = (q.instante - q.hora_cot).dt.total_seconds()
    valido = (q.venta > q.compra) & (q.compra > 0) & edad.between(0, 60)
    q["medio_pb"] = 1e4 * (q.venta - q.compra) / (q.venta + q.compra)
    q["hora"] = q.instante.dt.tz_convert(NY).dt.strftime("%H:%M")
    salida = {}
    for a in MEDIO:
        z = q.loc[(q.simbolo == a) & valido]
        salida[a] = {
            "n": len(z),
            "mediana": z.medio_pb.median(),
            "p90": z.medio_pb.quantile(0.9),
            "h14": z.loc[z.hora == "14:00", "medio_pb"].median(),
            "n_cierre": int((z.hora == "16:00").sum()),
        }
    return salida
