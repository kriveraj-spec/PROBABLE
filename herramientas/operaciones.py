"""Operaciones sueltas para el footprint, solo de fuentes gratuitas.

- Cripto: archivos diarios de Binance (data.binance.vision), con el lado agresor de cada operación; y, en vivo,
  data-api.binance.vision sin clave. Datos de Binance Vision, licencia CC BY-NC-SA 4.0: uso personal, no comercial.
- Acciones: operaciones SIP de Alpaca, completas pero con 15 min de retraso. No traen el lado: se estima con el tick.

Nada de esto se versiona: solo salen lecturas y resultados agregados."""

from __future__ import annotations

import io
import os
import threading
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, timedelta
from itertools import pairwise

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.csv as pacsv
import requests

from herramientas.red import reintentar

ARCHIVO = "https://data.binance.vision/data/spot/daily/aggTrades/{s}/{s}-aggTrades-{d}.zip"
VIVO = "https://data-api.binance.vision/api/v3/aggTrades"
ALPACA = "https://data.alpaca.markets/v2/stocks/{s}/{que}"
COLUMNAS = ["id", "precio", "cantidad", "primera", "ultima", "t", "vendedor", "mejor"]
# Condiciones SIP que no representan una operación a precio de mercado en ese momento (precio medio, fuera de hora,
# apertura/cierre oficial repetido, a plazo, derivada, reportada tarde…).
FUERA = set("BCGHLMNPQRTUVWZ479")
PAUSA = 1.0  # 60 pedidos por minuto: la cuenta paper y otros programas usan la misma clave (límite 200 entre todos)
_turno, _ultimo, _callado = threading.Lock(), [0.0], [0.0]
PACIENCIA = 0  # avisos 429 que se esperan por pedido (los laboratorios largos lo suben)
LIMITES = [0]
PEDIDOS = [0]  # cuántos pedidos a Alpaca van en este proceso


def _tabla(crudo: bytes) -> pd.DataFrame:
    """t, precio, cantidad y lado (+1 si el apuro fue del comprador) de un archivo diario de Binance."""
    with zipfile.ZipFile(io.BytesIO(crudo)) as z:
        texto = z.read(z.namelist()[0])
    tabla = pacsv.read_csv(io.BytesIO(texto), read_options=pacsv.ReadOptions(
        column_names=COLUMNAS, skip_rows=0 if texto[:1].isdigit() else 1),
        convert_options=pacsv.ConvertOptions(include_columns=["precio", "cantidad", "t", "vendedor"], column_types={
            "precio": pa.float64(), "cantidad": pa.float64(), "t": pa.int64(), "vendedor": pa.bool_()}))
    t = tabla["t"].to_numpy()
    # Milisegundos hasta 2024 y microsegundos desde 2025.
    t = t.astype("datetime64[us]" if len(t) and t[0] > 10**14 else "datetime64[ms]").astype("datetime64[ns]")
    return pd.DataFrame({"t": t, "precio": tabla["precio"].to_numpy(), "cantidad": tabla["cantidad"].to_numpy(),
                         "lado": np.where(tabla["vendedor"].to_numpy(zero_copy_only=False), -1, 1).astype(np.int8)})


def binance_dia(simbolo: str, dia: date) -> pd.DataFrame | None:
    """Un día UTC completo. None si Binance no publicó ese archivo."""
    def bajar():
        r = requests.get(ARCHIVO.format(s=simbolo, d=dia), timeout=120)
        if r.status_code == 404:
            return None
        r.raise_for_status()
        return r.content
    crudo = reintentar(bajar)
    if crudo is None:
        return None
    d = _tabla(crudo)
    return d if d.t.is_monotonic_increasing else d.sort_values("t", kind="stable", ignore_index=True)


def binance_vivo(simbolo: str, desde: datetime, hasta: datetime) -> pd.DataFrame:
    """Operaciones de [desde, hasta) por la API pública, sin clave. Baja tramos de 15 min a la vez (8 como mucho, menos
    de la mitad del límite de Binance): seguidas, ocho horas de Bitcoin son 500 páginas y tardan seis minutos."""
    cortes = [desde]
    while cortes[-1] < hasta:
        cortes.append(min(cortes[-1] + timedelta(minutes=15), hasta))
    with ThreadPoolExecutor(8) as ej:
        return pd.concat(ej.map(lambda ab: _tramo_vivo(simbolo, *ab), pairwise(cortes)), ignore_index=True)


def _tramo_vivo(simbolo: str, desde: datetime, hasta: datetime, paginas: int = 3000) -> pd.DataFrame:
    """Un tramo, avanzando por identificador para no perder ninguna operación."""
    fin = int(hasta.timestamp() * 1000)
    filas, params = [], {"symbol": simbolo, "startTime": int(desde.timestamp() * 1000), "limit": 1000}
    for _ in range(paginas):
        def pedir(p=params):
            r = requests.get(VIVO, params=p, timeout=30)
            r.raise_for_status()
            return r.json()
        lote = reintentar(pedir)
        filas += [x for x in lote if x["T"] < fin]
        if len(lote) < 1000 or lote[-1]["T"] >= fin:
            break
        params = {"symbol": simbolo, "fromId": lote[-1]["a"] + 1, "limit": 1000}
    else:
        raise RuntimeError(f"{simbolo}: demasiadas operaciones para una sola descarga")
    d = pd.DataFrame(filas, columns=["a", "p", "q", "f", "l", "T", "m", "M"])
    return pd.DataFrame({"t": pd.to_datetime(d["T"].astype("int64"), unit="ms").to_numpy("datetime64[ns]"),
                         "precio": d.p.astype(float), "cantidad": d.q.astype(float),
                         "lado": np.where(d.m.astype(bool), -1, 1).astype(np.int8)})


def consultar(url: str, **kw) -> requests.Response:
    """La clave se comparte con la cuenta paper. Si Alpaca avisa que se pasó el límite (429) y `PACIENCIA` lo permite,
    todos los hilos callan un minuto antes de seguir; en vivo (PACIENCIA 0) el aviso sube como error, igual que antes."""
    for i in range(PACIENCIA + 1):
        inicio = time.monotonic()
        r = requests.get(url, **kw)
        if r.status_code != 429 or i == PACIENCIA:
            return r
        with _turno:
            if _callado[0] < inicio:  # si otro hilo ya esperó después de este pedido, no se espera dos veces
                LIMITES[0] += 1
                time.sleep(60.0)
                _callado[0] = _ultimo[0] = time.monotonic()
    return r


def _alpaca(simbolo: str, que: str, desde: datetime, hasta: datetime, feed: str) -> list[dict]:
    filas, pagina = [], None
    while True:
        def pedir(pagina=pagina):
            with _turno:
                time.sleep(max(0.0, _ultimo[0] + PAUSA - time.monotonic()))
                _ultimo[0] = time.monotonic()
                PEDIDOS[0] += 1
            r = consultar(ALPACA.format(s=simbolo, que=que), timeout=60, params={
                "start": desde.astimezone(UTC).isoformat().replace("+00:00", "Z"),
                "end": hasta.astimezone(UTC).isoformat().replace("+00:00", "Z"), "feed": feed, "limit": 10000,
                **({"page_token": pagina} if pagina else {})},
                headers={"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"],
                         "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
            r.raise_for_status()
            return r.json()
        d = reintentar(pedir)
        filas += d.get(que) or []
        pagina = d.get("next_page_token")
        if not pagina:
            return filas


def acciones(simbolo: str, desde: datetime, hasta: datetime, feed: str = "sip") -> pd.DataFrame:
    """Operaciones válidas de una acción o ETF, con el lado estimado por la regla del tick."""
    from probable.footprint import regla_tick
    d = pd.DataFrame(_alpaca(simbolo, "trades", desde, hasta, feed), columns=["t", "p", "s", "c", "x"])
    d = d.loc[[not (FUERA & set(c or [])) for c in d.c]]
    d = d.assign(t=pd.to_datetime(d.t, format="ISO8601", utc=True).dt.tz_localize(None).to_numpy("datetime64[ns]"))
    d = d.sort_values("t", kind="stable", ignore_index=True)
    return pd.DataFrame({"t": d.t, "precio": d.p.astype(float), "cantidad": d.s.astype(float),
                         "lado": regla_tick(d.p.to_numpy(float)), "bolsa": d.x})


def cotizaciones(simbolo: str, desde: datetime, hasta: datetime, feed: str = "sip") -> pd.DataFrame:
    """Mejor compra y venta (NBBO por bolsa) con su hora. Pesa mucho: solo para validar ratos cortos."""
    d = pd.DataFrame(_alpaca(simbolo, "quotes", desde, hasta, feed), columns=["t", "bp", "ap", "bs", "as"])
    return pd.DataFrame({"t": pd.to_datetime(d.t, format="ISO8601", utc=True).dt.tz_localize(None).to_numpy(
        "datetime64[ns]"), "bid": d.bp.astype(float), "ask": d.ap.astype(float)})
