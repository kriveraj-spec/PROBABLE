"""Análisis de gráficos DIARIO en vivo, en sombra: cada cierre anota lo que imagina cada una de las 24 estrategias
de `probable.estrategias_diarias` en los 79 activos (sube/baja/nada) y luego lo califica a 1 y 5 sesiones.

Pedido de Rivera (22-dic-2026): «que sea por días… que analice, imagine y cheque si está o no está bien». No manda
órdenes. Además del registro de cada estrategia, anota un «jurado» que aprende en vivo: pesa a cada estrategia por
su acierto ya calificado (igual que LAB-78, memoria global con vida media de 60 sesiones).

Salidas (en estado-paper): salidas/graficos_diario.jsonl y coordinacion/Graficos_diario.md.
Uso: uv run python -m herramientas.graficos_diario [--sin-red]
"""

from __future__ import annotations

import json
import os
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from probable import dias
from probable import estrategias_diarias as ed

RAIZ = Path(__file__).resolve().parents[1]
REGISTRO = RAIZ / "salidas" / "graficos_diario.jsonl"
INFORME = RAIZ / "coordinacion" / "Graficos_diario.md"
HISTORIA = RAIZ / "calibraciones" / "graficos_diario_historia.json"
NY = "America/New_York"
INICIO = "2026-12-22"  # primer cierre que cuenta
PRINCIPALES = ["SPY", "QQQ", "IWM", "DIA", "TLT", "GLD", "USO", "XLK", "XLE", "NVDA", "AAPL", "MSFT", "FCX"]
VIDA, MIN_VOTOS = 60, 30


def descargar(ahora: datetime) -> pd.DataFrame:
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame

    cli = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    partes = []
    for i in range(0, len(dias.UNIVERSO), 20):
        partes.append(cli.get_stock_bars(StockBarsRequest(
            symbol_or_symbols=dias.UNIVERSO[i:i + 20], timeframe=TimeFrame.Day, start=ahora - timedelta(days=520),
            end=ahora - timedelta(minutes=20), feed=DataFeed.SIP, adjustment=Adjustment.ALL)).df.reset_index())
    return pd.concat(partes, ignore_index=True)


def por_activo(b: pd.DataFrame, ahora: datetime) -> dict[str, pd.DataFrame]:
    """Velas diarias por activo indexadas por fecha de NY; la de hoy solo si ya pasó el cierre (16:15 NY)."""
    b = b.copy()
    b["fecha"] = pd.to_datetime(b.timestamp, utc=True).dt.tz_convert(NY).dt.date
    hoy_ny = pd.Timestamp(ahora).tz_convert(NY)
    if hoy_ny.hour * 60 + hoy_ny.minute < 16 * 60 + 15:
        b = b.loc[b.fecha < hoy_ny.date()]
    return {a: x.set_index("fecha").sort_index() for a, x in b.groupby("symbol")}


def leer() -> list[dict]:
    if not REGISTRO.exists():
        return []
    return [json.loads(x) for x in REGISTRO.read_text(encoding="utf-8").splitlines() if x.strip()]


def pesos(reg: list[dict], hasta: str) -> dict[str, float]:
    """Peso de cada estrategia = acierto con olvido − 50 % (solo con ≥ MIN_VOTOS calificaciones a 1 día anteriores
    a `hasta`). Las que van bajo 50 % no votan."""
    lam = 0.5 ** (1 / VIDA)
    ok: dict[str, float] = {}
    n: dict[str, float] = {}
    for f in sorted({r["fecha"] for r in reg if r.get("r1") is not None and r["fecha"] < hasta}):
        for e in ok:
            ok[e] *= lam
            n[e] *= lam
        for r in (x for x in reg if x["fecha"] == f and x.get("r1") is not None):
            for e, s in r["senales"].items():
                if s and e in ed.ESTRATEGIAS:
                    ok[e] = ok.get(e, 0.0) + float(np.sign(r["r1"]) == s)
                    n[e] = n.get(e, 0.0) + 1
    return {e: ok[e] / n[e] - 0.5 for e in ok if n[e] >= MIN_VOTOS and ok[e] / n[e] > 0.5}


def anotar(reg: list[dict], velas: dict[str, pd.DataFrame], visto: str) -> list[dict]:
    """Agrega lo que imagina cada estrategia al último cierre de cada activo (una vez por activo y día)."""
    hechos = {(r["activo"], r["fecha"]) for r in reg}
    nuevas = []
    for a, x in velas.items():
        if len(x) < 210:
            continue
        f = str(x.index[-1])
        if f < INICIO or (a, f) in hechos:
            continue
        s = ed.senales(x).iloc[-1]
        sen = {e: int(s[e]) for e in ed.ESTRATEGIAS}
        nuevas.append({"fecha": f, "activo": a, "cierre": round(float(x.close.iloc[-1]), 4), "visto": visto,
                       "senales": sen, "consenso": ed.consenso(pd.Series(sen))})
    w = pesos(reg, min((r["fecha"] for r in nuevas), default="9999"))
    for r in nuevas:
        v = sum(w.get(e, 0.0) * s for e, s in r["senales"].items())
        r["jurado"] = int(np.sign(v)) if w else 0
    return nuevas


def calificar(reg: list[dict], velas: dict[str, pd.DataFrame]) -> int:
    hechas = 0
    for r in reg:
        x = velas.get(r["activo"])
        if x is None:
            continue
        idx = [str(d) for d in x.index]
        if r["fecha"] not in idx:
            continue
        i = idx.index(r["fecha"])
        for h in ed.PLAZOS:
            k = f"r{h}"
            if r.get(k) is None and i + h < len(x):
                r[k] = round(float(x.close.iloc[i + h] / x.close.iloc[i] - 1), 6)
                hechas += 1
    return hechas


def marcador(reg: list[dict], h: int) -> pd.DataFrame:
    filas = []
    for r in reg:
        y = r.get(f"r{h}")
        if y is None:
            continue
        opiniones = {**r["senales"], "consenso": r["consenso"], "jurado": r.get("jurado", 0), "siempre_sube": 1}
        for e, s in opiniones.items():
            if s:
                filas.append({"estrategia": e, "activo": r["activo"], "acierto": float(np.sign(y) == s),
                              "pb": 1e4 * s * y, "sube": float(y > 0)})
    if not filas:
        return pd.DataFrame()
    t = pd.DataFrame(filas)
    g = t.groupby("estrategia").agg(senales=("acierto", "size"), acierto=("acierto", "mean"), pb=("pb", "mean"),
                                    siempre_sube=("sube", "mean"))
    g["acierto"] *= 100
    g["siempre_sube"] *= 100
    return g.sort_values("acierto", ascending=False)


def informe(reg: list[dict], ahora: datetime) -> str:
    L = ["# Análisis de gráficos diario: lo que imagina cada estrategia y si acertó", "",
         (f"Actualizado: {pd.Timestamp(ahora).tz_convert(NY):%Y-%m-%d %H:%M} NY. Generado por "
          "`herramientas/graficos_diario.py`. Solo análisis en sombra (no manda órdenes). 24 estrategias de gráficos en "
          f"velas diarias sobre {len(dias.UNIVERSO)} activos; cada cierre anota «sube / baja / nada» y lo califica a "
          "1 y 5 sesiones. El «jurado» junta a las estrategias pesándolas por su acierto ya calificado."), ""]
    if not reg:
        return "\n".join(L + ["Aún no hay cierres anotados (empieza el " + INICIO + ")."]) + "\n"
    ultima = max(r["fecha"] for r in reg)
    hoy = {r["activo"]: r for r in reg if r["fecha"] == ultima}
    L += [f"## Lo que imagina para la próxima sesión (cierre del {ultima})", "",
          "| activo | dicen sube | dicen baja | mayoría | jurado | estrategias que dicen sube | estrategias que dicen baja |",
          "|---|---|---|---|---|---|---|"]
    txt = {1: "SUBE", -1: "BAJA", 0: "nada claro"}
    for a in [x for x in PRINCIPALES if x in hoy]:
        r = hoy[a]
        sube = [e for e, s in r["senales"].items() if s > 0]
        baja = [e for e, s in r["senales"].items() if s < 0]
        L.append(f"| {a} | {len(sube)} | {len(baja)} | {txt[r['consenso']]} | {txt[r.get('jurado', 0)]} | "
                 f"{', '.join(sube[:6])}{'…' if len(sube) > 6 else ''} | {', '.join(baja[:6])}{'…' if len(baja) > 6 else ''} |")
    todos = list(hoy.values())
    L += ["", (f"En los {len(todos)} activos: la mayoría dice SUBE en {sum(r['consenso'] > 0 for r in todos)}, BAJA en "
          f"{sum(r['consenso'] < 0 for r in todos)}; el jurado SUBE en {sum(r.get('jurado', 0) > 0 for r in todos)}, "
          f"BAJA en {sum(r.get('jurado', 0) < 0 for r in todos)}."), ""]
    for h in ed.PLAZOS:
        g = marcador(reg, h)
        L += [f"## Marcador en vivo a {h} sesión{'es' if h > 1 else ''} (desde el {INICIO})", ""]
        if g.empty:
            L += ["Aún nada calificado.", ""]
            continue
        L += ["| estrategia | señales | acierto % | «siempre sube» en esos días % | pb por señal |", "|---|---|---|---|---|"]
        for e, x in g.iterrows():
            L.append(f"| {e} | {int(x.senales)} | {x.acierto:.1f} | {x.siempre_sube:.1f} | {x.pb:+.1f} |")
        L += ["", "Con pocas señales el acierto salta mucho: hacen falta cientos para separar habilidad de suerte.", ""]
    if HISTORIA.exists():
        hist = json.loads(HISTORIA.read_text(encoding="utf-8"))
        v = hist.get("verificar", {})
        L += ["## Referencia: replay ciego 2016–2024 (LAB-78)", "",
              (f"Jurado elegido con 2016–21, verificado en 2022–24 sin ver el futuro: {v.get('apuestas', 0):,} apuestas, "
               f"acierto {v.get('acierto_%', 0):.2f} % frente a {v.get('siempre_sube_%', 0):.2f} % de «siempre sube» en los "
               f"mismos días; neto {v.get('neto_pb', 0):+.2f} pb por apuesta. "
               f"{'Pasó' if hist.get('pasa') else 'No pasó'} la prueba pre-registrada."), "",
              "| estrategia | acierto 2016–21 % | acierto 2022–24 % | siempre sube 2022–24 % |", "|---|---|---|---|"]
        t = {(f["estrategia"], f["tramo"]): f for f in hist.get("estrategias", [])}
        for e in ed.ESTRATEGIAS:
            a, b = t.get((e, "2016–21"), {}), t.get((e, "2022–24"), {})
            if b:
                L.append(f"| {e} | {a.get('acierto_%', 0):.2f} | {b['acierto_%']:.2f} | {b['siempre_sube_%']:.2f} |")
        L.append("")
    return "\n".join(L) + "\n"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ahora = datetime.now(UTC)
    reg = leer()
    if "--sin-red" in sys.argv:
        velas: dict[str, pd.DataFrame] = {}
    else:
        velas = por_activo(descargar(ahora), ahora)
    nuevas = anotar(reg, velas, ahora.isoformat())
    reg += nuevas
    notas = calificar(reg, velas)
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    REGISTRO.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in reg), encoding="utf-8")
    INFORME.write_text(informe(reg, ahora), encoding="utf-8")
    print(f"graficos_diario: {len(nuevas)} activos anotados, {notas} calificaciones nuevas", flush=True)


if __name__ == "__main__":
    main()

