"""Lectura por plazos y plan de los 79 activos, cada madrugada (probable/lectura.py y probable/plan.py). Solo lee precios.

    uv run python -m herramientas.lectura anotar

Deja en la rama experimentador salidas/lectura.json, que usa la decisión de trader, y salidas/planes.jsonl: cada plan antes de
la sesión y, 10 sesiones después, si tocó primero el objetivo o el stop. Opción `lectura` del laboratorio: lo mismo
sin guardar nada, para comprobarlo con precios reales."""

from __future__ import annotations

import json
import os
import sys
import time as reloj
from datetime import UTC, datetime, time, timedelta
from pathlib import Path

import pandas as pd

from probable import dias, mente, plan
from probable import lectura as le

SALIDA = Path(__file__).resolve().parents[1] / "salidas" / "lectura.json"
PLANES = SALIDA.with_name("planes.jsonl")
DIAS_DIARIAS, DIAS_CORTAS = 1500, 40  # corridos: alcanza para 35 meses y para unas 50 velas de 4 horas


def con_paciencia(pedir, veces: int = 4, espera: float = 45.0):
    """La clave de Alpaca se comparte con la cuenta paper y los laboratorios: si avisa que se pasó el cupo (429), espera y repite."""
    for i in range(veces):
        try:
            return pedir()
        except Exception as e:
            if "too many requests" not in str(e).lower() or i == veces - 1:
                raise
            reloj.sleep(espera)


def barras_alpaca(ahora: datetime) -> tuple[dict[str, pd.DataFrame], dict[str, pd.DataFrame]]:
    """(diarias, velas de 5 min) por activo, hasta la última sesión terminada antes de hoy."""
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
    cliente = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    hoy = ahora.astimezone(mente.NY).date()

    def pedir(marco: TimeFrame, atras: int) -> dict[str, pd.DataFrame]:
        out = {}
        for i in range(0, len(dias.UNIVERSO), 10):
            pedido = StockBarsRequest(
                symbol_or_symbols=dias.UNIVERSO[i:i + 10], timeframe=marco, start=ahora - timedelta(days=atras),
                end=datetime.combine(hoy, time(0), mente.NY), feed=DataFeed.SIP, adjustment=Adjustment.ALL)
            b = con_paciencia(lambda p=pedido: cliente.get_stock_bars(p)).data
            for a, v in b.items():
                out[a] = pd.DataFrame([{"timestamp": x.timestamp, "fecha": x.timestamp.astimezone(mente.NY).date(), "open": x.open,
                                        "high": x.high, "low": x.low, "close": x.close, "volume": x.volume}
                                       for x in v if x.timestamp.astimezone(mente.NY).date() < hoy])
        return out
    return pedir(TimeFrame.Day, DIAS_DIARIAS), pedir(TimeFrame(5, TimeFrameUnit.Minute), DIAS_CORTAS)


def _filas(activos: dict, cuando: str) -> list[dict]:
    return [{"fecha": p["fecha"], "activo": a, "lado": p["lado"], "entrada": p["entrada"], "stop": p["stop"],
             "objetivo1": p["objetivos"][0], "objetivo2": p["objetivos"][1], "chances": p["chances"], "base": p["base"], "registrada": cuando}
            for a, x in activos.items() if (p := x["plan"])["lado"]]


def calificar(filas: list[dict], diarias: dict[str, pd.DataFrame]) -> int:
    """Cierra los planes con sus 10 sesiones completas, con la misma cuenta de LAB-PL1 y sin costos. Los precios se llevan a la
    escala de hoy, para que un dividendo o una división de acciones no parezca un movimiento."""
    n = 0
    for f in filas:
        d = diarias.get(f["activo"])
        if "fin" in f or d is None:
            continue
        i = d.index[d.fecha.astype(str) == f["fecha"]]
        if not len(i) or len(d) - 1 - (k := d.index.get_loc(i[0])) < plan.PLAZO:
            continue
        escala = float(d.close.iloc[k]) / f["entrada"]
        pl = {"lado": f["lado"], **{c: f[c] * escala for c in ("entrada", "stop", "objetivo1", "objetivo2")}}
        r = plan.seguir(pl, d[["open", "high", "low", "close"]].iloc[k + 1:k + 1 + plan.PLAZO].to_numpy(float))
        f |= {"fin": "no entró"} if r is None else {"fin": r["fin"], "pct": round(r["pct"], 5), "r": round(r["r"], 3)}
        n += 1
    return n


def anotar(ahora: datetime, barras=barras_alpaca) -> dict:
    diarias, velas = barras(ahora)
    momento = pd.Timestamp(datetime.combine(ahora.astimezone(mente.NY).date(), time(0), mente.NY))
    out = {"cuando": ahora.isoformat(timespec="seconds"), "activos": {
        a: {**le.leer(d, momento, velas.get(a)), "plan": plan.resumen(d.set_index("fecha"))} for a, d in sorted(diarias.items()) if len(d) >= le.MEDIA}}
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(json.dumps(out, ensure_ascii=False) + "\n", encoding="utf-8")
    filas = mente._leer_jsonl(PLANES)
    calificar(filas, diarias)
    ya = {(f["fecha"], f["activo"]) for f in filas}
    filas += [f for f in _filas(out["activos"], out["cuando"]) if (f["fecha"], f["activo"]) not in ya]
    PLANES.write_text("".join(json.dumps(f, ensure_ascii=False) + "\n" for f in filas), encoding="utf-8")
    return out


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    x = anotar(datetime.now(UTC))["activos"]
    print(f"Leí {len(x)} activos; {sum(len(v['plazos']) == len(le.PLAZOS) for v in x.values())} con los cuatro plazos.")
    for a in ("SPY", "AAPL"):
        if a in x:
            print(a, x[a]["fecha"], le.lados(x[a]), "; ".join(le.frases(x[a])))
            print("  plan:", " ".join(x[a]["plan"].get("palabras", [])), x[a]["plan"].get("sin_plan", ""))
    print(f"{len(mente._leer_jsonl(PLANES))} planes anotados.")


if __name__ == "__main__":
    main()
