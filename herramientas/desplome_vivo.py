"""Seguimiento sin órdenes de LAB-R12: comprar la cripto que cae 15 % en 24 horas y vender 24 horas después.

Anota desde el 30-dic-2026 (adenda de investigacion/LAB_R12.md), entrando una hora tarde y con costo de 1 %. No vota ni opera.
Uso: uv run python -m herramientas.desplome_vivo"""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from herramientas.labfd1 import resumir
from herramientas.labr1 import por_dia

RAIZ = Path(__file__).resolve().parents[1]
ESTADO, INFORME = RAIZ / "salidas" / "desplome_vivo.json", RAIZ / "coordinacion" / "Desplome.md"
VIVO = "https://data-api.binance.vision/api/v3/klines?symbol={}USDT&interval=1h&limit=1000"
GRANDES = ("ETH", "LTC", "XRP", "BCH", "LINK", "DOGE", "SOL", "AVAX")
MONEDAS = (*GRANDES, "BNB", "NEO", "QTUM", "ADA", "IOTA", "XLM", "ONT", "TRX", "ETC", "ICX", "ATOM", "ALGO", "DOT", "UNI", "FIL", "AAVE", "THETA", "XTZ", "DASH", "ZEC")
DESDE = pd.Timestamp("2026-12-30")
CAIDA, HORAS, TARDA, COSTO, DIAS = 0.15, 24, 1, 0.01, 60


def traer(x: str) -> pd.Series:
    """Cierres por hora ya terminados; el índice es la hora en que cierra la vela (UTC)."""
    with urllib.request.urlopen(VIVO.format(x), timeout=30) as f:
        v = json.loads(f.read())
    s = pd.Series([float(k[4]) for k in v], pd.to_datetime([k[0] for k in v], unit="ms") + pd.Timedelta(hours=1))
    return s[s.index <= datetime.now(UTC).replace(tzinfo=None)]


def anotar(x: str, s: pd.Series, estado: dict) -> None:
    """Señales nuevas y cierres. Lo ya anotado no se rehace. El azar es la media de 24 horas de los 30 días anteriores a la señal."""
    ops = estado.setdefault("operaciones", [])
    s = s.reindex(pd.date_range(s.index[0], s.index[-1], freq="h")).ffill(limit=3)
    mias = [o for o in ops if o["activo"] == x]
    libre = max([pd.Timestamp(o["sale"]) for o in mias], default=DESDE)
    baja = s / s.shift(HORAS) - 1
    for t in baja.index[(baja <= -CAIDA) & (baja.index >= libre)]:
        if t < libre or t + pd.Timedelta(hours=TARDA) not in s.index:
            continue
        antes = (s / s.shift(HORAS) - 1)[t - pd.Timedelta(days=30):t]
        libre = t + pd.Timedelta(hours=TARDA + HORAS)
        nueva = {"activo": x, "senal": str(t), "entra": float(s[t + pd.Timedelta(hours=TARDA)]), "caida": round(float(baja[t]), 5), "sale": str(libre), "azar": round(float(antes.mean()), 6)}
        ops.append(nueva)
        mias.append(nueva)
    for o in mias:
        if "bruto" not in o and pd.Timestamp(o["sale"]) in s.index:
            o["bruto"] = round(float(s[pd.Timestamp(o["sale"])]) / o["entra"] - 1, 6)


def tabla(ops: list[dict]) -> pd.DataFrame:
    t = pd.DataFrame([o for o in ops if "bruto" in o])
    if t.empty:
        return t
    return t.assign(fecha=[pd.Timestamp(x).date() for x in t.senal], neto=t.bruto - COSTO, x=t.bruto - COSTO - t.azar, costo=COSTO).sort_values("senal", ignore_index=True)


def veredicto(t: pd.DataFrame) -> str:
    """Se juzga una sola vez, con los primeros 60 días con señal."""
    dias = sorted(set(t.fecha)) if len(t) else []
    if len(dias) < DIAS:
        return f"Todavía no se juzga: van {len(dias)} de {DIAS} días con señal."
    r = resumir(por_dia(t[t.fecha <= dias[DIAS - 1]]))
    if min(r["x"], r["neto"]) <= 0:
        return f"**Se descarta:** en {DIAS} días con señal no ganó."
    return "**Se propone a Rivera:** gana y p < 0,05." if r["p"] < 0.05 else f"**No demostrado** en {DIAS} días con señal."


def informe(estado: dict) -> str:
    ops = estado.get("operaciones", [])
    t = tabla(ops)
    L = ["# Comprar la cripto que cae 15 % en un día · seguimiento sin órdenes", "",
         (f"Compra ficticia una hora después de que una de {len(MONEDAS)} criptos caiga 15 % en 24 horas, y venta 24 horas después, con costo de 1 %. "
          "La regla salió de [LAB-R12](../investigacion/LAB_R12.md) y no cambia. No opera ni vota."), "", veredicto(t), ""]
    abiertas = [o for o in ops if "bruto" not in o]
    L += ["Abiertas ahora: " + (", ".join(f"{o['activo']} (cayó {-100 * o['caida']:.0f} %)" for o in abiertas) or "ninguna") + ".", ""]
    if len(t):
        L += ["| mes | operaciones | acierta | neto por operación | exceso por operación | peor |", "|---|---:|---:|---:|---:|---:|"]
        grupos = [*t.groupby([f"{f:%Y-%m}" for f in t.fecha]), ("**todo**", t), ("solo las grandes", t[t.activo.isin(GRANDES)])]
        L += [f"| {m} | {len(g)} | {100 * (g.neto > 0).mean():.0f} % | {100 * g.neto.mean():+.1f} % | {100 * g.x.mean():+.1f} % | {100 * g.neto.min():.0f} % |" for m, g in grupos if len(g)]
        L.append("")
    if estado.get("sin_datos"):
        L += ["Sin datos en la última pasada: " + ", ".join(estado["sin_datos"]) + ".", ""]
    return "\n".join(L)


def seguir(estado: dict, pedir=traer) -> dict:
    estado["sin_datos"] = []
    for x in MONEDAS:
        try:
            s = pedir(x)
            if len(s) < HORAS + 2:
                raise ValueError("faltan velas")
            anotar(x, s, estado)
        except (OSError, ValueError, urllib.error.URLError):
            estado["sin_datos"].append(x)
    return estado


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    estado = seguir(json.loads(ESTADO.read_text(encoding="utf-8")) if ESTADO.exists() else {})
    ESTADO.parent.mkdir(parents=True, exist_ok=True)
    ESTADO.write_text(json.dumps(estado, ensure_ascii=False, indent=1), encoding="utf-8")
    txt = informe(estado)
    INFORME.write_text(txt, encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main()
