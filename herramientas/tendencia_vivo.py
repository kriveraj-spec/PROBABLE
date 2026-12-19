"""Seguidor de tendencia intradía en sombra (tras LAB-67 y LAB-68, L61–L62): la «zona de ruido» solo en índice y
tecnología (SPY, QQQ, XLK), donde las dos pruebas con el pasado coincidieron. No pasó su prueba: aquí se juntan
evidencias en vivo, sin mandar órdenes.

En cada corrida de la sesión anota, la primera vez que la ve, cada decisión (entra/sale al cierre de una vela de
:00 o :30) con la hora en que se vio. Tras el cierre califica cada día dos veces:
- «ideal»: ejecutando en la apertura de la vela siguiente (como el laboratorio);
- «real»: ejecutando en la primera vela que empieza después de haberla visto (hoy se decide con velas IEX en tiempo
  real; la historia y la nota «ideal» usan SIP).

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
from probable import intradia
from probable import zona_ruido as zr

RAIZ = Path(__file__).resolve().parents[1]
ACTIVOS = ("SPY", "QQQ", "XLK")
ARCHIVO = RAIZ / "salidas" / "tendencia_vivo.jsonl"
INFORME = RAIZ / "coordinacion" / "Tendencia.md"
INICIO = "2026-12-21"  # primera sesión que cuenta (tras fusionar este código)
RETRASO = timedelta(minutes=20)  # SIP gratis: lo último disponible (hoy se completa con IEX en tiempo real)


def _leer() -> list[dict]:
    if not ARCHIVO.exists():
        return []
    return [json.loads(x) for x in ARCHIVO.read_text(encoding="utf-8").splitlines() if x.strip()]


def descargar(ahora: datetime) -> pd.DataFrame:
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
    from dotenv import load_dotenv

    from herramientas.red import reintentar
    load_dotenv(RAIZ / ".env")
    fin = ahora - RETRASO
    cliente = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    pedido = StockBarsRequest(symbol_or_symbols=list(ACTIVOS), timeframe=TimeFrame(15, TimeFrameUnit.Minute),
                              start=fin - timedelta(days=40), end=fin, feed=DataFeed.SIP, adjustment=Adjustment.ALL)
    b = reintentar(lambda: cliente.get_stock_bars(pedido)).df.reset_index()
    b = b.loc[pd.to_datetime(b.timestamp, utc=True) + timedelta(minutes=15) <= pd.Timestamp(fin)]
    # Hoy con IEX (gratis y en tiempo real): sin esto cada decisión se vería ~45 min tarde y, según LAB-67b, con
    # 45 min de retraso la ventaja de SPY desaparece. La historia (zona de ruido) sigue saliendo de SIP.
    hoy = pd.Timestamp(ahora).tz_convert(intradia.ZONA).normalize()
    try:
        iex = StockBarsRequest(symbol_or_symbols=list(ACTIVOS), timeframe=TimeFrame(15, TimeFrameUnit.Minute),
                               start=hoy.tz_convert(UTC).to_pydatetime(), end=ahora, feed=DataFeed.IEX,
                               adjustment=Adjustment.ALL)
        h = reintentar(lambda: cliente.get_stock_bars(iex)).df.reset_index()
        h = h.loc[pd.to_datetime(h.timestamp, utc=True) + timedelta(minutes=15) <= pd.Timestamp(ahora)]
    except Exception as e:  # noqa: BLE001 — sin IEX se queda con SIP retrasado (la nota «real» lo refleja)
        print(f"tendencia_vivo: IEX no disponible ({e})", flush=True)
        return b
    return combinar(b, h, hoy)


def combinar(sip: pd.DataFrame, iex: pd.DataFrame, hoy: pd.Timestamp) -> pd.DataFrame:
    """Días previos de SIP; el día de hoy de IEX si trae más velas que SIP."""
    if iex.empty:
        return sip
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
    vistas = {(r["activo"], r["fecha"], r["vela"], r["tipo"]) for r in previas if r.get("clase") == "decision"}
    nuevas = []
    for a in ACTIVOS:
        b = barras.loc[barras.symbol == a]
        if b.empty:
            continue
        m = zr.matrices(b, parciales=True)
        arriba, abajo = zr.bordes(m)
        for d in range(max(len(m["c"]) - 2, 0), len(m["c"])):
            fecha = str(m["fechas"][d].date())
            if fecha < INICIO or not np.isfinite(arriba[d, 1]):
                continue
            for k, tipo, signo in zr.eventos(m, d, arriba, abajo):
                if (a, fecha, k, tipo) in vistas:
                    continue
                nuevas.append({"clase": "decision", "activo": a, "fecha": fecha, "vela": k,
                               "hora_ny": hora_vela(fecha, k).strftime("%H:%M"), "tipo": tipo, "dir": signo,
                               "cierre": round(float(m["c"][d, k]), 4), "borde_arriba": round(float(arriba[d, k]), 4),
                               "borde_abajo": round(float(abajo[d, k]), 4), "vwap": round(float(m["vwap"][d, k]), 4),
                               "visto": ahora.isoformat(timespec="seconds")})
    return nuevas


def calificar(barras: pd.DataFrame, registro: list[dict]) -> list[dict]:
    """Días completos aún sin nota: resultado ideal y real (con el retraso con que se vio cada decisión)."""
    hechos = {(r["activo"], r["fecha"]) for r in registro if r.get("clase") == "dia"}
    notas = []
    for a in ACTIVOS:
        b = barras.loc[barras.symbol == a]
        if b.empty:
            continue
        m = zr.matrices(b)
        arriba, abajo = zr.bordes(m)
        inicios = [hora_vela(f, -1) for f in m["fechas"]]
        for d, f in enumerate(m["fechas"]):
            fecha = str(f.date())
            if fecha < INICIO or (a, fecha) in hechos or not np.isfinite(arriba[d, 1]):
                continue
            ev = zr.eventos(m, d, arriba, abajo)
            vistos = {(r["vela"], r["tipo"]): pd.Timestamp(r["visto"]) for r in registro
                      if r.get("clase") == "decision" and r["activo"] == a and r["fecha"] == fecha}

            def real(k: int, d: int = d, vistos: dict = vistos, ev: list = ev, m: dict = m,
                     inicios: list = inicios) -> float | None:
                tipo = next(t for kk, t, _ in ev if kk == k)
                v = vistos.get((k, tipo))
                if v is None:
                    return None
                # primera vela que empieza cuando la decisión ya se conocía
                for j in range(k + 1, zr.VELAS):
                    if inicios[d] + pd.Timedelta(minutes=15 * j) >= v:
                        return float(m["o"][d, j])
                return None

            c = costo(a)
            ideal, n = zr.resultado(m["o"][d], m["c"][d, -1], ev, c)
            con_retraso, n_real = zr.resultado(m["o"][d], m["c"][d, -1], ev, c, real)
            notas.append({"clase": "dia", "activo": a, "fecha": fecha, "ops": n, "ops_real": n_real,
                          "decisiones": len(ev), "vistas": sum((k, t) in vistos for k, t, _ in ev),
                          "ideal_pb": round(1e4 * ideal, 2), "real_pb": round(1e4 * con_retraso, 2)})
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
        if not np.isfinite(arriba[d, 1]) or m["completo"][d]:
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
    if dias.empty:
        L += ["Aún no hay días calificados (empieza el " + INICIO + ")."]
    else:
        L += ["## Desde el " + INICIO, "", ("| activo | días | operaciones | ideal pb/día | real pb/día | ideal acumulado pb | "
              "real acumulado pb | decisiones vistas |"), "|---|---|---|---|---|---|---|---|"]
        for a, g in dias.groupby("activo"):
            L.append(f"| {a} | {len(g)} | {int(g.ops.sum())} | {g.ideal_pb.mean():+.1f} | {g.real_pb.mean():+.1f} | "
                     f"{g.ideal_pb.sum():+.0f} | {g.real_pb.sum():+.0f} | {int(g.vistas.sum())}/{int(g.decisiones.sum())} |")
        t = dias.groupby("fecha")[["ideal_pb", "real_pb"]].mean()
        L += ["", (f"Cartera de los 3 (igual peso): {len(t)} días, ideal {t.ideal_pb.mean():+.1f} pb/día, real "
              f"{t.real_pb.mean():+.1f} pb/día. Referencia de 2022–2024 en el laboratorio: SPY +2,2, QQQ +4,4, "
              "XLK +4,0 pb/día (ideal). Para tomarla en serio hacen falta ≥ 60 sesiones con «real» > 0.")]
    return "\n".join(L) + "\n"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ahora = datetime.now(UTC)
    barras = descargar(ahora)
    registro = _leer()
    nuevas = anotar(barras, registro, ahora)
    registro += nuevas
    notas = calificar(barras, registro)
    registro += notas
    if nuevas or notas:
        ARCHIVO.parent.mkdir(parents=True, exist_ok=True)
        with ARCHIVO.open("a", encoding="utf-8") as f:
            for r in nuevas + notas:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    INFORME.write_text(informe(registro, barras, ahora), encoding="utf-8")
    print(f"tendencia_vivo: {len(nuevas)} decisiones nuevas, {len(notas)} días calificados", flush=True)


if __name__ == "__main__":
    main()
