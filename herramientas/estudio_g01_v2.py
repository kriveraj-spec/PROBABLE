"""Evaluación de G01 v2, etapa 1 (investigacion/G01_v2.md). Uso:
    uv run python -m herramientas.estudio_g01_v2 [--max-minutos 9]

Pide a Alpaca una cotización SIP por entrada y por salida, con caché reanudable en datos/. Si se
agota --max-minutos, guarda lo hecho y sale con código 3: basta con volver a correrlo. Con todas
las cotizaciones, escribe salidas/g01_v2.md (carpeta ignorada). Nunca usa la prueba final.
"""

import argparse
import os
import sys
import time
import warnings
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from alpaca.data.enums import DataFeed
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockQuotesRequest
from dotenv import load_dotenv

from probable import g01

warnings.filterwarnings("ignore", category=FutureWarning)
RAIZ = Path(__file__).resolve().parents[1]
DATOS = RAIZ / "datos"
CACHE = DATOS / "g01v2_cotizaciones_sip.parquet"
INICIO_PRUEBA = date(2025, 1, 2)
SIMBOLOS = ["SPY", "QQQ", "IWM", "DIA", "XLF", "XLK", "XLE", "XLV", "TLT", "GLD"]
CONFIRMATORIOS = [s for s in SIMBOLOS if s != "SPY"]  # SPY 2016–2024 ya se exploró en v1
NO_ACCIONES = {"TLT", "GLD"}
EXCLUIR = ("09:30",)
INICIOS = {"sip": "20160101", "iex": "20200727"}
PAUSA = 0.305  # 200 pedidos por minuto en el plan gratuito


def cargar(simbolo: str, feed: str) -> pd.DataFrame:
    archivo = DATOS / f"{simbolo.lower()}_15m_{feed}_{INICIOS[feed]}_20250101.parquet"
    b = g01.sesion_regular(pd.read_parquet(archivo))
    assert b["sesion"].max() < INICIO_PRUEBA, "la etapa 1 no puede ver la prueba final"
    op = g01.oportunidades(b, EXCLUIR)
    op = op[op["volumen_suficiente"]].copy()
    op["activo"], op["feed"] = simbolo, feed
    op["estrato"] = simbolo + " " + op["franja"]
    return op


def leer_cache() -> pd.DataFrame:
    if CACHE.exists():
        c = pd.read_parquet(CACHE)
        c["instante"] = pd.to_datetime(c["instante"], utc=True)
        return c
    return pd.DataFrame(columns=["simbolo", "instante", "hora_cot", "compra", "venta"])


def completar_cache(pedidos: set[tuple[str, pd.Timestamp]], max_minutos: float) -> bool:
    cache = leer_cache()
    hechos = set(zip(cache["simbolo"], cache["instante"], strict=True))
    faltan = sorted(pedidos - hechos, key=lambda x: (x[1], x[0]))
    print(f"cotizaciones: {len(hechos & pedidos)} en caché, faltan {len(faltan)}", flush=True)
    if not faltan:
        return True
    load_dotenv(RAIZ / ".env")
    cli = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    limite, nuevas, ultimo = time.monotonic() + 60 * max_minutos, [], 0.0

    def guardar() -> None:
        nonlocal cache, nuevas
        if nuevas:
            cache = pd.concat([cache, pd.DataFrame(nuevas)], ignore_index=True)
            cache.to_parquet(CACHE, index=False)
            nuevas = []

    for k, (simbolo, t) in enumerate(faltan):
        if time.monotonic() > limite:
            guardar()
            print(f"pausa por tiempo: faltan {len(faltan) - k}", flush=True)
            return False
        time.sleep(max(0.0, ultimo + PAUSA - time.monotonic()))
        ultimo = time.monotonic()
        q = cli.get_stock_quotes(StockQuotesRequest(
            symbol_or_symbols=simbolo, start=t.to_pydatetime(),
            end=(t + pd.Timedelta("1min")).to_pydatetime(), feed=DataFeed.SIP, limit=1))
        q = q.data.get(simbolo, [])
        nuevas.append({"simbolo": simbolo, "instante": t,
                       "hora_cot": q[0].timestamp if q else pd.NaT,
                       "compra": q[0].bid_price if q else np.nan,
                       "venta": q[0].ask_price if q else np.nan})
        if k % 500 == 499:
            guardar()
            print(f"  {k + 1}/{len(faltan)}", flush=True)
    guardar()
    return True


def con_rendimiento(op: pd.DataFrame, cache: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    q = cache.drop_duplicates(["simbolo", "instante"]).set_index(["simbolo", "instante"])
    op = op.copy()
    op["entrada"] = q["venta"].reindex(list(zip(op["activo"], op["decision"], strict=True))).to_numpy()
    op["salida_px"] = q["compra"].reindex(list(zip(op["activo"], op["salida"], strict=True))).to_numpy()
    ok = op["entrada"].gt(0) & op["salida_px"].gt(0)
    op = op[ok].reset_index(drop=True)
    op["r"] = op["salida_px"] / op["entrada"] - 1
    return op, int((~ok).sum())


def pct(x: float) -> str:
    return f"{100 * x:.3f}"


def bloque(op: pd.DataFrame) -> dict:
    r, b = op["r"], op["regla_b"]
    coef, p = g01.efecto_b_agrupado(op, r)
    ctrl = g01.control_igual_frecuencia(op, r, por="estrato")
    plac = g01.placebo_rango(op, r, por="estrato")
    return {"A": len(op), "B": int(b.sum()), "media A": pct(r.mean()), "media B": pct(r[b].mean()),
            "A sin B": pct(r[~b].mean()), "coef B": pct(coef), "p agrupado": f"{p:.4f}",
            "placebo": pct(plac), "control": pct(ctrl.mean()),
            "p control": f"{(ctrl >= r[b].mean()).mean():.3f}",
            "mediana B": pct(r[b].median()), "sesiones": op["sesion"].nunique(),
            "_coef": coef, "_p": p, "_b": r[b].mean(), "_plac": plac}


def tabla(filas: list[tuple[str, dict]]) -> list[str]:
    cols = [c for c in filas[0][1] if not c.startswith("_")]
    out = ["| Muestra | " + " | ".join(cols) + " |", "|" + "---|" * (len(cols) + 1)]
    out += [f"| {n} | " + " | ".join(str(d[c]) for c in cols) + " |" for n, d in filas]
    return out


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-minutos", type=float, default=9.0)
    args = ap.parse_args()

    ops = pd.concat([cargar(s, f) for s in SIMBOLOS for f in INICIOS], ignore_index=True)
    pedidos = set(zip(ops["activo"], ops["decision"], strict=True)) | set(
        zip(ops["activo"], ops["salida"], strict=True))
    if not completar_cache(pedidos, args.max_minutos):
        sys.exit(3)
    op, sin_cot = con_rendimiento(ops, leer_cache())

    sip, iex = op[op["feed"] == "sip"], op[op["feed"] == "iex"]
    conf = sip[sip["activo"].isin(CONFIRMATORIOS)].reset_index(drop=True)
    rep = iex[iex["activo"].isin(CONFIRMATORIOS)].reset_index(drop=True)
    e, ri = bloque(conf), bloque(rep)

    por_etf = []
    for s in SIMBOLOS:
        sub = sip[sip["activo"] == s]
        rb, ra = sub.loc[sub["regla_b"], "r"], sub.loc[~sub["regla_b"], "r"]
        por_etf.append((s, len(sub), len(rb), rb.mean() - ra.mean(), rb.mean()))
    positivos = sum(1 for s, _, _, d, _ in por_etf if s in CONFIRMATORIOS and d > 0)

    criterios = [
        ("1. coef B > 0 con p < 0,05 (agrupado)", e["_coef"] > 0 and e["_p"] < 0.05,
         f"coef {e['coef B']} %, p {e['p agrupado']}"),
        ("2. media de B > 0 neta", e["_b"] > 0, f"{e['media B']} %"),
        ("3. B > placebo de rango", e["_b"] > e["_plac"], f"{e['media B']} vs {e['placebo']} %"),
        ("4. B − (A sin B) > 0 en ≥ 6 de 9 ETF", positivos >= 6, f"{positivos} de 9"),
        ("5. réplica IEX con coef > 0", ri["_coef"] > 0,
         f"coef {ri['coef B']} %, p {ri['p agrupado']}"),
    ]
    aprobada = all(ok for _, ok, _ in criterios)

    def sub(df: pd.DataFrame) -> dict:
        return bloque(df.reset_index(drop=True))

    conf["anio"] = pd.to_datetime(conf["sesion"]).dt.year
    lineas = ["# G01 v2 · resultados de la etapa 1", "",
              ("Rendimientos en % por oportunidad a 4 h, netos del diferencial SIP. Sin la vela de "
              "las 9:30 ET. Protocolo: investigacion/G01_v2.md."), "",
              "## Criterios", "", "| Criterio | Cumple | Valor |", "|---|---|---|",
              *[f"| {n} | {'sí' if ok else 'no'} | {v} |" for n, ok, v in criterios], "",
              f"**Etapa 1: {'APROBADA, pasa a la prueba final' if aprobada else 'NO aprobada'}**",
              "", "## Muestras", "",
              *tabla([("9 ETF SIP 2016–2024 (confirmatoria)", e), ("9 ETF IEX 2020–2024", ri),
                      ("SPY SIP v2 (ya explorado)", sub(sip[sip["activo"] == "SPY"])),
                      ("7 ETF de acciones SIP", sub(conf[~conf["activo"].isin(NO_ACCIONES)])),
                      ("TLT y GLD SIP", sub(conf[conf["activo"].isin(NO_ACCIONES)]))]),
              "", "## Por ETF (SIP)", "", "| ETF | A | B | B − (A sin B) | media B |",
              "|---|---|---|---|---|",
              *[f"| {s} | {a} | {nb} | {pct(d)} | {pct(mb)} |" for s, a, nb, d, mb in por_etf],
              "", "## Por año (9 ETF, SIP)", "", "| Año | A | B | B − (A sin B) | media B |",
              "|---|---|---|---|---|"]
    for anio, g in conf.groupby("anio"):
        bb = g["regla_b"]
        lineas.append(f"| {anio} | {len(g)} | {int(bb.sum())} | "
                      f"{pct(g.loc[bb, 'r'].mean() - g.loc[~bb, 'r'].mean())} | "
                      f"{pct(g.loc[bb, 'r'].mean())} |")
    lineas += ["", f"Oportunidades excluidas por falta de cotización: {sin_cot}."]
    salida = RAIZ / "salidas" / "g01_v2.md"
    salida.parent.mkdir(exist_ok=True)
    salida.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print("\n".join(lineas))


if __name__ == "__main__":
    main()
