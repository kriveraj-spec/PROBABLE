"""Los indicadores de TradingView (LAB-85) dentro de PROBABLE, en sombra: cada cierre anota los avisos nuevos en 79
activos, los sigue con las reglas de la guía y los califica. Solo lee precios: no manda órdenes ni vota en la liga.

Deja `salidas/indicadores_tv.json` para que la mente lo lea (lectura de hoy, historial de LAB-85 y marcador en vivo),
`salidas/indicadores_tv.jsonl` con los avisos, que no se reescriben, y `coordinacion/Indicadores.md`. Todo en la rama
`indicadores` (indicadores.yml), aparte de la cuenta paper.
Uso: uv run python -m herramientas.indicadores_vivo anotar
     uv run python -m herramientas.indicadores_vivo leer SPY"""

from __future__ import annotations

import json
import os
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab39 import costo
from probable import dias
from probable import indicadores_tv as tv
from probable import reglas_tv as rg

RAIZ = Path(__file__).resolve().parents[1]
REGISTRO = RAIZ / "salidas" / "indicadores_tv.jsonl"
RESUMEN = RAIZ / "salidas" / "indicadores_tv.json"
INFORME = RAIZ / "coordinacion" / "Indicadores.md"
HISTORIA = RAIZ / "calibraciones" / "lab85_resumen.json"
INICIO = "2026-12-24"  # primer cierre que cuenta
DESDE = datetime(2023, 12, 1, tzinfo=UTC)  # fijo: 500 velas de arranque antes de INICIO y ningún aviso anotado queda fuera
CIERRE_VISTO = 16 * 60 + 15  # la vela de hoy solo vale desde las 16:15 de Nueva York
MINIMO = 200  # operaciones cerradas antes de decir algo del marcador
PRINCIPALES = ["SPY", "QQQ", "IWM", "DIA", "TLT", "GLD", "USO", "NVDA", "AAPL", "MSFT", "FCX", "SCCO"]
FLECHA = {1: "sube", -1: "baja", 0: "—"}


def descargar(ahora: datetime) -> pd.DataFrame:
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame

    cli = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    return pd.concat([cli.get_stock_bars(StockBarsRequest(
        symbol_or_symbols=dias.UNIVERSO[i:i + 20], timeframe=TimeFrame.Day, start=DESDE,
        end=ahora - timedelta(minutes=20), feed=DataFeed.SIP, adjustment=Adjustment.ALL)).df.reset_index()
        for i in range(0, len(dias.UNIVERSO), 20)], ignore_index=True)


def por_activo(barras: pd.DataFrame, ahora: datetime) -> dict[str, pd.DataFrame]:
    """Velas diarias cerradas de cada activo, indexadas por fecha (texto AAAA-MM-DD)."""
    b = barras.assign(fecha=pd.to_datetime(barras.timestamp, utc=True).dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d"))
    ny = pd.Timestamp(ahora).tz_convert("America/New_York")
    if ny.hour * 60 + ny.minute < CIERRE_VISTO:
        b = b.loc[b.fecha < ny.strftime("%Y-%m-%d")]
    return {str(a): x.set_index("fecha").sort_index() for a, x in b.groupby("symbol")}


def lectura(b: pd.DataFrame) -> dict[str, dict]:
    """Qué dice hoy cada indicador: lado del último aviso, desde cuándo, stop de la guía y parte de la cuenta
    (estimada con el cierre: la definitiva sale de la apertura siguiente, como en `reglas_tv.operar`)."""
    out = {}
    for n in tv.INDICADORES:
        todo = tv.calcular(n, b)
        s = todo.iloc[rg.CALENTAMIENTO:]
        a = s.loc[s.aviso != 0]
        if a.empty:
            out[n] = {"lado": 0}
            continue
        f, lado = a.index[-1], int(a.aviso.iloc[-1])
        stop = float(rg.nivel_stop(b, lado, todo.linea).loc[f])
        distancia = lado * (float(b.close[f]) - stop) / float(b.close[f])
        out[n] = {"lado": lado, "desde": f, "nuevo": f == b.index[-1], "cierre": round(float(b.close[f]), 4),
                  "stop": round(stop, 4), "distancia": round(distancia, 6),
                  "parte": round(min(rg.RIESGO / distancia, rg.TOPE), 4) if distancia > 0 else 0.0}
    return out


def anotar(reg: list[dict], lecturas: dict[str, dict[str, dict]], visto: str) -> list[dict]:
    """Avisos del último cierre que todavía no estaban. Lo ya escrito no se toca."""
    hechos = {(r["activo"], r["indicador"], r["fecha"]) for r in reg}
    return [{"fecha": x["desde"], "activo": a, "indicador": n, "lado": x["lado"], "distancia": x["distancia"], "visto": visto}
            for a, todos in lecturas.items() for n, x in todos.items()
            if x["lado"] and x["nuevo"] and x["desde"] >= INICIO and (a, n, x["desde"]) not in hechos]


def calificar(reg: list[dict], velas: dict[str, pd.DataFrame]) -> dict[str, dict]:
    """Marcador en vivo por indicador con las reglas de la guía, solo con los avisos anotados en su momento."""
    netos: dict[str, list[tuple[float, float, str]]] = {n: [] for n in tv.INDICADORES}
    grupos: dict[tuple[str, str], list[dict]] = {}
    for r in reg:
        grupos.setdefault((r["activo"], r["indicador"]), []).append(r)
    for (a, n), avisos in grupos.items():
        b = velas.get(a)
        if b is None:
            continue
        s = pd.DataFrame({"aviso": 0, "linea": np.nan}, index=b.index)
        for r in avisos:
            if r["fecha"] in s.index:  # el stop se guarda como distancia: los ajustes por dividendos no lo mueven
                s.loc[r["fecha"], "aviso"] = r["lado"]
                s.loc[r["fecha"], "linea"] = b.close[r["fecha"]] * (1 - r["lado"] * r["distancia"])
        _, ops = rg.operar(b, s, costo(a), rg.GUIA, calentamiento=0)
        netos[n] += [(o.neto, o.peso * o.neto, o.motivo) for o in ops.itertuples()]
    out = {}
    for n, x in netos.items():
        cerradas = [k for k in x if k[2] != "fin"]
        out[n] = {"abiertas": len(x) - len(cerradas), "cerradas": len(cerradas),
                  "acierto_%": round(100 * float(np.mean([k[0] > 0 for k in cerradas])), 1) if cerradas else None,
                  "pb_por_operacion": round(1e4 * float(np.mean([k[0] for k in cerradas])), 1) if cerradas else None,
                  "suma_cuenta_%": round(100 * sum(k[1] for k in cerradas), 2)}
    return out


def historia() -> dict:
    """Lo que dio cada indicador en LAB-85, para no leer un aviso sin su historial."""
    h = json.loads(HISTORIA.read_text(encoding="utf-8"))
    return {"pasa": h["pasa_h1"], "protocolo": "investigacion/LAB85.md", "leccion": "L-TV1", "candidatos": h.get("candidatos", {})}


def resumen(velas: dict[str, pd.DataFrame], lecturas: dict, reg: list[dict], ahora: datetime) -> dict:
    return {"actualizado": ahora.isoformat(timespec="seconds"), "cierre": max((b.index[-1] for b in velas.values()), default=None),
            "uso": "solo sombra: no manda órdenes ni vota; LAB-85 no pasó, así que un aviso no es motivo para entrar",
            "que_hace": {n: i.que_hace for n, i in tv.INDICADORES.items()}, "historia": historia(),
            "en_vivo": calificar(reg, velas), "lectura": lecturas}


def texto(d: dict) -> str:
    L = ["# Indicadores de TradingView en PROBABLE (sombra)", "",
         (f"Cierre del {d['cierre']}. {len(d['lectura'])} activos. No manda órdenes ni vota: en la historia ninguno de estos "
          "indicadores dejó ventaja tras costos ([LAB-85](../investigacion/LAB85_resultados.md)), así que un aviso no es motivo "
          "para entrar."), "", "## Qué dice cada uno hoy", "",
         "| activo | " + " | ".join(tv.INDICADORES) + " |", "|---|" + "---|" * len(tv.INDICADORES)]
    for a in [x for x in PRINCIPALES if x in d["lectura"]]:
        x = d["lectura"][a]
        L.append(f"| {a} | " + " | ".join(f"{FLECHA[x[n]['lado']]}{' (nuevo)' if x[n].get('nuevo') else ''}" for n in tv.INDICADORES) + " |")
    L += ["", f"## Marcador en vivo desde el {INICIO}", "",
          f"Con menos de {MINIMO} operaciones cerradas no se concluye nada.", "",
          "| indicador | qué hace | cerradas | abiertas | acierto % | pb por operación |", "|---|---|---|---|---|---|"]
    for n, v in d["en_vivo"].items():
        L.append(f"| {n} | {tv.INDICADORES[n].que_hace} | {v['cerradas']} | {v['abiertas']} | "
                 f"{'—' if v['acierto_%'] is None else v['acierto_%']} | {'—' if v['pb_por_operacion'] is None else v['pb_por_operacion']} |")
    return "\n".join(L) + "\n"


def explicar(d: dict, activo: str) -> str:
    """Lectura de un activo en lenguaje simple, siempre con el historial al lado."""
    if activo not in d["lectura"]:
        return f"No sigo {activo}. Sigo: {', '.join(sorted(d['lectura']))}."
    L = [f"{activo}, cierre del {d['cierre']} (simulación):"]
    for n, x in d["lectura"][activo].items():
        if not x["lado"]:
            L.append(f"- {n}: sin aviso todavía.")
            continue
        h = d["historia"]["candidatos"].get(f"{n} · diario", {})
        pasado = f" En 2022–24 acertó {h['acierto_%']:.0f} % de sus operaciones, Sharpe {h['sharpe_2022_24']:+.2f}." if h else ""
        L.append(f"- {n}: {FLECHA[x['lado']]} desde el {x['desde']}; stop {x['stop']:.2f}, {100 * x['parte']:.0f} % de la cuenta.{pasado}")
    L.append("Ninguno demostró ventaja en LAB-85. No es motivo para entrar.")
    return "\n".join(L)


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    args = argv if argv is not None else sys.argv[1:]
    if len(args) == 2 and args[0] == "leer":
        if not RESUMEN.exists():
            print("Todavía no hay lectura: sale de la rama `indicadores` o de correr `anotar` con las claves de Alpaca.")
            return 1
        print(explicar(json.loads(RESUMEN.read_text(encoding="utf-8")), args[1].upper()))
        return 0
    if args != ["anotar"]:
        print(__doc__)
        return 2
    ahora = datetime.now(UTC)
    velas = {a: b for a, b in por_activo(descargar(ahora), ahora).items() if len(b) > rg.CALENTAMIENTO}
    if not velas:
        print("Sin velas suficientes: no se anota nada.")
        return 1
    reciente = max(b.index[-1] for b in velas.values())
    # Un activo atrasado no da lectura de hoy, pero sus avisos ya anotados se siguen calificando.
    lecturas = {a: lectura(b) for a, b in velas.items() if b.index[-1] == reciente}
    reg = [json.loads(x) for x in REGISTRO.read_text(encoding="utf-8").splitlines() if x.strip()] if REGISTRO.exists() else []
    nuevos = anotar(reg, lecturas, ahora.isoformat(timespec="seconds"))
    d = resumen(velas, lecturas, reg + nuevos, ahora)
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    with REGISTRO.open("a", encoding="utf-8") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in nuevos)
    RESUMEN.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    INFORME.write_text(texto(d), encoding="utf-8")
    print(f"{len(lecturas)} activos, cierre {reciente}, {len(nuevos)} avisos nuevos.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
