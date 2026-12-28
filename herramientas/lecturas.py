"""Análisis diario paso a paso (LAB-AN1): tras cada cierre lee 79 gráficos en el orden de Rivera (tendencia en días, tramos
parecidos, qué debería tocar, 15 minutos y conclusión), lo anota antes de la sesión siguiente y, `PLAZO` sesiones después,
pone nota a cada paso. Cada caso que vence corrige cuánto se le cree a la próxima lectura igual. Solo lee precios (Alpaca SIP
gratuito, 15 min de retraso): no manda órdenes, no toca la cuenta paper y no vota en el consejo.

    uv run python -m herramientas.lecturas

Escribe (rama `dibujante` en la nube), todo en % desde el cierre y sin precios:
- `salidas/dibujos/analisis.json`: la última lectura de cada activo, las notas recientes y el marcador, para la app.
- `salidas/dibujos/lecturas/AAAA-MM-DD.jsonl`: lo que dijo cada paso, escrito una sola vez y antes del resultado.
- `salidas/dibujos/lecturas_notas/AAAA-MM-DD.jsonl`: su nota, por la sesión en que venció."""

from __future__ import annotations

import json
import sys
from copy import deepcopy
from datetime import UTC, datetime, timedelta

import numpy as np
import pandas as pd
from dotenv import load_dotenv

from herramientas.dibujar import SALIDA, anotar, leer
from herramientas.lab4 import RAIZ
from herramientas.laban1 import CALIBRACION, lo_corto
from herramientas.observador import RETRASO, _barras, sesiones
from probable import analisis as an
from probable import ojos
from probable.intradia import VELA, ZONA

ARCHIVO = SALIDA / "analisis.json"
LECTURAS, NOTAS = SALIDA / "lecturas", SALIDA / "lecturas_notas"
RECIENTE = 520  # días de velas diarias hacia atrás; más viejo, solo hasta 2024 (`ANTES`): lo de en medio sigue sin mirarse
ANTES = ("2016-01-01T00:00:00Z", "2024-12-31T23:59:00Z")
MOSTRAR = 400


def _diarias(bajar, desde: str, hasta: str) -> dict[str, pd.DataFrame]:
    b = bajar("1Day", desde, hasta)
    b = b.assign(fecha=b.timestamp.dt.tz_convert(ZONA).dt.tz_localize(None).dt.normalize())
    return {a: x.set_index("fecha").sort_index()[["open", "high", "low", "close"]] for a, x in b.groupby("symbol")}


def con_lo_vivo(memoria: dict, notas: list[dict]) -> dict:
    """La memoria del laboratorio más los casos que ya vencieron en vivo."""
    m = deepcopy(memoria)
    v = pd.DataFrame([{"k": n["clave"], "sesion": n["sesion"], "bien": n["bien"]} for n in notas if n["clave"]], columns=["k", "sesion", "bien"])
    for k, g in v.groupby("k"):
        a = m["casos"].get(k, [0, 0, 0])
        m["casos"][k] = [a[0] + int(g.bien.sum()), a[1] + len(g), a[2] + int(g.sesion.nunique())]
    return m


def marcador(notas: list[dict]) -> dict:
    """Por paso, lo que lleva en vivo junto a lo que acertaría repartir al azar los mismos lados y decir siempre «sube»."""
    out = {}
    for p in an.PASOS:
        x = [n for n in notas if n["pasos"][p] is not None]
        if x:
            sube = np.array([n["fin_pct"] > 0 for n in x])
            lado = np.array([n["lados"][p] for n in x])
            base = np.mean([n["p_toca"] for n in x]) if p == "objetivo" else an.al_azar(lado, sube.mean())
            out[p] = {"n": len(x), "acierto": round(float(np.mean([n["pasos"][p] for n in x])), 4), "base": round(float(base), 4),
                      "siempre_sube": None if p == "objetivo" else round(float(sube.mean()), 4)}
    return out


def calificar(pasadas: list[dict], diarias: dict[str, pd.DataFrame], cerradas: list[str]) -> list[dict]:
    out = []
    for x in pasadas:
        i = cerradas.index(x["sesion"]) + an.PLAZO if x["sesion"] in cerradas else len(cerradas)
        if i >= len(cerradas) or x["activo"] not in diarias:
            continue
        d = diarias[x["activo"]]
        sigue = d.reindex(pd.DatetimeIndex(cerradas[i - an.PLAZO + 1:i + 1]))
        base = d.close.get(pd.Timestamp(x["sesion"]))
        if base is None or sigue.isna().any().any():
            continue
        r = {p: {"lado": x["lados"][p]} for p in an.PASOS} | {"objetivo": x["objetivo"]}
        n = an.calificar(r, sigue.to_numpy(float), float(base))
        out.append({"activo": x["activo"], "sesion": x["sesion"], "vencio": cerradas[i], "lados": x["lados"], "clave": x["clave"],
                    "p_toca": x["objetivo"] and x["objetivo"]["p_toca"], **n, "bien": bool(x["inclina"] * n["fin_pct"] > 0)})
    return out


def anotable(a: str, r: dict, ahora: datetime) -> dict:
    lados = {p: (r[p] or {"lado": 0})["lado"] for p in an.PASOS}
    lado = r["conclusion"]["inclina"]
    return {"activo": a, "sesion": r["sesion"], "creado": ahora.isoformat(timespec="seconds"), "lados": lados, "inclina": lado,
            "clave": an.clave(lado, *(lados[p] for p in ("tendencia", "parecido", "corto"))) if lado else "",
            "objetivo": r["objetivo"] and {k: r["objetivo"][k] for k in ("lado", "toca_pct", "desmiente_pct", "p_toca")},
            "accion": r["conclusion"]["accion"], "credibilidad": r["credibilidad"] and r["credibilidad"]["p"]}


def correr(ahora: datetime, bajar=None) -> dict | None:
    bajar = bajar or _barras
    corte = pd.Timestamp(ahora - RETRASO + timedelta(seconds=60))
    hoy = pd.Timestamp(ahora).tz_convert(ZONA).date()
    ses = sesiones(hoy - timedelta(days=RECIENTE), hoy + timedelta(days=25))
    ses.index = pd.DatetimeIndex(ses.index).tz_localize(None)
    cerradas = [str(x.date()) for x in ses.index[ses.market_close <= corte]]
    ultima = cerradas[-1]
    previo = json.loads(ARCHIVO.read_text(encoding="utf-8")) if ARCHIVO.exists() else {}
    if previo.get("sesion") == ultima:
        print(f"La lectura de {ultima} ya está hecha.")
        return None
    cal = json.loads(CALIBRACION.read_text(encoding="utf-8"))
    utc = lambda x: pd.Timestamp(x).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    i = len(cerradas) - 1
    fin = ses.market_close.iloc[i]
    # Lo que corre a mitad de sesión no ve la vela diaria de hoy: aún no cierra.
    diarias = {a: d.loc[:ultima] for a, d in _diarias(bajar, utc(ses.market_open.iloc[0]), utc(corte)).items()}
    antes = _diarias(bajar, *ANTES)
    b = bajar("15Min", utc(ses.market_open.iloc[max(i - 3, 0)]), utc(fin))
    b = b.loc[b.timestamp + VELA <= fin]
    cortas = {x.date() for x, s in ses.iterrows() if s.market_close - s.market_open < pd.Timedelta(hours=6)}
    cortos = {a: lo_corto(ojos.panel(g, a, cortas)) for a, g in b.groupby("symbol")}

    notas = [x for r in sorted(NOTAS.glob("*.jsonl")) for x in leer(r)]
    vistas = {(x["activo"], x["sesion"]) for x in notas}
    pasadas = [x for r in sorted(LECTURAS.glob("*.jsonl"))[-3 * an.PLAZO:] for x in leer(r) if (x["activo"], x["sesion"]) not in vistas]
    nuevas = calificar(pasadas, diarias, cerradas)
    for v in sorted({x["vencio"] for x in nuevas}):
        anotar(NOTAS / f"{v}.jsonl", [x for x in nuevas if x["vencio"] == v])
    notas += nuevas

    memoria = con_lo_vivo(cal["memoria"], notas)
    horas = [utc(x) for x in ses.market_close.iloc[i + 1:i + 1 + an.PLAZO]]
    lecturas = {}
    for a, d in diarias.items():
        k = cortos.get(a)
        if not len(d) or str(d.index[-1].date()) != ultima or k is None or pd.Timestamp(ultima) not in k.index:
            continue
        r = an.leer(d, *k.loc[pd.Timestamp(ultima)].to_numpy(float), memoria, antes.get(a))
        if r:
            lecturas[a] = r | {"vence": horas[-1], "horas": horas}
    creado = datetime.now(UTC) if bajar is _barras else ahora
    # Solo cuenta lo anotado antes de que abra la sesión siguiente; lo que llegue tarde se muestra, pero no lleva nota.
    a_tiempo = pd.Timestamp(creado) < ses.market_open.iloc[i + 1]
    if a_tiempo and lecturas:
        anotar(LECTURAS / f"{ultima}.jsonl", [anotable(a, r, creado) for a, r in lecturas.items()])
    out = {"version": cal["version"], "cuando": creado.isoformat(timespec="seconds"), "sesion": ultima, "a_tiempo": bool(a_tiempo),
           "limites": "Lectura del gráfico en simulación. Explica; no es una orden ni vota en el consejo.",
           "marcador": {p: x | {"origen": "historia"} for p, x in cal["marcador"].items()}, "marcador_vivo": marcador(notas),
           "notas": [{k: x[k] for k in ("activo", "sesion", "vencio", "pasos", "fallo", "paso", "fin_pct")} for x in notas[-MOSTRAR:]], "activos": lecturas}
    if not lecturas:
        print(f"Sin velas completas de {ultima}: se intentará en la próxima corrida.")
        return None
    ARCHIVO.parent.mkdir(parents=True, exist_ok=True)
    ARCHIVO.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"{len(lecturas)} lecturas de {ultima} y {len(nuevas)} calificadas.")
    return out


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    load_dotenv(RAIZ / ".env")
    correr(datetime.now(UTC))


if __name__ == "__main__":
    main()
