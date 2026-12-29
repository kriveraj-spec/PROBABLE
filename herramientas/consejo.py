"""El consejo de PROBABLE (probable/consejo.py) en la nube, dentro de la tanda nocturna del experimentador.

    uv run python -m herramientas.consejo decidir      # de madrugada, antes de abrir: pesa, decide y anota
    uv run python -m herramientas.consejo avisar       # ¿alguna merece dinero de Rivera? (investigacion/AVISO_ESTE_SI.md)
    uv run python -m herramientas.consejo revisar      # al entrar y mientras sigue abierta: mira los plazos y lo anota
    uv run python -m herramientas.consejo calificar    # después: califica lo anotado con precios reales
    uv run python -m herramientas.consejo pesos        # solo muestra cuánto pesa cada pieza

Escribe salidas/consejo.jsonl (solo agregar) y coordinacion/Consejo.md. No manda órdenes ni cambia ningún libro.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path

from probable import aviso as av
from probable import consejo as co
from probable import sombra_mente as sm

RAIZ = Path(__file__).resolve().parents[1]
REGISTRO = RAIZ / "salidas" / "consejo.jsonl"
INFORME = RAIZ / "coordinacion" / "Consejo.md"
AVISOS, AVISO = RAIZ / "salidas" / "avisos.jsonl", RAIZ / "coordinacion" / "Aviso.md"
ANOTA_DIAS = 7  # se anota la semana que viene; lo demás solo se muestra


def _agregar(filas: list[dict]) -> None:
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    with REGISTRO.open("a", encoding="utf-8") as f:
        for r in filas:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def cierres_nyse(desde: date, hasta: date) -> dict[str, time]:
    """Hora de cierre de cada sesión en Nueva York (13:00 en los días cortos)."""
    import pandas_market_calendars as mcal
    h = mcal.get_calendar("NYSE").schedule(start_date=desde, end_date=hasta)
    return {d.date().isoformat(): c.tz_convert(co.NY).time() for d, c in h["market_close"].items()}


def _agenda(piezas: list[dict], hoy: date) -> list[dict]:
    ses = sm.sesiones_nyse((hoy - timedelta(days=70)).replace(day=1), hoy + timedelta(days=75))
    return co.agenda(piezas, ses, sm.calendarios_futuros(ses), hoy, hoy + timedelta(days=14))


def _informe(piezas: list[dict], voces: list[dict], ahora: datetime) -> None:
    regs = sm.leer(REGISTRO)
    INFORME.parent.mkdir(parents=True, exist_ok=True)
    INFORME.write_text(co.informe(piezas, co.pesos(piezas, regs), voces, regs, ahora), encoding="utf-8")


def decidir(ahora: datetime) -> list[dict]:
    piezas, regs = co.leer_piezas(), sm.leer(REGISTRO)
    hoy = ahora.astimezone(co.NY).date()
    voces = _agenda(piezas, hoy)
    limite = (hoy + timedelta(days=ANOTA_DIAS)).isoformat()
    ya = {r["clave"] for r in regs if r["tipo"] == "decision"}
    nuevas = co.decidir([v for v in voces if v["entrada"] <= limite], co.pesos(piezas, regs), ahora, ya,
                        cierres_nyse(hoy, hoy + timedelta(days=ANOTA_DIAS)))
    _agregar(nuevas)
    _informe(piezas, voces, ahora)
    print(f"Consejo: {len(nuevas)} decisión(es) nuevas, {sum(d['accion'] == 'APOSTAR' for d in nuevas)} con apuesta")
    return nuevas


def avisar(ahora: datetime) -> list[dict]:
    """¿Alguna señal que viene merece que Rivera piense en ponerle dinero suyo? (investigacion/AVISO_ESTE_SI.md). Sin órdenes."""
    piezas, regs, hechos = co.leer_piezas(), sm.leer(REGISTRO), sm.leer(AVISOS)
    hoy = ahora.astimezone(co.NY).date()
    w = co.pesos(piezas, regs)
    nuevos = av.avisos(piezas, w, regs, _agenda(piezas, hoy), ahora, {a["clave"] for a in hechos}, cierres_nyse(hoy, hoy + timedelta(days=14)))
    if nuevos:
        AVISOS.parent.mkdir(parents=True, exist_ok=True)
        with AVISOS.open("a", encoding="utf-8") as f:
            f.writelines(json.dumps(a, ensure_ascii=False) + "\n" for a in nuevos)
    AVISO.parent.mkdir(parents=True, exist_ok=True)
    AVISO.write_text(av.informe(piezas, w, regs, [a for a in hechos + nuevos if a["entrada"] >= hoy.isoformat()]), encoding="utf-8")
    print(f"Aviso «este sí»: {len(nuevos)} nuevo(s)")
    return nuevos


def precios_alpaca(ahora: datetime):
    """precio(activo, sesión, hora) con SIP: cierre diario ajustado, o apertura de la vela de 15 min que empieza a esa
    hora. Solo sirve para calificar lo ya anotado."""
    from functools import lru_cache

    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
    cliente = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    hoy = ahora.astimezone(co.NY).date()

    @lru_cache(None)
    def diario(a: str) -> dict:
        b = cliente.get_stock_bars(StockBarsRequest(
            symbol_or_symbols=a, timeframe=TimeFrame.Day, start=ahora - timedelta(days=200),
            end=datetime.combine(hoy, time(0), co.NY), feed=DataFeed.SIP, adjustment=Adjustment.ALL)).data.get(a, [])
        return {d: x.close for x in b if (d := x.timestamp.astimezone(co.NY).date()) < hoy}  # `end` es inclusivo

    def precio(a: str, d: date, hora: str) -> float | None:
        if hora == "cierre":
            return diario(a).get(d)
        t = datetime.combine(d, time.fromisoformat(hora), co.NY)
        b = cliente.get_stock_bars(StockBarsRequest(
            symbol_or_symbols=a, timeframe=TimeFrame(15, TimeFrameUnit.Minute), start=t, end=t + timedelta(minutes=14),
            feed=DataFeed.SIP, adjustment=Adjustment.ALL)).data.get(a, [])
        return next((x.open for x in b if x.timestamp == t), None)
    return precio


def diarias_alpaca(activos: list[str], ahora: datetime) -> dict:
    """Barras diarias SIP ya cerradas (hasta ayer) de cada activo, para mirar día, semana y mes."""
    import pandas as pd
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame
    cliente = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    hoy = ahora.astimezone(co.NY).date()
    b = cliente.get_stock_bars(StockBarsRequest(
        symbol_or_symbols=activos, timeframe=TimeFrame.Day, start=ahora - timedelta(days=600),
        end=datetime.combine(hoy, time(0), co.NY), feed=DataFeed.SIP, adjustment=Adjustment.ALL)).data
    return {a: pd.DataFrame([{"fecha": x.timestamp.astimezone(co.NY).date(), "high": x.high, "low": x.low, "close": x.close}
                             for x in v if x.timestamp.astimezone(co.NY).date() < hoy]) for a, v in b.items()}


def revisar(ahora: datetime, diarias_fn=diarias_alpaca) -> list[dict]:
    regs = sm.leer(REGISTRO)
    hoy = ahora.astimezone(co.NY).date()
    tocan = [r for r in regs if r["tipo"] == "decision" and r["entrada"] <= hoy.isoformat() <= r["salida"]]
    nuevas = []
    if tocan and cierres_nyse(hoy, hoy):  # solo en días con mercado
        activos = sorted({a for r in tocan for a in (r["regla"].get("patas") or [x for p in r["regla"]["pares"] for x in p])})
        nuevas = co.revisar(tocan, regs, diarias_fn(activos, ahora), ahora, cierres_nyse(hoy, hoy))
        _agregar(nuevas)
    print(f"Consejo: {len(nuevas)} revisión(es) de plazos")
    return nuevas


def calificar(ahora: datetime, precio_fn=precios_alpaca) -> list[dict]:
    from herramientas.lab39 import costo
    regs = sm.leer(REGISTRO)
    hechas = {r["clave"] for r in regs if r["tipo"] == "calificada"}
    hoy = ahora.astimezone(co.NY).date()
    listas = [r for r in regs if r["tipo"] == "decision" and r["clave"] not in hechas
              and date.fromisoformat(r["salida"]) < hoy]
    piezas = co.leer_piezas()
    if listas:
        ses = sm.sesiones_nyse(min(date.fromisoformat(r["entrada"]) for r in listas) - timedelta(days=100), hoy)
        precio = precio_fn(ahora)
        nuevas = [{**co.calificar({**co.aplicar_freno(r, regs), "lados": co.lados_definitivos(r["clave"], regs)}, ses, precio, costo), "calificada_en": hoy.isoformat()} for r in listas]
        # Sin datos se reintenta otra noche, hasta 10 días después de la salida.
        nuevas = [n for n, r in zip(nuevas, listas, strict=True)
                  if n["resultado"] != "sin datos" or (hoy - date.fromisoformat(r["salida"])).days > 10]
        _agregar(nuevas)
    else:
        nuevas = []
    _informe(piezas, _agenda(piezas, hoy), ahora)
    print(f"Consejo: {len(nuevas)} decisión(es) calificadas")
    return nuevas


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("decidir", "avisar", "revisar", "calificar", "pesos"))
    cmd = ap.parse_args().cmd
    ahora = datetime.now(UTC)
    if cmd == "decidir":
        decidir(ahora)
    elif cmd == "avisar":
        avisar(ahora)
    elif cmd == "revisar":
        revisar(ahora)
    elif cmd == "calificar":
        calificar(ahora)
    else:
        piezas, regs = co.leer_piezas(), sm.leer(REGISTRO)
        print(co.informe(piezas, co.pesos(piezas, regs), _agenda(piezas, ahora.astimezone(co.NY).date()), regs, ahora))


if __name__ == "__main__":
    main()
