"""Seguidor de tendencia intradía en sombra (tras LAB-67 y LAB-68, L61–L62): la «zona de ruido» solo en índice y
tecnología (SPY, QQQ, XLK), donde las dos pruebas con el pasado coincidieron. No pasó su prueba: aquí se juntan
evidencias en vivo, sin mandar órdenes.

En cada corrida de la sesión anota, la primera vez que la ve, cada decisión (entra/sale al cierre de una vela de
:00 o :30) con la hora en que se vio. Tras el cierre califica cada día dos veces:
- «ideal»: ejecutando en la apertura de la vela siguiente (como el laboratorio);
- «real»: simula las decisiones archivadas, cada una en la primera apertura SIP disponible tras verla.
  Un cambio de señal entre IEX y SIP no reescribe el voto. Un registro ambiguo se excluye de la comparación.

  uv run python -m herramientas.tendencia_vivo"""

from __future__ import annotations

import json
import os
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab39 import costo
from probable import intradia, monitor
from probable import zona_ruido as zr

RAIZ = Path(__file__).resolve().parents[1]
ACTIVOS = ("SPY", "QQQ", "XLK")
ARCHIVO = RAIZ / "salidas" / "tendencia_vivo.jsonl"
INFORME = RAIZ / "coordinacion" / "Tendencia.md"
INICIO = "2026-12-21"  # primera sesión que cuenta (tras fusionar este código)
RETRASO = timedelta(minutes=20)  # SIP gratis: lo último disponible (hoy se completa con IEX en tiempo real)


def _ahora() -> datetime:
    return datetime.now(UTC)


def _leer() -> list[dict]:
    if not ARCHIVO.exists():
        return []
    return [json.loads(x) for x in ARCHIVO.read_text(encoding="utf-8").splitlines() if x.strip()]


def intervalo_sip(ahora: datetime) -> tuple[datetime, datetime]:
    """La ventana móvil nunca cruza la reserva durante el arranque en vivo."""
    if ahora.tzinfo is None:
        raise ValueError("Se requiere un reloj con zona")
    fin = ahora.astimezone(UTC) - RETRASO
    vigilancia = pd.Timestamp(monitor.INICIO_VIGILANCIA, tz=intradia.ZONA).tz_convert(UTC).to_pydatetime()
    inicio = max(vigilancia, fin - timedelta(days=40))
    if inicio >= fin:
        raise ValueError("Sin barras de vigilancia disponibles")
    return inicio, fin


def descargar(ahora: datetime) -> pd.DataFrame:
    inicio, fin = intervalo_sip(ahora)
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
    from dotenv import load_dotenv

    from herramientas.red import reintentar
    load_dotenv(RAIZ / ".env")
    cliente = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    pedido = StockBarsRequest(symbol_or_symbols=list(ACTIVOS), timeframe=TimeFrame(15, TimeFrameUnit.Minute),
                              start=inicio, end=fin, feed=DataFeed.SIP, adjustment=Adjustment.ALL)
    b = reintentar(lambda: cliente.get_stock_bars(pedido)).df.reset_index()
    t = pd.to_datetime(b.timestamp, utc=True)
    b = b.loc[(t >= inicio) & (t + intradia.VELA <= fin)]
    # Hoy con IEX (gratis y en tiempo real): sin esto cada decisión se vería ~45 min tarde y, según LAB-67b, con
    # 45 min de retraso la ventaja de SPY desaparece. La historia (zona de ruido) sigue saliendo de SIP.
    hoy = pd.Timestamp(ahora).tz_convert(intradia.ZONA).normalize()
    try:
        iex = StockBarsRequest(symbol_or_symbols=list(ACTIVOS), timeframe=TimeFrame(15, TimeFrameUnit.Minute),
                               start=hoy.tz_convert(UTC).to_pydatetime(), end=ahora, feed=DataFeed.IEX,
                               adjustment=Adjustment.ALL)
        h = reintentar(lambda: cliente.get_stock_bars(iex)).df.reset_index()
        t = pd.to_datetime(h.timestamp, utc=True)
        h = h.loc[(t >= hoy) & (t + intradia.VELA <= ahora)]
    except Exception as e:  # noqa: BLE001 — sin IEX se queda con SIP retrasado (la nota «real» lo refleja)
        print(f"tendencia_vivo: IEX no disponible ({e})", flush=True)
        return b.assign(fuente="SIP")
    return combinar(b, h, hoy)


def combinar(sip: pd.DataFrame, iex: pd.DataFrame, hoy: pd.Timestamp) -> pd.DataFrame:
    """Días previos de SIP; el día de hoy de IEX si trae más velas que SIP."""
    sip = sip.assign(fuente="SIP")
    if iex.empty:
        return sip
    iex = iex.assign(fuente="IEX")
    de_hoy = pd.to_datetime(sip.timestamp, utc=True) >= hoy.tz_convert(UTC)
    partes = []
    for a in ACTIVOS:
        s, i = sip.loc[(sip.symbol == a) & de_hoy], iex.loc[iex.symbol == a]
        partes.append(i if len(i) > len(s) else s)
    return pd.concat([sip.loc[~de_hoy], *partes], ignore_index=True)


def hora_vela(fecha, k: int) -> pd.Timestamp:
    """Cierre de la vela k (hora de Nueva York) de esa fecha."""
    return (pd.Timestamp(fecha).tz_localize(intradia.ZONA) + pd.Timedelta(minutes=9 * 60 + 30 + 15 * (k + 1)))


def anotar(barras: pd.DataFrame, previas: list[dict], ahora: datetime) -> list[dict]:
    """Nuevas decisiones (las de hoy y las que no se hubieran visto antes), con la hora en que se vieron."""
    vistas = {(r["activo"], r["fecha"], r["vela"]) for r in previas if r.get("clase") == "decision"}
    cerradas = {(r["activo"], r["fecha"]) for r in previas if r.get("clase") == "dia"}
    nuevas = []
    for a in ACTIVOS:
        b = barras.loc[barras.symbol == a]
        if b.empty:
            continue
        m = zr.matrices(b, parciales=True)
        arriba, abajo = zr.bordes(m)
        for d in range(max(len(m["c"]) - 2, 0), len(m["c"])):
            fecha = str(m["fechas"][d].date())
            if fecha < INICIO or (a, fecha) in cerradas or not np.isfinite(arriba[d, 1]):
                continue
            fuente = "SIP"
            if "fuente" in b:
                dia = pd.to_datetime(b.timestamp, utc=True).dt.tz_convert(intradia.ZONA).dt.date
                fuente = b.loc[dia == m["fechas"][d].date(), "fuente"].iloc[0]
            for k, tipo, signo in zr.eventos(m, d, arriba, abajo):
                if (a, fecha, k) in vistas or hora_vela(fecha, k) > ahora:
                    continue
                nuevas.append({"clase": "decision", "activo": a, "fecha": fecha, "vela": k,
                               "hora_ny": hora_vela(fecha, k).strftime("%H:%M"), "tipo": tipo, "dir": signo,
                               "cierre": round(float(m["c"][d, k]), 4), "borde_arriba": round(float(arriba[d, k]), 4),
                               "borde_abajo": round(float(abajo[d, k]), 4), "vwap": round(float(m["vwap"][d, k]), 4),
                               "fuente": fuente, "visto": ahora.isoformat()})
    return nuevas


def _observadas(fecha: str, filas: list[dict], precios: np.ndarray) -> tuple[list[tuple], dict]:
    """Reconstruye solo las decisiones archivadas que aún tenían una apertura disponible."""
    aperturas = pd.date_range(hora_vela(fecha, -1), periods=zr.VELAS, freq="15min")
    eventos, ejecucion = [], {}
    posicion = 0
    anterior = aperturas[0]
    ultima_apertura = -1
    for r in filas:
        k, tipo, signo = r.get("vela"), r.get("tipo"), r.get("dir")
        if (type(k) is not int or k not in zr.MIRAR or tipo not in ("entra", "sale")
                or type(signo) is not int or signo not in (-1, 1)):
            raise ValueError("Decisión fuera de la regla")
        try:
            visto = pd.Timestamp(r.get("visto"))
        except (TypeError, ValueError, OverflowError):
            raise ValueError("Sello inválido") from None
        if visto.tzinfo is None or visto < aperturas[k + 1] or visto < anterior:
            raise ValueError("Sello sin zona, anticipado o fuera de orden")
        anterior = visto
        j = aperturas.searchsorted(visto)
        if j == zr.VELAS:
            continue  # La última apertura ya pasó. Si había posición, vence al cierre.
        if j <= ultima_apertura:
            raise ValueError("Varias decisiones para la misma apertura")
        ultima_apertura = j
        if eventos and k <= eventos[-1][0]:
            raise ValueError("Vela duplicada o fuera de orden")
        if (tipo == "entra" and posicion) or (tipo == "sale" and posicion != signo):
            raise ValueError("Secuencia de entradas y salidas incompatible")
        posicion = signo if tipo == "entra" else 0
        eventos.append((k, tipo, signo))
        ejecucion[k] = float(precios[j])
    return eventos, ejecucion


def calificar(barras: pd.DataFrame, registro: list[dict]) -> list[dict]:
    """Solo califica jornadas SIP completas. La historia IEX provisional queda pendiente."""
    if "fuente" in barras:
        barras = barras.loc[barras.fuente == "SIP"]
    hechos = {(r["activo"], r["fecha"]) for r in registro if r.get("clase") == "dia"}
    notas = []
    for a in ACTIVOS:
        b = barras.loc[barras.symbol == a]
        if b.empty:
            continue
        m = zr.matrices(b)
        arriba, abajo = zr.bordes(m)
        instantes = pd.to_datetime(b.timestamp, utc=True).dt.tz_convert(intradia.ZONA)
        for d, f in enumerate(m["fechas"]):
            fecha = str(f.date())
            if fecha < INICIO or (a, fecha) in hechos or not np.isfinite(arriba[d, 1]):
                continue
            inicio = hora_vela(fecha, -1)
            sesion = instantes.loc[(instantes >= inicio) & (instantes < hora_vela(fecha, zr.VELAS - 1))]
            precios = np.r_[m["o"][d], m["c"][d]]
            if (len(sesion) != zr.VELAS or not sesion.is_unique or not sesion.eq(sesion.dt.floor("15min")).all()
                    or not np.isfinite(precios).all() or (precios <= 0).any()):
                continue  # Esperar una sesión inequívoca en vez de promediar velas duplicadas.
            ev = zr.eventos(m, d, arriba, abajo)
            filas = [r for r in registro if r.get("clase") == "decision" and r["activo"] == a and r["fecha"] == fecha]
            c = costo(a)
            ideal, n = zr.resultado(m["o"][d], m["c"][d, -1], ev, c)
            nota = {"clase": "dia", "activo": a, "fecha": fecha, "ops": n, "decisiones": len(ev),
                    "ideal_pb": round(1e4 * ideal, 2), "registradas": len(filas)}
            try:
                observadas, aperturas = _observadas(fecha, filas, m["o"][d])
            except ValueError as exc:
                nota.update(ops_real=None, real_pb=None, vistas=None, aviso_real=str(exc))
            else:
                real, n_real = zr.resultado(m["o"][d], m["c"][d, -1], observadas, c, aperturas.get)
                nota.update(ops_real=n_real, real_pb=round(1e4 * real, 2),
                            vistas=len(set(ev).intersection(observadas)), ejecutables=len(observadas))
            notas.append(nota)
    return notas


def estado_hoy(barras: pd.DataFrame) -> list[str]:
    L = ["| activo | posición | desde (NY) | stop o bordes ahora |", "|---|---|---|---|"]
    for a in ACTIVOS:
        b = barras.loc[barras.symbol == a]
        if b.empty:
            L.append(f"| {a} | sin datos | | |")
            continue
        m = zr.matrices(b, parciales=True)
        d = len(m["c"]) - 1
        arriba, abajo = zr.bordes(m)
        if not np.isfinite(arriba[d, 1]):
            L.append(f"| {a} | sin historia suficiente | | |")
            continue
        if m["completo"][d]:
            L.append(f"| {a} | sin posición (sesión cerrada) | | |")
            continue
        ev = zr.eventos(m, d, arriba, abajo)
        k = int(np.nanmax(np.where(np.isfinite(m["c"][d]), np.arange(zr.VELAS), -1)))
        pos = ev[-1][2] if ev and ev[-1][1] == "entra" else 0
        if pos:
            stop = max(arriba[d, k], m["vwap"][d, k]) if pos > 0 else min(abajo[d, k], m["vwap"][d, k])
            L.append(f"| {a} | {'COMPRA' if pos > 0 else 'VENTA EN CORTO'} | {hora_vela(m['fechas'][d], ev[-1][0]):%H:%M} | "
                     f"stop {stop:.2f} |")
        else:
            L.append(f"| {a} | espera | | compra si cierra > {arriba[d, k]:.2f}; vende si < {abajo[d, k]:.2f} |")
    return L


def informe(registro: list[dict], barras: pd.DataFrame, ahora: datetime) -> str:
    dias = pd.DataFrame([r for r in registro if r.get("clase") == "dia"])
    L = ["# Tendencia intradía en sombra (zona de ruido en SPY, QQQ y XLK)", "",
         (f"Actualizado: {pd.Timestamp(ahora).tz_convert(intradia.ZONA):%Y-%m-%d %H:%M} NY. Solo simulación: no manda órdenes. "
         "No pasó su prueba con el pasado (LAB-67/68): aquí se mide en vivo si la tendencia dentro del día del índice "
         "y la tecnología existe y si sobrevive al retraso de los datos gratis."), "", "## Ahora", "", *estado_hoy(barras), ""]
    L += [("La posición mostrada procede de las últimas velas. «Ideal» reconstruye señales y precios de SIP. "
          "«Real» simula las decisiones archivadas con el retraso de observación y precios SIP. "
          "La diferencia también incluye discrepancias de señal entre fuentes."), ""]
    if not dias.empty:
        for f in dias.loc[dias.real_pb.isna()].itertuples():
            L += [f"- {f.activo} {f.fecha} excluido del contraste. {f.aviso_real}."]
        dias = dias.dropna(subset=["real_pb"])
    if dias.empty:
        L += ["Sin días comparables desde el " + INICIO + "."]
    else:
        L += ["## Desde el " + INICIO, "", ("| activo | días | operaciones ideal / real | ideal pb/día | real pb/día | ideal acumulado pb | "
              "real acumulado pb | coincidencias ejecutables / decisiones ideales |"), "|---|---|---|---|---|---|---|---|"]
        for a, g in dias.groupby("activo"):
            L.append(f"| {a} | {len(g)} | {int(g.ops.sum())} / {int(g.ops_real.sum())} | {g.ideal_pb.mean():+.1f} | {g.real_pb.mean():+.1f} | "
                     f"{g.ideal_pb.sum():+.0f} | {g.real_pb.sum():+.0f} | {int(g.vistas.sum())}/{int(g.decisiones.sum())} |")
        todos = dias.groupby("fecha").activo.agg(lambda x: len(x) == len(ACTIVOS) and set(x) == set(ACTIVOS))
        t = dias.groupby("fecha")[["ideal_pb", "real_pb"]].mean().loc[todos]
        if t.empty:
            return "\n".join([*L, "", "Sin fechas comparables de los tres activos.", ""])
        L += ["", (f"Cartera de los 3 (igual peso): {len(t)} días, ideal {t.ideal_pb.mean():+.1f} pb/día, real "
              f"{t.real_pb.mean():+.1f} pb/día. Referencia de 2022–2024 en el laboratorio: SPY +2,2, QQQ +4,4, "
              "XLK +4,0 pb/día (ideal). Para tomarla en serio hacen falta ≥ 60 sesiones con «real» > 0.")]
    return "\n".join(L) + "\n"


def _guardar(filas: list[dict]) -> None:
    """Sella al escribir después de calcular. Se persisten decisiones antes de juzgarlas."""
    if not filas:
        return
    ARCHIVO.parent.mkdir(parents=True, exist_ok=True)
    with ARCHIVO.open("a", encoding="utf-8") as f:
        for r in filas:
            if r["clase"] == "decision":
                r["visto"] = _ahora().isoformat()
            f.write(json.dumps(r, ensure_ascii=False, allow_nan=False) + "\n")
        f.flush()
        os.fsync(f.fileno())


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    barras = descargar(_ahora())
    registro = _leer()
    nuevas = anotar(barras, registro, _ahora())
    _guardar(nuevas)
    registro += nuevas
    notas = calificar(barras, registro)
    _guardar(notas)
    registro += notas
    INFORME.write_text(informe(registro, barras, _ahora()), encoding="utf-8")
    print(f"tendencia_vivo: {len(nuevas)} decisiones nuevas, {len(notas)} días calificados", flush=True)


if __name__ == "__main__":
    main()
