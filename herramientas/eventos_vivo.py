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

from probable import calendario, intradia, monitor
from probable import cerebro_eventos as ce

RAIZ = Path(__file__).resolve().parents[1]
ESTADO = RAIZ / "calibraciones" / "lab62_eventos.json"
DECISIONES = RAIZ / "salidas" / "cerebro_eventos.jsonl"
SUBASTAS = RAIZ / "salidas" / "subastas_proximas.jsonl"
INDICES = ("SPY", "QQQ", "IWM", "DIA")
HORIZONTE = 10  # sesiones hacia adelante que se muestran


def _horario(desde: date, hasta: date) -> pd.DataFrame:
    import pandas_market_calendars as mcal
    return mcal.get_calendar("XNYS").schedule(str(desde), str(hasta))


def sesiones(desde: date, hasta: date) -> list[date]:
    return list(_horario(desde, hasta).index.date)


def _ahora() -> datetime:
    return datetime.now(UTC)


def _ny(hora: datetime) -> pd.Timestamp:
    t = pd.Timestamp(hora)
    if t.tzinfo is None:
        raise ValueError("Se requiere una hora con zona")
    return t.tz_convert(intradia.ZONA)


def _descargar(simbolos: tuple[str, ...], inicio: datetime, fin: datetime) -> pd.DataFrame:
    if _ny(inicio).date() < monitor.INICIO_VIGILANCIA or fin <= inicio:
        raise ValueError("Intervalo fuera de la vigilancia")
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame
    from dotenv import load_dotenv

    from herramientas.red import reintentar
    load_dotenv(RAIZ / ".env")
    cliente = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    pedido = StockBarsRequest(symbol_or_symbols=list(simbolos), timeframe=TimeFrame.Day, start=inicio,
                              end=fin, feed=DataFeed.SIP, adjustment=Adjustment.ALL)
    return reintentar(lambda: cliente.get_stock_bars(pedido)).df.reset_index()


def cierres_diarios(simbolos: tuple[str, ...] = ("TLT", "SPY"), dias: int = 600,
                    ahora: datetime | None = None) -> dict[str, pd.Series]:
    """Solo sesiones previas a hoy en Nueva York, a partir de la vigilancia."""
    fin = (_ny(ahora or _ahora()) - timedelta(minutes=20)).normalize()
    inicio = max(pd.Timestamp(monitor.INICIO_VIGILANCIA, tz=intradia.ZONA), fin - pd.DateOffset(days=dias))
    if inicio >= fin:
        return {}
    df = _descargar(simbolos, inicio.tz_convert(UTC).to_pydatetime(),
                    (fin.tz_convert(UTC) - timedelta(seconds=1)).to_pydatetime())
    if df.empty:
        return {}
    t = pd.to_datetime(df.timestamp, errors="coerce")
    if not isinstance(t.dtype, pd.DatetimeTZDtype):
        raise TypeError("Se requieren cierres con zona horaria")
    filtro = (t >= inicio) & (t < fin) & df.symbol.isin(simbolos)
    df = df.loc[filtro].assign(fecha=t.loc[filtro].dt.tz_convert(intradia.ZONA).dt.date)
    fechas = sesiones(inicio.date(), fin.date() - timedelta(days=1))
    df = df.drop_duplicates(["symbol", "fecha"], keep=False)
    df = df.loc[np.isfinite(df.close) & (df.close > 0)]
    # Un hueco no equivale a un retorno diario. Nunca rellenar precios ni unir sus extremos.
    return {s: g.set_index("fecha").close.reindex(fechas) for s, g in df.groupby("symbol")}


def subastas_vistas(registros: list[dict], corte: datetime) -> list[date]:
    """El anuncio cuenta desde la primera lectura con sello horario verificable."""
    limite = _ny(corte)
    fechas = set()
    for r in registros:
        try:
            visto = _ny(r["visto_en"])
            fecha = date.fromisoformat(r["fecha"][:10])
        except (KeyError, ValueError, TypeError, OverflowError):
            continue
        if visto <= limite:
            fechas.add(fecha)
    return sorted(fechas)


def proximos(hoy: date, ses: list[date], subastas: list[date], fed: list[date]) -> pd.DataFrame:
    """Eventos cuya entrada cae entre hoy y HORIZONTE sesiones adelante (r desconocido)."""
    falso = pd.Series(1.0, index=ses)
    elegibles = sorted(set(ses[ce.ANTES:]).intersection(subastas))
    ev = pd.concat([ce.subastas(ses, elegibles, falso), ce.fed(pd.DataFrame({"fecha": [str(d) for d in fed], "r": 0.0}), fed, ses)],
                   ignore_index=True)
    if ev.empty:
        return ev
    limite = ses[min(len(ses) - 1, ses.index(hoy) + HORIZONTE)] if hoy in ses else hoy + timedelta(days=14)
    return ev.loc[(ev.salida >= hoy) & (ev.entrada <= limite)].assign(r=np.nan).reset_index(drop=True)


def decidir(ev: pd.DataFrame, cc: dict[str, pd.Series], m: ce.Meta | None) -> pd.DataFrame:
    if ev.empty:
        return ev
    if m is None:
        return ev.assign(fuerza_control=1.0, fuerza=np.nan, porque="Sin calibración de LAB-62")
    cierres = {a: cc.get(a, pd.Series(dtype=float)) for a in ev.activo.unique()}
    x = ce.contexto(ev, cierres).assign(es_fed=lambda d: (d.tipo == "fed").astype(float), ultimo_evento=0.0)
    filas = x.to_dict("records")
    return x.assign(fuerza_control=1.0,
                    fuerza=[m.fuerza(f) if np.isfinite(f["sigma"]) else np.nan for f in filas],
                    porque=[m.porque(f) if np.isfinite(f["sigma"]) else "Historial o volatilidad insuficiente" for f in filas])


def informe(d: pd.DataFrame, hoy: date) -> str:
    lin = ["## Eventos en simulación (LAB-62)", "",
           ("El control toma cada evento completo. La Fed cubre los cuatro índices desde las 14:00 de la víspera "
            "hasta las 13:45 del anuncio. TLT cubre las cinco sesiones previas a la subasta, de cierre a cierre. "
            "En 2022–2024 el control ganó 60,8 pb por evento (p = 0,012). El filtro de fuerza no demostró una mejora "
            "(p = 0,78). La fuerza es informativa y queda sin estimar si faltan retornos diarios previos. "
            "Este calendario incluye ventanas en curso. Solo se evalúan los registros emitidos a tiempo."), ""]
    if d.empty:
        return "\n".join([*lin, f"Sin eventos en las próximas {HORIZONTE} sesiones."]) + "\n"
    lin += ["| Evento | Activo | Dirección | Entra | Sale | Control | Fuerza | Por qué |", "|---|---|---|---|---|---|---|---|"]
    for f in d.itertuples():
        que = "víspera de la Fed" if f.tipo == "fed" else "subasta del Tesoro"
        activo = "SPY, QQQ, IWM, DIA" if f.tipo == "fed" else "TLT"
        fuerza = f"{100 * f.fuerza:.0f} %" if np.isfinite(f.fuerza) else "Sin estimar"
        lin.append(f"| {que} | {activo} | {'SUBE' if f.dir > 0 else 'BAJA'} | {f.entrada} | {f.salida} | "
                   f"100 % | {fuerza} | {f.porque or 'sin contribución dominante'} |")
    return "\n".join(lin) + "\n"


def anotar(d: pd.DataFrame, hoy: date, ahora: datetime | None = None, *, corte: datetime | None = None) -> int:
    """Guardar una decisión por evento solo si aún no pasó la entrada prevista."""
    if d.empty or hoy < monitor.INICIO_VIGILANCIA:
        return 0
    hoy_mismo = d.loc[d.entrada == hoy]
    if hoy_mismo.empty:
        return 0
    cal = _horario(hoy, max(hoy, hoy_mismo.salida.max()))
    if pd.Timestamp(hoy) not in cal.index:
        return 0
    cierre = cal.at[pd.Timestamp(hoy), "market_close"]
    hora_fed = pd.Timestamp(datetime.combine(hoy, calendario.HORA_FOMC, tzinfo=calendario.NY))
    previas = {(x["tipo"], x["entrada"]) for x in map(json.loads, DECISIONES.read_text(encoding="utf-8").splitlines())} \
        if DECISIONES.exists() else set()
    nuevas = []
    for f in hoy_mismo.itertuples():
        clave = f.tipo, str(f.entrada)
        if clave in previas or f.tipo not in ("fed", "subasta") or pd.Timestamp(f.salida) not in cal.index:
            continue
        limite = hora_fed if f.tipo == "fed" else cierre
        if f.tipo == "fed":
            salida = pd.Timestamp(datetime.combine(f.salida, calendario.HORA_FOMC, tzinfo=calendario.NY)) - intradia.VELA
            if cierre < limite or cal.at[pd.Timestamp(f.salida), "market_close"] < salida:
                continue
        sello = _ny(ahora or _ahora())
        if sello.date() != hoy or sello > limite or (corte is not None and sello < _ny(corte)):
            continue
        nuevas.append({"tipo": f.tipo, "activo": f.activo, "activos": list(INDICES) if f.tipo == "fed" else [f.activo],
                       "dir": int(f.dir), "entrada": str(f.entrada), "salida": str(f.salida),
                       "fuerza_control": 1.0, "fuerza": round(float(f.fuerza), 4) if np.isfinite(f.fuerza) else None,
                       "porque": f.porque, "hecho_en": sello.isoformat(), "limite": limite.isoformat()})
        previas.add(clave)
    if nuevas:
        DECISIONES.parent.mkdir(exist_ok=True)
        with DECISIONES.open("a", encoding="utf-8") as h:
            h.writelines(json.dumps(n, ensure_ascii=False, allow_nan=False) + "\n" for n in nuevas)
    return len(nuevas)


def seccion(registrar: bool = False, ahora: datetime | None = None) -> str:
    corte = ahora or _ahora()
    hoy = _ny(corte).date()
    m = ce.Meta.de_dict(json.loads(ESTADO.read_text(encoding="utf-8"))) if ESTADO.exists() else None
    ses = sesiones(hoy - timedelta(days=30), hoy + timedelta(days=40))
    lineas = SUBASTAS.read_text(encoding="utf-8").splitlines() if SUBASTAS.exists() else []
    sub = subastas_vistas([json.loads(x) for x in lineas if x.strip()], corte)
    ev = proximos(hoy, ses, sub, calendario.proximas())
    # Antes de 61 cierres no pueden existir los 60 retornos que requiere ce.contexto.
    posible = m is not None and hoy >= monitor.INICIO_VIGILANCIA + timedelta(days=61)
    cc = cierres_diarios(ahora=corte) if posible and not ev.empty else {}
    d = decidir(ev, cc, m)
    if registrar and not d.empty:
        anotar(d, hoy, ahora, corte=corte)
    return informe(d, hoy)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    print(seccion("--registrar" in sys.argv))


if __name__ == "__main__":
    main()
