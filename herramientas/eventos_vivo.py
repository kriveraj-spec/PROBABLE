"""Pieza de eventos del cerebro en vivo (LAB-62): antes de cada víspera de la Fed y de cada ventana de subasta larga
del Tesoro dice si el cerebro la toma, con qué fuerza (0–1) y por qué. Guarda la decisión el día de entrada (una sola
vez) en salidas/cerebro_eventos.jsonl para calificarla cuando termine. Solo simulación: no manda órdenes.

  uv run python -m herramientas.eventos_vivo [--registrar]"""

from __future__ import annotations

import json
import os
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from probable import calendario, intradia
from probable import cerebro_eventos as ce

RAIZ = Path(__file__).resolve().parents[1]
ESTADO = RAIZ / "calibraciones" / "lab62_eventos.json"
DECISIONES = RAIZ / "salidas" / "cerebro_eventos.jsonl"
SUBASTAS = RAIZ / "salidas" / "subastas_proximas.jsonl"
INDICES = ("SPY", "QQQ", "IWM", "DIA")
HORIZONTE = 10  # sesiones hacia adelante que se muestran


def sesiones(desde: date, hasta: date) -> list[date]:
    import pandas_market_calendars as mcal
    return [d.date() for d in mcal.get_calendar("XNYS").schedule(str(desde), str(hasta)).index]


def cierres_diarios(simbolos: tuple[str, ...] = ("TLT", "SPY"), dias: int = 600) -> dict[str, pd.Series]:
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame
    from dotenv import load_dotenv

    from herramientas.red import reintentar
    load_dotenv(RAIZ / ".env")
    fin = datetime.now(UTC) - timedelta(minutes=20)
    cliente = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    pedido = StockBarsRequest(symbol_or_symbols=list(simbolos), timeframe=TimeFrame.Day, start=fin - timedelta(days=dias),
                              end=fin, feed=DataFeed.SIP, adjustment=Adjustment.ALL)
    df = reintentar(lambda: cliente.get_stock_bars(pedido)).df.reset_index()
    df["fecha"] = df["timestamp"].dt.tz_convert(intradia.ZONA).dt.date
    return {s: g.set_index("fecha").close for s, g in df.groupby("symbol")}


def proximos(hoy: date, ses: list[date], subastas: list[date], fed: list[date]) -> pd.DataFrame:
    """Eventos cuya entrada cae entre hoy y HORIZONTE sesiones adelante (r desconocido)."""
    falso = pd.Series(1.0, index=ses)
    ev = pd.concat([ce.subastas(ses, subastas, falso), ce.fed(pd.DataFrame({"fecha": [str(d) for d in fed], "r": 0.0}), fed, ses)],
                   ignore_index=True)
    if ev.empty:
        return ev
    limite = ses[min(len(ses) - 1, ses.index(hoy) + HORIZONTE)] if hoy in ses else hoy + timedelta(days=14)
    return ev.loc[(ev.salida >= hoy) & (ev.entrada <= limite)].assign(r=np.nan).reset_index(drop=True)


def decidir(ev: pd.DataFrame, cc: dict[str, pd.Series], m: ce.Meta) -> pd.DataFrame:
    if ev.empty:
        return ev
    x = ce.contexto(ev, cc).assign(es_fed=lambda d: (d.tipo == "fed").astype(float), ultimo_evento=0.0)
    return x.assign(fuerza=[m.fuerza(f) if np.isfinite(f["sigma"]) else 0.0 for f in x.to_dict("records")],
                    porque=[m.porque(f) for f in x.to_dict("records")])


def informe(d: pd.DataFrame, hoy: date) -> str:
    lin = ["## Eventos con ventaja (LAB-62)", "",
           ("La víspera de la Fed (comprar índices de 14:00 de la víspera a 13:45 del anuncio) y las subastas largas del "
            "Tesoro (vender TLT las 5 sesiones que terminan en la subasta) proponen; el cerebro decide la fuerza (0 = no "
            "entra, 1 = completa) según la tendencia, la volatilidad y el tipo de evento. Prueba 2022–2024 (LAB-62): la señal "
            "sola ganó +61 pb por evento (p 0,01); el filtro de fuerza no mejoró a tomarlas todas (p 0,78), así que la "
            "fuerza es informativa y el tamaño de referencia es el completo."), ""]
    if d.empty:
        return "\n".join([*lin, f"Sin eventos en las próximas {HORIZONTE} sesiones."]) + "\n"
    lin += ["| Evento | Activo | Dirección | Entra | Sale | Fuerza | Por qué |", "|---|---|---|---|---|---|---|"]
    for f in d.itertuples():
        que = "víspera de la Fed" if f.tipo == "fed" else "subasta del Tesoro"
        activo = "SPY, QQQ, IWM, DIA" if f.tipo == "fed" else "TLT"
        lin.append(f"| {que} | {activo} | {'SUBE' if f.dir > 0 else 'BAJA'} | {f.entrada} | {f.salida} | "
                   f"{100 * f.fuerza:.0f} % | {f.porque or 'sin experiencia suficiente: toma la mitad'} |")
    return "\n".join(lin) + "\n"


def anotar(d: pd.DataFrame, hoy: date, ahora: datetime) -> int:
    previas = {(x["tipo"], x["entrada"]) for x in map(json.loads, DECISIONES.read_text(encoding="utf-8").splitlines())} \
        if DECISIONES.exists() else set()
    nuevas = [{"tipo": f.tipo, "activo": f.activo, "dir": int(f.dir), "entrada": str(f.entrada), "salida": str(f.salida),
               "fuerza": round(float(f.fuerza), 4), "porque": f.porque, "hecho_en": ahora.isoformat()}
              for f in d.itertuples() if f.entrada == hoy and (f.tipo, str(f.entrada)) not in previas]
    if nuevas:
        DECISIONES.parent.mkdir(exist_ok=True)
        with DECISIONES.open("a", encoding="utf-8") as h:
            h.writelines(json.dumps(n, ensure_ascii=False) + "\n" for n in nuevas)
    return len(nuevas)


def seccion(registrar: bool = False, ahora: datetime | None = None) -> str:
    ahora = ahora or datetime.now(UTC)
    hoy = pd.Timestamp(ahora).tz_convert(intradia.ZONA).date()
    m = ce.Meta.de_dict(json.loads(ESTADO.read_text(encoding="utf-8"))) if ESTADO.exists() else ce.Meta()
    ses = sesiones(hoy - timedelta(days=30), hoy + timedelta(days=40))
    lineas = SUBASTAS.read_text(encoding="utf-8").splitlines() if SUBASTAS.exists() else []
    sub = [date.fromisoformat(json.loads(x)["fecha"][:10]) for x in lineas if x.strip()]
    ev = proximos(hoy, ses, sorted(set(sub)), calendario.proximas())
    d = decidir(ev, cierres_diarios(), m) if not ev.empty else ev
    if registrar and not d.empty:
        anotar(d, hoy, ahora)
    return informe(d, hoy)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    print(seccion("--registrar" in sys.argv))


if __name__ == "__main__":
    main()
