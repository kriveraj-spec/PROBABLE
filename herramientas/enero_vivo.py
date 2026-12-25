"""Rebote de enero en vivo, sin órdenes (protocolo en investigacion/ENERO_VIVO.md).

La primera corrida anota la lista de acciones; solo vale si ocurre antes del cierre del 30 de diciembre de 2026.
Una corrida posterior al 7 de enero de 2027 la califica. Uso: uv run python -m herramientas.enero_vivo CARPETA_DATOS"""

from __future__ import annotations

import json
import os
import re
import sys
import time
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
LISTA = RAIZ / "calibraciones" / "enero_vivo_2027.json"
INFORME = RAIZ / "investigacion" / "ENERO_VIVO_resultados.md"
LIMITE = datetime(2026, 12, 30, 21, 0, tzinfo=UTC)  # 16:00 de Nueva York
CALIFICA = datetime(2027, 1, 7, 21, 30, tzinfo=UTC)
SESIONES = [date(2026, 12, 31), date(2027, 1, 4), date(2027, 1, 5), date(2027, 1, 6), date(2027, 1, 7)]
FORMACION = (date(2025, 12, 31), date(2026, 11, 30))
GRANDES, PARTE, PRECIO_MIN, SESIONES_BETA = 500, 0.2, 5.0, 250
COSTO = 40e-4  # el de las empresas grandes en LAB-MM3B
NO_ES_EMPRESA = re.compile(r"\b(etf|etn|fund|trust units|adr|ads|american depositary|depositary|warrants?|rights?|units?|preferred|"
                           r"notes?|acquisition|spac|ishares|proshares|direxion)\b", re.IGNORECASE)


def es_empresa(nombre: str, simbolo: str) -> bool:
    return bool(re.fullmatch(r"[A-Z]{1,5}(\.[AB])?", simbolo)) and not NO_ES_EMPRESA.search(nombre or "")


def elegir(cierres: pd.DataFrame, dinero: pd.Series) -> dict:
    """`cierres` ajustados por fecha y símbolo (con SPY); `dinero`: dólares negociados en noviembre de 2026.
    De las 500 más negociadas con historia completa, el quinto con peor rendimiento de enero a noviembre."""
    ini, fin = FORMACION
    c = cierres.drop(columns="SPY")
    completos = c.columns[c.loc[ini].notna() & c.loc[fin].notna() & c.iloc[-1].notna() & (c.loc[fin] >= PRECIO_MIN)]
    grandes = dinero.reindex(completos).dropna().sort_values(ascending=False).index[:GRANDES]
    anual = (c.loc[fin, grandes] / c.loc[ini, grandes] - 1).sort_values()
    n = int(len(anual) * PARTE)
    perdedoras, resto = sorted(anual.index[:n]), sorted(anual.index[n:])
    r = cierres.pct_change(fill_method=None).iloc[-SESIONES_BETA:]
    m = r["SPY"]

    def beta(s: list[str]) -> float:
        return float(r[s].mean(axis=1).cov(m) / m.var())
    return {"perdedoras": perdedoras, "resto": resto, "beta_perdedoras": beta(perdedoras), "beta_resto": beta(resto),
            "corte_rendimiento": float(anual.iloc[n - 1]), "ultimo_cierre_usado": str(cierres.index[-1])}


def calificar(lista: dict, cierres: pd.DataFrame) -> dict:
    """Suma de las cinco sesiones, menos beta veces SPY. Una acción sin precio en algún día sale del promedio de ese día."""
    r = cierres.pct_change(fill_method=None).loc[SESIONES]
    if r["SPY"].isna().any():
        raise ValueError("faltan sesiones de SPY: no se califica")
    out = {}
    for k in ("perdedoras", "resto"):
        g = r.reindex(columns=lista[k])
        out[k] = {"bruto_pb": 1e4 * float((g.mean(axis=1) - lista[f"beta_{k}"] * r["SPY"]).sum()),
                  "con_precio": float(g.notna().all().mean())}
    out["perdedoras"]["neto_pb"] = out["perdedoras"]["bruto_pb"] - 1e4 * COSTO
    out["spy_pb"] = 1e4 * float(r["SPY"].sum())
    return out


def texto(lista: dict) -> str:
    t = ["# Rebote de enero de 2027 · seguimiento sin órdenes", "",
         "Generado por `herramientas/enero_vivo.py` con el protocolo de `investigacion/ENERO_VIVO.md`.", "",
         f"- **Anotada:** {lista['anotada']} (UTC), con precios hasta el cierre del {lista['ultimo_cierre_usado']}.",
         (f"- **Regla:** comprar estas {len(lista['perdedoras'])} acciones por partes iguales al cierre del 30 de diciembre, vender "
         f"{lista['beta_perdedoras']:.2f} de SPY por cada 1 comprado y salir al cierre del 7 de enero."),
         f"- **Corte:** todas rindieron {100 * lista['corte_rendimiento']:+.0f} % o menos de enero a noviembre.",
         f"- **Comparación:** las otras {len(lista['resto'])} empresas de la lista de 500.", "",
         "**Lista:** " + ", ".join(lista["perdedoras"]), "", "## Resultado", ""]
    c = lista.get("resultado")
    if not c:
        t.append("Pendiente: se califica después del cierre del 7 de enero de 2027.")
    else:
        t += [f"- Perdedoras: **{c['perdedoras']['neto_pb']:+.0f} pb** después de costos ({c['perdedoras']['bruto_pb']:+.0f} antes)",
              f"- Las otras empresas: {c['resto']['bruto_pb']:+.0f} pb antes de costos",
              f"- SPY en esos cinco días: {c['spy_pb']:+.0f} pb",
              f"- Acciones de la lista con todos los precios: {100 * c['perdedoras']['con_precio']:.0f} %",
              "- Un solo enero no confirma ni descarta la señal."]
    return "\n".join(t) + "\n"


# ---------------- datos (Alpaca, solo lectura, en el runner) ----------------

def _barras(simbolos: list[str], marco: str, ini: date, fin: datetime, ajuste: str) -> pd.DataFrame:
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame

    cli = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    partes = []
    for i in range(0, len(simbolos), 40):
        b = cli.get_stock_bars(StockBarsRequest(
            symbol_or_symbols=simbolos[i:i + 40], timeframe=TimeFrame.Month if marco == "mes" else TimeFrame.Day,
            start=datetime(ini.year, ini.month, ini.day, tzinfo=UTC), end=fin, feed=DataFeed.SIP,
            adjustment=Adjustment(ajuste))).df
        if len(b):
            partes.append(b.reset_index())
        time.sleep(1)  # la clave la comparten la cuenta paper y los laboratorios
    return pd.concat(partes, ignore_index=True)


def cierres_diarios(simbolos: list[str], ini: date, ahora: datetime) -> pd.DataFrame:
    b = _barras(simbolos, "dia", ini, ahora - timedelta(minutes=20), "all")
    b["fecha"] = pd.to_datetime(b.timestamp, utc=True).dt.tz_convert("America/New_York").dt.date
    c = b.pivot_table(index="fecha", columns="symbol", values="close").sort_index()
    hoy = pd.Timestamp(ahora).tz_convert("America/New_York")
    return c if hoy.hour * 60 + hoy.minute >= 16 * 60 + 20 else c[c.index < hoy.date()]  # sin la vela abierta


def candidatas() -> list[str]:
    from alpaca.trading.client import TradingClient
    from alpaca.trading.enums import AssetClass, AssetExchange, AssetStatus
    from alpaca.trading.requests import GetAssetsRequest

    cli = TradingClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"), paper=True)
    bolsas = (AssetExchange.NYSE, AssetExchange.NASDAQ)
    todos = cli.get_all_assets(GetAssetsRequest(status=AssetStatus.ACTIVE, asset_class=AssetClass.US_EQUITY))
    return sorted(a.symbol for a in todos if a.tradable and a.exchange in bolsas and es_empresa(a.name, a.symbol))


def registrar(ahora: datetime) -> dict:
    if ahora >= LIMITE:
        raise SystemExit("Ya cerró el 30 de diciembre: una lista hecha ahora no vale como anticipada.")
    nombres = candidatas()
    m = _barras(nombres, "mes", date(2026, 11, 1), datetime(2026, 11, 30, 23, tzinfo=UTC), "raw")
    dinero = (m.volume * m.vwap).groupby(m.symbol).sum().sort_values(ascending=False)
    previas = list(dinero.index[:GRANDES * 3 // 2])  # margen para las que no tienen el año completo
    c = cierres_diarios(["SPY", *previas], date(2025, 12, 1), ahora)
    lista = elegir(c, dinero)
    if len(lista["perdedoras"]) != int(GRANDES * PARTE):
        raise SystemExit("No hay 500 empresas con el año completo: no se anota.")
    return {"anotada": ahora.strftime("%Y-%m-%d %H:%M"), "candidatas": len(nombres), **lista}


def main(carpeta: str) -> None:
    del carpeta
    sys.stdout.reconfigure(encoding="utf-8")
    ahora = datetime.now(UTC)
    if not LISTA.exists():
        lista = registrar(ahora)
    else:
        lista = json.loads(LISTA.read_text(encoding="utf-8"))
        if ahora < CALIFICA:
            raise SystemExit("La lista ya está anotada y no se cambia; se califica después del 7 de enero.")
        if "resultado" not in lista:
            simbolos = ["SPY", *lista["perdedoras"], *lista["resto"]]
            lista["resultado"] = calificar(lista, cierres_diarios(simbolos, date(2026, 12, 28), ahora))
    LISTA.write_text(json.dumps(lista, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    INFORME.write_text(texto(lista), encoding="utf-8")
    print(texto(lista))


if __name__ == "__main__":
    main(sys.argv[1])
