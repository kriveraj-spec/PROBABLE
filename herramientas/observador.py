"""Observador en vivo: mira los 79 gráficos en cada vela de 15 min, escribe lo que ve y lo que espera, y se califica
al cierre. Solo lee precios (Alpaca SIP gratuito, 15 min de retraso). No manda órdenes ni toca la cuenta paper.

    uv run python -m herramientas.observador esperar [--minutos 330]   # duerme hasta la próxima vela; 1 si no queda nada
    uv run python -m herramientas.observador mirar                     # una mirada (y notas de las sesiones cerradas)
    uv run python -m herramientas.observador contar [ACTIVO]           # lo último que vio, en palabras

Escribe (rama `observador` en la nube):
- `coordinacion/Ojos.md`: el informe para leer.
- `salidas/ojos_resumen.json`: lo mismo para la mente de PROBABLE y otros programas.
- `salidas/ojos/AAAA-MM-DD.jsonl`: cada predicción antes de saber el resultado. `salidas/ojos_notas.json`: sus notas."""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pandas as pd
import pandas_market_calendars as mcal
from dotenv import load_dotenv

from herramientas.lab4 import RAIZ
from herramientas.laboj1 import CALIBRACION, _pedir
from herramientas.red import reintentar
from probable import dias, monitor, ojos
from probable import observador as ob
from probable.intradia import VELA, ZONA

RETRASO = timedelta(minutes=16, seconds=30)  # el SIP gratuito llega 15 min tarde
INFORME = RAIZ / "coordinacion" / "Ojos.md"
RESUMEN = RAIZ / "salidas" / "ojos_resumen.json"
DIARIO = RAIZ / "salidas" / "ojos"
NOTAS = RAIZ / "salidas" / "ojos_notas.json"
RESERVA = RAIZ / "datos" / "ojos_vivo"
MEMORIA = 25  # sesiones de velas que necesita cada mirada (volatilidad, volumen normal, relación con SPY)
PRINCIPALES = ["SPY", "QQQ", "IWM", "DIA", "TLT", "GLD", "NVDA", "AAPL", "MSFT", "FCX", "SCCO"]


# ---------------------------------------------------------------- horario
def sesiones(desde: date, hasta: date) -> pd.DataFrame:
    s = mcal.get_calendar("NYSE").schedule(desde, hasta, tz=ZONA)
    return s[["market_open", "market_close"]]


def cierres_vela(apertura: pd.Timestamp, cierre: pd.Timestamp) -> list[pd.Timestamp]:
    """Cierres que se miran: desde la segunda vela hasta el final de la sesión (esa última solo califica)."""
    return list(pd.date_range(apertura + 2 * VELA, cierre, freq="15min"))


def proxima(ahora: datetime, ultima: datetime | None) -> datetime | None:
    """Cuándo mirar: ya, si hay una vela disponible sin mirar; si no, cuando llegue la siguiente. None: hoy no queda."""
    t = pd.Timestamp(ahora).tz_convert(ZONA)
    s = sesiones(t.date(), t.date())
    if s.empty:
        return None
    velas = cierres_vela(s.market_open.iloc[0], s.market_close.iloc[0])
    faltan = [v for v in velas if ultima is None or v > pd.Timestamp(ultima)]
    if not faltan:
        return None
    listas = [v for v in faltan if v + RETRASO <= t]
    return ahora if listas else (faltan[0] + RETRASO).tz_convert("UTC").to_pydatetime()


# ---------------------------------------------------------------- datos
def _barras(marco: str, inicio: str, fin: str) -> pd.DataFrame:
    partes, pagina = [], None
    while True:
        d = reintentar(lambda pagina=pagina: _pedir({
            "symbols": ",".join(dias.UNIVERSO), "timeframe": marco, "start": inicio, "end": fin, "feed": "sip",
            "adjustment": "all", "limit": 10000, **({"page_token": pagina} if pagina else {})}))
        partes += [pd.DataFrame(b).assign(symbol=a) for a, b in (d.get("bars") or {}).items() if b]
        pagina = d.get("next_page_token")
        if not pagina:
            break
    if not partes:
        return pd.DataFrame(columns=["symbol", "timestamp", "open", "high", "low", "close", "volume", "vwap"])
    b = pd.concat(partes, ignore_index=True).rename(
        columns={"t": "timestamp", "o": "open", "h": "high", "l": "low", "c": "close", "v": "volume", "vw": "vwap"})
    return b.assign(timestamp=pd.to_datetime(b.timestamp, utc=True)).drop_duplicates(["symbol", "timestamp"])


def descargar(corte: datetime) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Velas de 15 min ya cerradas de las últimas sesiones y barras diarias de sesiones terminadas.

    Alpaca cobra cada página en minutos, así que dentro de un mismo turno solo se pide lo nuevo: lo anterior queda en
    `datos/` (fuera de Git, por licencia) y se vuelve a bajar entero en cada máquina nueva."""
    fin, hoy = corte.strftime("%Y-%m-%dT%H:%M:%SZ"), pd.Timestamp(corte).tz_convert(ZONA).date()
    previas = sesiones(monitor.INICIO_VIGILANCIA, hoy).index[-MEMORIA:]
    desde = pd.Timestamp(previas[0] if len(previas) else hoy).tz_localize(ZONA).tz_convert("UTC")
    RESERVA.mkdir(parents=True, exist_ok=True)
    ruta, ruta_d = RESERVA / f"velas_{hoy}.parquet", RESERVA / f"diarias_{hoy}.parquet"
    v = pd.read_parquet(ruta) if ruta.exists() else None
    if v is not None and len(v):
        # Se repite la última hora por si alguna vela llegó tarde o se corrigió.
        nueva = _barras("15Min", (v.timestamp.max() - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ"), fin)
        v = pd.concat([v, nueva], ignore_index=True).drop_duplicates(["symbol", "timestamp"], keep="last")
    else:
        v = _barras("15Min", desde.strftime("%Y-%m-%dT%H:%M:%SZ"), fin)
    v = v.loc[v.timestamp + VELA <= corte].reset_index(drop=True)
    v.to_parquet(ruta, index=False)
    if ruta_d.exists():
        return v, pd.read_parquet(ruta_d)
    d = _barras("1Day", f"{(corte - timedelta(days=400)).date()}T00:00:00Z", fin)
    d = d.assign(fecha=d.timestamp.dt.tz_convert(ZONA).dt.date)
    d = d.loc[d.fecha < hoy].sort_values("fecha")
    d.to_parquet(ruta_d, index=False)
    return v, d


# ---------------------------------------------------------------- una mirada
def _json(ruta: Path, defecto):
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else defecto


def calificar_pendientes(paneles: dict[str, ojos.Panel], notas: dict, corte: datetime) -> dict:
    """Pone nota a cada sesión terminada que aún no la tiene, con el máximo y el mínimo de sus velas completas. Si a
    algún activo le faltaba una vela, la sesión se vuelve a calificar cuando esa vela llega."""
    for ruta in sorted(DIARIO.glob("*.jsonl")):
        dia = ruta.stem
        s = sesiones(date.fromisoformat(dia), date.fromisoformat(dia))
        nota = notas.get(dia)
        if (nota and not nota.get("faltan")) or s.empty or s.market_close.iloc[0] > pd.Timestamp(corte):
            continue
        finales = {}
        for a, p in paneles.items():
            i = p.fechas.get_indexer([pd.Timestamp(dia)])[0]
            if i >= 0 and p.completa[i]:
                n = p.velas_dia[i]
                finales[a] = (float(p.h[i, :n].max()), float(p.lo[i, :n].min()))
        filas = [json.loads(x) for x in ruta.read_text(encoding="utf-8").splitlines() if x.strip()]
        faltan = sorted({f["a"] for f in filas} - set(finales))
        # Solo se rehace si ahora hay más activos completos que antes; nunca se pierde uno ya calificado.
        if nota and not set(faltan) < set(nota["faltan"]):
            continue
        nueva = ob.calificar(filas, finales, s.market_close.iloc[0].to_pydatetime())
        if nueva:
            notas[dia] = {**nueva, "faltan": faltan}
    return notas


def informe(r: dict) -> str:
    c, ms = r["conjunto"], r["miradas"]
    L = [f"# Lo que PROBABLE ve en los gráficos · {r['hora_lima']} de Lima (simulación)", "",
         ("Generado por `herramientas/observador.py`. Es lectura de gráficos y estimación de máximos, mínimos y rango. "
          "**No es una señal de compra o venta**: la dirección con gráficos no ha mostrado ventaja (L48 a L73). Los "
          "precios llegan con 15 minutos de retraso."), ""]
    if r["avisos"]:
        L += ["## Avisos", "", *[f"- ⚠ {a}" for a in r["avisos"]], ""]
    L += ["## Todos juntos", "", c.get("frase", "Sin gráficos completos en esta mirada."), "",
          "## Lo que más me llama la atención", ""]
    for a in r["atencion"]:
        z = ms[a].get("raro", 0.0)
        extra = f" Va más {'fuerte' if z > 0 else 'débil'} de lo que explica SPY ({abs(z):.1f} desvíos)." if abs(z) >= 1.5 else ""
        L.append(f"- {ms[a]['frase']}{extra}")
    L += ["", "## Los principales", ""] + [f"- {ms[a]['frase']}" for a in PRINCIPALES if a in ms]
    L += ["", "## Los demás, en una línea", "",
          ("| activo | precio | hoy | mínimo (hora) | máximo (hora) | dónde está | ¿mínimo hecho? | ¿máximo hecho? | "
           "mínimo final (mitad / 9 de 10) | máximo final (mitad / 9 de 10) | soporte | resistencia |"),
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for a, m in sorted(ms.items()):
        def pr(lado: str, m: dict = m) -> tuple[str, str]:
            q = m.get(f"pred_{lado}")
            return (f"{100 * q['hecho']:.0f} %", f"{q['final'][1]:.2f} / {q['final'][2]:.2f}") if q else ("–", "–")

        def nv(x: dict | None) -> str:
            return f"{x['precio']:.2f} ({x['que']})" if x else "–"
        (hn, fn), (hx, fx) = pr("min"), pr("max")
        L.append(f"| {a} | {m['precio']:.2f} | {100 * m['sesion']:+.2f} % | {m['min']:.2f} ({m['hora_min']}) | "
                 f"{m['max']:.2f} ({m['hora_max']}) | {100 * m['posicion']:.0f} % | {hn} | {hx} | {fn} | {fx} | "
                 f"{nv(m['soporte'])} | {nv(m['resistencia'])} |")
    L += ["", "«Dónde está»: 0 % es el mínimo del día y 100 % el máximo. «Hoy»: desde la apertura.", "",
          "## ¿Acierto? (en vivo)", "", r["marcador_frase"], ""]
    if r["notas"]:
        L += [("| sesión | predicciones | acierto mirando la hora | con distancia | con todos los detalles | Brier hora | "
              "Brier distancia | Brier detalles | extremo dentro del límite 9 de 10 |"), "|---|---|---|---|---|---|---|---|---|"]
        for dia, n in sorted(r["notas"].items(), reverse=True)[:20]:
            L.append(f"| {dia} | {n['miradas']:,} | " + " | ".join(f"{100 * n[v]['acierto']:.0f} %" for v in ("hora", "distancia", "ojos"))
                     + " | " + " | ".join(f"{n[v]['brier']:.3f}" for v in ("hora", "distancia", "ojos"))
                     + f" | {100 * n['bajo90']:.0f} % |")
        L += ["", "Las predicciones del mismo día se parecen mucho entre sí: una sesión vale como una sola observación."]
    return "\n".join(L) + "\n"


def mirar(ahora: datetime | None = None) -> dict | None:
    ahora = ahora or datetime.now(UTC)
    load_dotenv(RAIZ / ".env")
    cal = json.loads(CALIBRACION.read_text(encoding="utf-8"))
    corte = ahora - RETRASO + timedelta(seconds=60)
    velas, diarias = descargar(corte)
    if velas.empty:
        print("Alpaca no devolvió velas.")
        return None
    hoy = pd.Timestamp(ahora).tz_convert(ZONA).date()
    s = sesiones(monitor.INICIO_VIGILANCIA, hoy)
    cortas = {i.date() for i, c in s.market_close.items() if c.hour < 16}
    paneles = {a: ojos.panel(g, a, cortas) for a, g in velas.groupby("symbol")}
    abiertas = s.loc[s.market_open + 2 * VELA <= pd.Timestamp(corte)]
    notas = calificar_pendientes(paneles, _json(NOTAS, {}), corte)
    if abiertas.empty:
        return None
    fecha, (abre, cierra) = abiertas.index[-1], abiertas.iloc[-1][["market_open", "market_close"]]
    fin_vela = min(pd.Timestamp(corte).tz_convert(ZONA).floor("15min"), cierra)
    k = int((fin_vela - abre) / VELA) - 1
    miradas = ob.mirar(paneles, {a: g[["high", "low", "close"]].loc[g.fecha < fecha.date()] for a, g in diarias.groupby("symbol")},
                       cal, pd.Timestamp(fecha.date()), k)
    faltan = sorted(set(dias.UNIVERSO) - set(miradas))
    avisos = []
    if faltan:
        avisos.append(f"Sin todas las velas de hoy, no opino de: {', '.join(faltan)}.")
    if pd.Timestamp(ahora) - fin_vela > pd.Timedelta(minutes=50):
        avisos.append("Datos de hace más de 50 minutos (o mercado cerrado): sirven para repasar, no para decidir.")
    conjunto = ob.conjunto(paneles, miradas, k)
    ultima_sesion = fin_vela >= cierra
    visto = datetime.now(UTC)
    if not ultima_sesion:
        DIARIO.mkdir(parents=True, exist_ok=True)
        ruta = DIARIO / f"{fecha.date()}.jsonl"
        previas = {json.loads(x)["t"] for x in ruta.read_text(encoding="utf-8").splitlines()} if ruta.exists() else set()
        cierre = fin_vela.tz_convert("UTC").to_pydatetime()
        if cierre.isoformat() not in previas:  # una predicción no se reescribe
            n = int((cierra - abre) / VELA)
            with ruta.open("a", encoding="utf-8") as f:
                for x in ob.filas_diario(miradas, cierre, visto, k + ojos.VELAS - n, cal):
                    f.write(json.dumps(x, ensure_ascii=False) + "\n")
    mk = ob.marcador(list(notas.values()))
    r = {"cuando": visto.isoformat(timespec="seconds"), "cierre_vela": fin_vela.tz_convert("UTC").isoformat(),
         "hora_lima": fin_vela.tz_convert(ob.LIMA).strftime("%d-%m %H:%M"), "sesion_cerrada": bool(ultima_sesion),
         "limites": "Lectura de gráficos en simulación: estima extremos y rango, no dirección. No manda órdenes.",
         "avisos": avisos, "conjunto": conjunto, "atencion": ob.atencion(miradas), "miradas": miradas,
         "marcador": mk, "marcador_frase": ob.frase_marcador(mk, ob.eleccion(cal)[0]), "notas": notas}
    INFORME.write_text(informe(r), encoding="utf-8")
    RESUMEN.parent.mkdir(exist_ok=True)
    RESUMEN.write_text(json.dumps(r, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    NOTAS.write_text(json.dumps(notas, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Mirada de las {r['hora_lima']} (Lima): {len(miradas)} gráficos. {conjunto.get('frase', '')}", flush=True)
    return r


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("que", choices=["esperar", "mirar", "contar"])
    ap.add_argument("activo", nargs="?")
    ap.add_argument("--minutos", type=float, default=330, help="lo más que puede dormir")
    a = ap.parse_args(argv)
    if a.que == "mirar":
        return 0 if mirar() else 1
    r = _json(RESUMEN, {})
    if a.que == "contar":
        if not r:
            print("Todavía no he mirado nada.")
            return 1
        m = r["miradas"].get((a.activo or "").upper())
        print(f"A las {r['hora_lima']} de Lima. " + (m["frase"] if m else r["conjunto"].get("frase", "")))
        return 0
    ahora = datetime.now(UTC)
    ultima = datetime.fromisoformat(r["cierre_vela"]) if r else None
    cuando = proxima(ahora, ultima)
    if cuando is None or cuando - ahora > timedelta(minutes=a.minutos):
        print("No queda ninguna vela que mirar en este turno.")
        return 1
    print(f"Próxima mirada: {cuando:%H:%M:%S} UTC.", flush=True)
    time.sleep(max(0.0, (cuando - ahora).total_seconds()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
