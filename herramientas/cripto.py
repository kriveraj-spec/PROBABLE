"""Velas de cripto sin clave ni costo, para las miles de cuentas (LAB-MC2). Solo LEE.

Historia: archivos mensuales de data.binance.vision. En vivo: data-api.binance.vision. Precios contra USDT, licencia
CC BY-NC-SA 4.0 (uso personal, no comercial): no se suben al repositorio. Alpaca cotiza contra el dólar; la diferencia entre
USDT y dólar es de pocos puntos básicos y el costo de cada operación se toma de Alpaca (`probable/mundos.py`)."""

from __future__ import annotations

import io
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pandas as pd
import requests

from herramientas.red import reintentar

MES = "https://data.binance.vision/data/spot/monthly/klines/{s}/{t}/{s}-{t}-{m}.zip"
VIVO = "https://data-api.binance.vision/api/v3/klines"
COLUMNAS = ["timestamp", "open", "high", "low", "close", "volume"]
SELLADO = date(2025, 1, 1)


def simbolo(activo: str) -> str:
    return activo.split("/")[0] + "USDT"


def _tabla(filas: pd.DataFrame, activo: str) -> pd.DataFrame:
    d = filas.iloc[:, :6].set_axis(COLUMNAS, axis=1).astype(dict.fromkeys(COLUMNAS[1:], float))
    t = d.timestamp.astype("int64")
    d["timestamp"] = pd.to_datetime(t.where(t < 10**14, t // 1000), unit="ms", utc=True)  # desde 2025 vienen en microsegundos
    return d.assign(symbol=activo)


def mes(activo: str, m: str, plazo: str) -> pd.DataFrame | None:
    """Un mes completo; None si la moneda aún no cotizaba."""
    def bajar():
        r = requests.get(MES.format(s=simbolo(activo), t=plazo, m=m), timeout=120)
        if r.status_code == 404:
            return None
        r.raise_for_status()
        return r.content
    crudo = reintentar(bajar)
    if crudo is None:
        return None
    with zipfile.ZipFile(io.BytesIO(crudo)) as z:
        return _tabla(pd.read_csv(z.open(z.namelist()[0]), header=None), activo)


def historia(activos: tuple[str, ...], desde: date, hasta: date, ruta: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Velas de 5 minutos (guardadas en `ruta`) y diarias, con 400 días más de diarias para las temporalidades largas."""
    if hasta >= SELLADO:
        raise ValueError("2025 en adelante está sellado")

    def todo(plazo: str, a: date) -> pd.DataFrame:
        meses = [str(p) for p in pd.period_range(a, hasta, freq="M")]
        with ThreadPoolExecutor(8) as ej:
            partes = [x for x in ej.map(lambda q: mes(q[0], q[1], plazo), [(s, m) for s in activos for m in meses]) if x is not None]
        return pd.concat(partes, ignore_index=True)
    if not ruta.exists():
        todo("5m", desde).to_parquet(ruta, index=False)
    return pd.read_parquet(ruta), _fecha(todo("1d", desde - timedelta(days=400)))


def _fecha(d: pd.DataFrame) -> pd.DataFrame:
    return d.assign(fecha=d.timestamp.dt.date)[["symbol", "fecha", "high", "low", "close"]]


def _pedir(activo: str, plazo: str, desde: datetime, hasta: datetime) -> pd.DataFrame:
    ini, fin, partes = int(desde.timestamp() * 1000), int(hasta.timestamp() * 1000) - 1, []
    while ini <= fin:
        params = {"symbol": simbolo(activo), "interval": plazo, "startTime": ini, "endTime": fin, "limit": 1000}

        def pedir(p=params):
            r = requests.get(VIVO, params=p, timeout=30)
            r.raise_for_status()
            return r.json()
        lote = reintentar(pedir)
        partes += lote
        if len(lote) < 1000:
            break
        ini = lote[-1][0] + 1
    return _tabla(pd.DataFrame(partes, columns=range(12)), activo)


def velas(activos: tuple[str, ...], desde: datetime, hasta: datetime, plazo: str = "5m") -> pd.DataFrame:
    """Velas que empiezan en [desde, hasta). La última puede estar abierta: quien llama la descarta."""
    with ThreadPoolExecutor(6) as ej:
        return pd.concat(ej.map(lambda a: _pedir(a, plazo, desde, hasta), activos), ignore_index=True)


def diarias(activos: tuple[str, ...], hoy: date) -> pd.DataFrame:
    fin = datetime(hoy.year, hoy.month, hoy.day, tzinfo=UTC)
    return _fecha(velas(activos, fin - timedelta(days=700), fin, "1d"))
