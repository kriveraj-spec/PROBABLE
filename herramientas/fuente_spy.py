"""Ingesta incremental de barras SIP cerradas para el observador horario."""

import os
import sqlite3

import numpy as np
import pandas as pd
from alpaca.data.enums import Adjustment, DataFeed
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
from dotenv import load_dotenv

from herramientas import rango_spy

INICIO = pd.Timestamp("2026-12-09", tz="America/New_York").tz_convert("UTC")


class SinBarras(ValueError):
    """El proveedor aún no entregó barras cerradas del periodo solicitado."""


def descargar(inicio, fin):
    load_dotenv(rango_spy.DIARIO.parents[1] / ".env")
    clave, secreto = os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY")
    if not clave or not secreto:
        raise ValueError("Faltan las credenciales locales de datos de Alpaca")
    cliente = StockHistoricalDataClient(clave, secreto)
    pedido = StockBarsRequest(
        symbol_or_symbols="SPY",
        timeframe=TimeFrame(15, TimeFrameUnit.Minute),
        start=inicio.to_pydatetime(),
        end=(fin + rango_spy.PASO - pd.Timedelta(microseconds=1)).to_pydatetime(),
        feed=DataFeed.SIP,
        adjustment=Adjustment.RAW,
    )
    return [
        (b.timestamp, b.open, b.close)
        for b in cliente.get_stock_bars(pedido).data.get("SPY", [])
    ]


def sincronizar(diario, corte, fuente=descargar):
    fin = corte.tz_convert("UTC").floor("15min") - rango_spy.PASO
    if fin < INICIO:
        raise ValueError("Todavía no hay una barra cerrada del periodo prospectivo")
    diario.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(diario) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS spy_sip_raw_15m
            (inicio TEXT PRIMARY KEY, apertura REAL NOT NULL, cierre REAL NOT NULL, pedido TEXT NOT NULL)""")
        ultimo = db.execute("SELECT MAX(inicio) FROM spy_sip_raw_15m").fetchone()[0]
        inicio = (
            max(INICIO, min(fin, pd.Timestamp(ultimo)) - pd.Timedelta(days=1))
            if ultimo
            else INICIO
        )
        lote = []
        for t, apertura, cierre in fuente(inicio, fin):
            t = pd.Timestamp(t).tz_convert("UTC")
            if t < inicio or t > fin:
                continue
            if (
                t != t.floor("15min")
                or not np.isfinite([apertura, cierre]).all()
                or min(apertura, cierre) <= 0
            ):
                raise ValueError("Barra SIP inválida")
            lote.append(
                (
                    t.isoformat(),
                    float(apertura),
                    float(cierre),
                    corte.tz_convert("UTC").isoformat(),
                )
            )
        db.executemany(
            """INSERT INTO spy_sip_raw_15m VALUES(?,?,?,?)
            ON CONFLICT(inicio) DO UPDATE SET apertura=excluded.apertura, cierre=excluded.cierre,
            pedido=excluded.pedido WHERE excluded.pedido>=spy_sip_raw_15m.pedido""",
            lote,
        )
        barras = pd.read_sql_query(
            """SELECT inicio, apertura AS open, cierre AS close
            FROM spy_sip_raw_15m WHERE inicio<=? ORDER BY inicio""",
            db,
            params=(fin.isoformat(),),
        )
    if barras.empty:
        raise SinBarras("SIP aún no devolvió barras cerradas para SPY")
    barras.index = pd.to_datetime(barras.pop("inicio"), utc=True)
    return rango_spy.guardar(
        rango_spy.reproducir(barras, corte),
        diario,
        True,
        barras=barras,
        corte=corte,
        sip=True,
    )
