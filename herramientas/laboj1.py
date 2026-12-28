"""LAB-OJ1: ¿se puede saber, mirando el gráfico, si el máximo y el mínimo del día ya se hicieron, y hasta dónde
podrían llegar? (protocolo en investigacion/LAB_OJ1.md). Aprende en 2016–2021 y se juzga una vez en 2022–2024.
Descarga las velas SIP de 15 minutos de los 79 activos (no se versionan) y guarda la calibración para el observador.
Uso: uv run python -m herramientas.laboj1 CARPETA"""

from __future__ import annotations

import json
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal
import requests

from herramientas.lab4 import RAIZ
from herramientas.lab39 import bootstrap
from herramientas.red import reintentar
from probable import dias, ojos

RESULTADOS = RAIZ / "investigacion" / "LAB_OJ1_resultados.md"
CALIBRACION = RAIZ / "calibraciones" / "ojos.json"
INICIO, CORTE, FIN = "2016-01-01", "2022-01-01", "2025-01-01"
SEMILLA = 81223
VISTAS = ("hora", "distancia", "ojos")
# Segundos entre pedidos: 150 por minuto como mucho, bajo el límite de 200, para no estorbar a la cuenta paper. Alpaca
# cuenta minutos (no velas de 15) en cada página, así que los 79 activos son unas 10.000 páginas: algo más de una hora.
PAUSA = 0.4
ESPERAS = 30  # veces que se espera un minuto si otro trabajo agotó el cupo
_turno, _ultimo = threading.Lock(), [0.0]


def _pedir(params: dict) -> dict:
    for _ in range(ESPERAS):
        with _turno:
            time.sleep(max(0.0, _ultimo[0] + PAUSA - time.monotonic()))
            _ultimo[0] = time.monotonic()
        r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=params, timeout=60,
                         headers={"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"],
                                  "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
        if r.status_code != 429:
            break
        with _turno:  # el cupo es de toda la cuenta: callan todos los hilos un minuto y dejan paso a lo que corre en vivo
            _ultimo[0] = max(_ultimo[0], time.monotonic() + 60)
    r.raise_for_status()
    return r.json()


def velas(simbolo: str, carpeta: Path) -> pd.DataFrame:
    """Velas SIP de 15 min de la sesión regular, 2016–2024. Nunca pide 2025 en adelante."""
    ruta = carpeta / f"ojos_{simbolo.lower()}_15m.parquet"
    if ruta.exists():
        return pd.read_parquet(ruta)
    partes, pagina = [], None
    while True:
        d = reintentar(lambda pagina=pagina: _pedir({
            "symbols": simbolo, "timeframe": "15Min", "start": f"{INICIO}T00:00:00Z", "end": "2024-12-31T23:59:00Z",
            "feed": "sip", "adjustment": "all", "limit": 10000, **({"page_token": pagina} if pagina else {})}))
        b = pd.DataFrame(d.get("bars", {}).get(simbolo, []))
        if len(b):
            t = pd.to_datetime(b.t, utc=True).dt.tz_convert("America/New_York")
            m = t.dt.hour * 60 + t.dt.minute
            partes.append(b.loc[(m >= 570) & (m < 960)])
        pagina = d.get("next_page_token")
        if not pagina:
            break
    b = pd.concat(partes, ignore_index=True).rename(
        columns={"t": "timestamp", "o": "open", "h": "high", "l": "low", "c": "close", "v": "volume", "vw": "vwap"})
    b = b[["timestamp", "open", "high", "low", "close", "volume", "vwap"]].assign(
        timestamp=lambda x: pd.to_datetime(x.timestamp, utc=True))
    carpeta.mkdir(parents=True, exist_ok=True)
    b.to_parquet(ruta, index=False)
    print(f"{simbolo}: {len(b):,} velas en {len(partes)} páginas", flush=True)
    return b


def cortas(desde: str, hasta: str) -> set:
    """Fechas con cierre anticipado de la NYSE."""
    s = mcal.get_calendar("NYSE").schedule(desde, hasta, tz="America/New_York")
    return {i.date() for i, c in s.market_close.items() if c.hour < 16}


def pinball(y: np.ndarray, q: np.ndarray, a: float) -> np.ndarray:
    return np.where(y >= q, a * (y - q), (1 - a) * (q - y))


def medir(v: pd.DataFrame) -> pd.DataFrame:
    """Pérdidas por fila: Brier de cada vista y pinball (pb, media de 10/50/90) de la banda y de su base."""
    fin = np.maximum(v.c + v.sube, v.ext).to_numpy(float)
    out = {f"b_{x}": (v[f"p_{x}"] - v.y) ** 2 for x in VISTAS}
    for nombre in ("q", "base"):
        out[f"pin_{nombre}"] = 1e4 * np.mean(
            [pinball(fin, v[f"{nombre}{int(100 * a)}"].to_numpy(float), a) for a in ojos.CUANTILES], axis=0)
        out[f"bajo90_{nombre}"] = (fin <= v[f"{nombre}90"].to_numpy(float) + 1e-12).astype(float)
    return v[["activo", "fecha", "franja", "y", "d", *[f"p_{x}" for x in VISTAS]]].assign(**out)


def contraste(e: pd.DataFrame, a: str, b: str) -> dict:
    """¿`a` pierde menos que `b`? Una observación por sesión (los activos del mismo día no son independientes)."""
    dif = (e[b] - e[a]).groupby(e.fecha).mean().sort_index()
    r = bootstrap(dif.to_numpy(), bloque=10, semilla=SEMILLA)
    return {**r, "a": float(e[a].groupby(e.fecha).mean().mean()), "b": float(e[b].groupby(e.fecha).mean().mean())}


def holm(ps: dict[str, float], alfa: float = 0.05) -> dict[str, bool]:
    out, sigue = {}, True
    for i, (k, p) in enumerate(sorted(ps.items(), key=lambda kv: kv[1])):
        sigue = sigue and p < alfa / (len(ps) - i)
        out[k] = sigue
    return out


def main(carpeta: Path) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    cts = cortas(INICIO, "2024-12-31")
    with ThreadPoolExecutor(4) as ej:
        barras = dict(zip(dias.UNIVERSO, ej.map(lambda a: velas(a, carpeta), dias.UNIVERSO)))
    paneles = [ojos.panel(b, a, cts) for a, b in barras.items()]
    del barras
    print(f"{len(paneles)} activos descargados", flush=True)
    prf = ojos.perfil(paneles, "2021-12-31")
    cal = {"version": "ojos-v1", "aprendido": "2016–2021, velas SIP de 15 min", "perfil": prf.tolist(), "lados": {}}
    partes, n_dis = [], 0
    for nombre, lado in ojos.LADOS.items():
        t = ojos.tabla(paneles, prf, lado)
        # Solo sesiones enteras de 26 velas con su resultado; las de cierre anticipado no entran al estudio.
        t = t.loc[t.y.notna() & (t.franja == t.k)]
        dis, ver = t.loc[t.fecha < CORTE], t.loc[(t.fecha >= CORTE) & (t.fecha < FIN)]
        n_dis += len(dis)
        cal["lados"][nombre] = ojos.entrenar(dis)
        partes.append(medir(ojos.mirar(ver, cal["lados"][nombre])).assign(lado=nombre))
        if nombre == "max":
            m = cal["lados"][nombre]["ojos"]
            print("pesos listos", len(m["b"]), flush=True)
        del t, dis, ver
    e = pd.concat(partes, ignore_index=True)
    h = {"H1": contraste(e, "b_ojos", "b_hora"), "H2": contraste(e, "b_ojos", "b_distancia"),
         "H3": contraste(e, "pin_q", "pin_base")}
    pasa = holm({k: v["p"] for k, v in h.items()})
    cal["veredicto"] = {k: {"pasa": bool(pasa[k]), "p": v["p"], "mejora_%": 100 * v["media"] / v["b"]} for k, v in h.items()}
    escribir(e, h, pasa, n_dis)
    CALIBRACION.write_text(json.dumps(cal, separators=(",", ":"), default=float), encoding="utf-8")


def fila_h(k: str, que: str, h: dict, pasa: dict, dec: int) -> str:
    v = h[k]
    return (f"| {k} | {que} | {v['a']:.{dec}f} | {v['b']:.{dec}f} | {100 * v['media'] / v['b']:+.1f} % | {v['p']:.4f} | "
            f"{'pasa' if pasa[k] else 'no pasa'} |")


def escribir(e: pd.DataFrame, h: dict, pasa: dict, n_dis: int) -> None:
    L = ["# LAB-OJ1 · ¿ya se hizo el máximo o el mínimo del día? (resultados)", "",
         (f"{e.activo.nunique()} activos, velas SIP de 15 min. Aprende en 2016–2021 ({n_dis:,} miradas), se juzga en "
         f"2022–2024 ({len(e):,} miradas en {e.fecha.nunique()} sesiones). 2025 en adelante sigue sellado."), "",
         "| hipótesis | qué compara | error con ojos | error de la base | mejora | p | Holm |", "|---|---|---|---|---|---|---|",
         fila_h("H1", "«ya se hizo»: ojos frente a mirar solo la hora (Brier)", h, pasa, 4),
         fila_h("H2", "«ya se hizo»: ojos frente a hora + distancia al extremo (Brier)", h, pasa, 4),
         fila_h("H3", "hasta dónde llega: banda por volatilidad frente a extensión típica del activo a esa hora (pinball, pb)",
                h, pasa, 2), "",
         "## Cuándo se puede confiar (2022–2024)", "",
         "«Seguro» = la vista da 80 % o más a una de las dos respuestas (ya se hizo / falta romperlo).", "",
         "| vista | % de miradas en que está seguro | acierto cuando está seguro | acierto en todas |", "|---|---|---|---|"]
    for x in VISTAS:
        p = e[f"p_{x}"]
        seg = (p >= 0.8) | (p <= 0.2)
        ok = (p >= 0.5) == (e.y == 1)
        L.append(f"| {x} | {100 * seg.mean():.0f} % | {100 * ok[seg].mean():.1f} % | {100 * ok.mean():.1f} % |")
    L += ["", "## Por hora de Nueva York (2022–2024, los dos lados)", "",
          "| hora | extremo ya hecho | acierto hora | acierto distancia | acierto ojos | Brier hora | Brier distancia | Brier ojos |",
          "|---|---|---|---|---|---|---|---|"]
    for k in range(ojos.DESDE, ojos.HASTA + 1, 2):
        g = e.loc[e.franja == k]
        m = 570 + 15 * (k + 1)
        ac = [100 * ((g[f"p_{x}"] >= 0.5) == (g.y == 1)).mean() for x in VISTAS]
        L.append(f"| {m // 60}:{m % 60:02d} | {100 * g.y.mean():.0f} % | " + " | ".join(f"{a:.0f} %" for a in ac) + " | "
                 + " | ".join(f"{g[f'b_{x}'].mean():.3f}" for x in VISTAS) + " |")
    L += ["", "## Calibración de «ojos»: lo que dice frente a lo que pasa", "", "| dice | miradas | pasó |", "|---|---|---|"]
    for i, g in e.groupby(np.minimum((e.p_ojos * 10).astype(int), 9)):
        L.append(f"| {10 * i}–{10 * i + 10} % | {len(g):,} | {100 * g.y.mean():.1f} % |")
    L += ["", "## Por año y lado", "", "| año | lado | Brier hora | Brier distancia | Brier ojos | pinball base | pinball banda | bajo el 90 % (nominal 90) |",
          "|---|---|---|---|---|---|---|---|"]
    for (a, lado), g in e.groupby([e.fecha.dt.year, "lado"]):
        L.append(f"| {a} | {lado} | {g.b_hora.mean():.4f} | {g.b_distancia.mean():.4f} | {g.b_ojos.mean():.4f} | "
                 f"{g.pin_base.mean():.2f} | {g.pin_q.mean():.2f} | {100 * g.bajo90_q.mean():.1f} % |")
    por = e.groupby("activo")[["b_distancia", "b_ojos", "pin_base", "pin_q"]].mean()
    L += ["", (f"Activos en que «ojos» mejora a «distancia»: {(por.b_ojos < por.b_distancia).sum()} de {len(por)}. "
          f"Activos en que la banda mejora a su base: {(por.pin_q < por.pin_base).sum()} de {len(por)}."), "",
          ("Lectura: saber que el extremo ya se hizo es información de riesgo (hasta dónde puede ir en contra). No dice "
          "si conviene comprar o vender, y aquí no se probó ninguna operación.")]
    RESULTADOS.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L), flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "datos")
