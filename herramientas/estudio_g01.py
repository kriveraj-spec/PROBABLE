"""Evaluación de G01 v1 (investigacion/G01_v1.md). Uso:
    uv run python -m herramientas.estudio_g01

Lee barras de datos/, pide a Alpaca una cotización SIP por entrada y por salida (con caché en
datos/), y escribe el resumen en salidas/g01_v1.md (carpeta ignorada). Nunca usa la prueba final.
"""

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
CACHE = DATOS / "g01_cotizaciones_sip.parquet"
INICIO_PRUEBA = date(2025, 1, 2)
PERIODOS = [("diseno", date(2016, 1, 1), date(2020, 7, 27)),
            ("desarrollo", date(2020, 7, 27), date(2023, 1, 1)),
            ("validacion", date(2023, 1, 1), INICIO_PRUEBA)]


def periodo(d: date) -> str:
    for nombre, ini, fin in PERIODOS:
        if ini <= d < fin:
            return nombre
    raise ValueError("fecha en la prueba final: prohibido en v1")


def cotizaciones(instantes: list[pd.Timestamp]) -> pd.DataFrame:
    cache = pd.read_parquet(CACHE) if CACHE.exists() else pd.DataFrame(
        columns=["instante", "hora_cot", "compra", "venta"])
    hechos = set(pd.to_datetime(cache["instante"], utc=True))
    faltan = [t for t in instantes if t not in hechos]
    if faltan:
        load_dotenv(RAIZ / ".env")
        cli = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
        nuevas = []
        for k, t in enumerate(faltan):
            q = cli.get_stock_quotes(StockQuotesRequest(
                symbol_or_symbols="SPY", start=t.to_pydatetime(),
                end=(t + pd.Timedelta("1min")).to_pydatetime(), feed=DataFeed.SIP, limit=1))
            q = q.data.get("SPY", [])
            nuevas.append({"instante": t, "hora_cot": q[0].timestamp if q else pd.NaT,
                           "compra": q[0].bid_price if q else np.nan,
                           "venta": q[0].ask_price if q else np.nan})
            time.sleep(0.31)  # bajo el límite de 200 por minuto del plan gratuito
            if k % 200 == 199:
                print(f"  {k + 1}/{len(faltan)} cotizaciones", flush=True)
        cache = pd.concat([cache, pd.DataFrame(nuevas)], ignore_index=True)
        cache.to_parquet(CACHE, index=False)
    cache["instante"] = pd.to_datetime(cache["instante"], utc=True)
    return cache.drop_duplicates("instante").set_index("instante")


def resumen(op: pd.DataFrame, nombre: str) -> list[str]:
    r = op["r"]
    b = op["regla_b"]
    if b.sum() < 5:
        return [f"| {nombre} | {len(op)} | {int(b.sum())} | insuficiente | | | | | |"]
    ctrl = g01.control_igual_frecuencia(op, r)
    media_b = r[b].mean()
    p = float((ctrl >= media_b).mean())
    plac = g01.placebo_rango(op, r)
    recorte = r[b].clip(r[b].quantile(0.05), r[b].quantile(0.95)).mean()
    return [(f"| {nombre} | {len(op)} | {int(b.sum())} | {100 * r.mean():.3f} | "
            f"{100 * media_b:.3f} | {100 * ctrl.mean():.3f} | {p:.3f} | {100 * plac:.3f} | "
            f"{100 * (media_b - r[~b].mean()):.3f} | {100 * r[b].median():.3f} | "
            f"{100 * recorte:.3f} |")]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    lineas = ["# G01 v1 · resultados (diseño, desarrollo y validación)", "",
              ("Rendimientos en % por oportunidad, netos de diferencial SIP. Abstención = 0 no "
              "aplica: se comparan medias por operación con igual frecuencia."), "",
              ("| Periodo y feed | A | B | media A | media B | control | p | placebo | "
              "B − (A sin B) | mediana B | B recortada 5 % |"), "|" + "---|" * 11]
    excluidas = []
    for feed, archivo in [("SIP", "spy_15m_sip_20160101_20250101.parquet"),
                          ("IEX", "spy_15m_iex_20200727_20250101.parquet")]:
        b = g01.sesion_regular(pd.read_parquet(DATOS / archivo))
        assert b["sesion"].max() < INICIO_PRUEBA
        op = g01.oportunidades(b)
        op = op[op["volumen_suficiente"]].copy()
        op["periodo"] = op["sesion"].map(periodo)
        q = cotizaciones(sorted(set(op["decision"]) | set(op["salida"])))
        op["entrada"] = op["decision"].map(q["venta"])
        op["salida_px"] = op["salida"].map(q["compra"])
        ok = op["entrada"].gt(0) & op["salida_px"].gt(0)
        excluidas.append(f"{feed}: {int((~ok).sum())} oportunidades sin cotización")
        op = op[ok].copy()
        op["r"] = op["salida_px"] / op["entrada"] - 1
        for nombre, _, _ in PERIODOS:
            sub = op[op["periodo"] == nombre].reset_index(drop=True)
            if len(sub):
                lineas += resumen(sub, f"{nombre} {feed}")
        apertura = op[op["franja"] == "09:30"]
        resto = op[op["franja"] != "09:30"]
        lineas.append(f"| {feed} todo, solo 9:30 ET | {len(apertura)} | "
                      f"{int(apertura['regla_b'].sum())} | {100 * apertura['r'].mean():.3f} | "
                      f"{100 * apertura.loc[apertura['regla_b'], 'r'].mean():.3f} | | | | | | |")
        lineas.append(f"| {feed} todo, sin 9:30 ET | {len(resto)} | {int(resto['regla_b'].sum())} "
                      f"| {100 * resto['r'].mean():.3f} | "
                      f"{100 * resto.loc[resto['regla_b'], 'r'].mean():.3f} | | | | | | |")
    lineas += ["", *excluidas]
    salida = RAIZ / "salidas" / "g01_v1.md"
    salida.parent.mkdir(exist_ok=True)
    salida.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print("\n".join(lineas))


if __name__ == "__main__":
    main()
