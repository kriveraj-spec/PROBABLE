"""Series diarias externas de 2016 a 2024 para la réplica privada de flujos.

Uso desde la raíz del repositorio: python -m herramientas.flujo_etf_externos
La descarga se limita en origen y se valida otra vez antes de leer los indicadores.
Los CSV en salidas/flujo_01 no se publican ni se sobrescriben. Un fallo de descarga
deja constancia en el inventario y no impide intentar los símbolos siguientes.

Yahoo Finance v8. Apertura ajustada con el cociente adjclose/close del día, como en
https://github.com/ranaroussi/yfinance/blob/main/yfinance/utils.py (auto_adjust).
Los campos *_raw son los de quote, sin ajustar por dividendos. El proveedor puede
normalizar splits y revisar datos. No equivalen a precios históricos de ejecución.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import re
from datetime import UTC, date, datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

import pandas_market_calendars as mcal

ACTIVOS = ("VOO", "IEF", "SPY", "TLT", "QQQ", "IWM", "DIA", "UPRO", "SPXU", "VXX", "UVXY")
CARPETA = Path(__file__).resolve().parents[1] / "salidas" / "flujo_01"
NY = ZoneInfo("America/New_York")
DESDE = date(2016, 1, 1)
HASTA = date(2024, 12, 31)
PERIODO1 = int(datetime(2016, 1, 1, tzinfo=UTC).timestamp())
PERIODO2 = int(datetime(2024, 12, 31, 23, 59, 59, tzinfo=UTC).timestamp())
COLUMNAS = ("fecha", "close", "open", "close_raw", "open_raw", "volume", "fuente")
FUENTE = "Yahoo Finance v8"


def url(activo: str, servidor: int = 1) -> str:
    if activo not in ACTIVOS or servidor not in (1, 2):
        raise ValueError("Activo o servidor fuera del protocolo")
    return (
        f"https://query{servidor}.finance.yahoo.com/v8/finance/chart/{activo}"
        f"?period1={PERIODO1}&period2={PERIODO2}&interval=1d&events=history&includeAdjustedClose=true"
    )


def _campo(datos: str, clave: str):
    # No deserializar los precios de portada ni el resto de metadatos actuales.
    marca = re.search(r'"' + clave + r'"\s*:\s*', datos)
    if not marca:
        raise ValueError(f"Falta {clave}")
    return json.JSONDecoder().raw_decode(datos, marca.end())[0]


def _positivo(x) -> bool:
    return type(x) in (int, float) and math.isfinite(x) and x > 0


def filas(datos: str, activo: str) -> list[dict]:
    if activo not in ACTIVOS or _campo(datos, "symbol") != activo:
        raise ValueError("Símbolo inesperado")
    marcas = _campo(datos, "timestamp")
    if not marcas or any(type(t) is not int or not PERIODO1 <= t < PERIODO2 for t in marcas):
        raise ValueError("Fechas fuera de 2016–2024")
    dias = [datetime.fromtimestamp(t, NY).date() for t in marcas]
    if dias[0] < DESDE or dias[-1] > HASTA or dias != sorted(set(dias)):
        raise ValueError("Fechas locales fuera de rango, desordenadas o repetidas")
    indicadores = _campo(datos, "indicators")
    cot = indicadores["quote"][0]
    adj = indicadores["adjclose"][0]["adjclose"]
    salida = []
    for d, c, a, o, v in zip(dias, cot["close"], adj, cot["open"], cot["volume"], strict=True):
        if not all(map(_positivo, (c, a, o, v))):
            continue  # el inventario cuenta esta fecha como ausente
        salida.append(
            {
                "fecha": str(d),
                "close": a,
                "open": o * (a / c),
                "close_raw": c,
                "open_raw": o,
                "volume": v,
                "fuente": FUENTE,
            }
        )
    if not salida:
        raise ValueError("Sin observaciones válidas")
    return salida


def descargar(activo: str) -> list[dict]:
    for servidor in (1, 2):
        try:
            pedido = Request(url(activo, servidor), headers={"User-Agent": "Mozilla/5.0"})
            with urlopen(pedido, timeout=25) as r:
                if r.url != pedido.full_url or r.headers.get_content_type() != "application/json":
                    raise ValueError("Respuesta inesperada")
                texto = r.read().decode("utf-8")
            return filas(texto, activo)
        except HTTPError as exc:
            if servidor == 2 or exc.code < 500:
                raise
        except OSError:
            if servidor == 2:
                raise
    raise RuntimeError("No se pudo descargar el activo")


def guardar(activo: str, carpeta: Path, calendario: set[str]) -> dict:
    if activo not in ACTIVOS:
        raise ValueError("Activo fuera del protocolo")
    destino = carpeta / f"{activo}.csv"
    existe = destino.exists()
    if existe:
        with destino.open(encoding="utf-8", newline="") as f:
            lector = csv.DictReader(f)
            if tuple(lector.fieldnames or ()) != COLUMNAS:
                raise ValueError("Esquema de archivo previo incompatible")
            datos = list(lector)
    else:
        datos = descargar(activo)
    fechas = [d["fecha"] for d in datos]
    if not fechas or fechas != sorted(set(fechas)) or set(fechas) - calendario:
        raise ValueError("Serie vacía o fechas no válidas en NYSE")
    if not existe:
        with destino.open("x", encoding="utf-8", newline="") as f:
            escritor = csv.DictWriter(f, COLUMNAS, lineterminator="\n")
            escritor.writeheader()
            escritor.writerows(datos)
    return {
        "n": len(datos),
        "desde": fechas[0],
        "hasta": fechas[-1],
        "faltantes": sorted(calendario.difference(fechas)),
        "sha256": hashlib.sha256(destino.read_bytes()).hexdigest(),
    }


def main() -> None:
    CARPETA.mkdir(exist_ok=True, parents=True)
    dias = mcal.get_calendar("NYSE").schedule(str(DESDE), str(HASTA))
    calendario = set(dias.index.strftime("%Y-%m-%d"))
    inventario = {}
    for a in ACTIVOS:
        try:
            ficha = guardar(a, CARPETA, calendario)
            print(
                a,
                ficha["n"],
                ficha["desde"],
                ficha["hasta"],
                "faltantes",
                len(ficha["faltantes"]),
                flush=True,
            )
        except (OSError, ValueError, KeyError, IndexError, TypeError) as exc:
            ficha = {"error": type(exc).__name__, "codigo": getattr(exc, "code", None)}
            print(a, ficha, flush=True)
        inventario[a] = ficha
    ruta = CARPETA / "etf_cobertura.json"
    ruta.write_text(json.dumps(inventario, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if any("error" in f for f in inventario.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
