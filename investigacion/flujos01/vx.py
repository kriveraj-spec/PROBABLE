"""Estudio 4 de FLUJOS_01_PRE. Descargar con python -m investigacion.flujos01.vx."""

import csv
import math
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from http.client import HTTPException
from pathlib import Path

import pandas as pd

CACHE = Path(__file__).resolve().parents[2] / "salidas" / "flujo_01" / "vx"
BASE = "https://cdn.cboe.com/data/us/futures/market_statistics/historical_data/VX/"


def _vencimiento(ano: int, mes: int) -> date:
    if (ano, mes) == (2024, 12):
        return date(2024, 12, 18)  # Último contrato permitido, solo segunda pata.
    dia15 = date(ano + mes // 12, mes % 12 + 1, 15)
    viernes = dia15 + timedelta(days=(4 - dia15.weekday()) % 7)
    miercoles = viernes - timedelta(days=30)
    # Viernes Santo (tercer viernes del mes siguiente) y Juneteenth en miércoles.
    festivo = viernes in (date(2019, 4, 19), date(2022, 4, 15)) or miercoles == date(2024, 6, 19)
    return miercoles - timedelta(days=int(festivo))


VENCIMIENTOS = tuple(_vencimiento(a, m) for a in range(2016, 2025) for m in range(1, 13))


def _descargar(vencimiento: date) -> str:
    if vencimiento not in VENCIMIENTOS:
        raise ValueError("Vencimiento fuera del calendario autorizado")
    destino = CACHE / f"VX_{vencimiento}.csv"
    if destino.is_file():
        return "cache"
    for intento in range(3):
        try:
            with urllib.request.urlopen(BASE + destino.name, timeout=25) as respuesta:
                if respuesta.url != BASE + destino.name:
                    raise ValueError("Respuesta de otra URL")
                contenido = respuesta.read()
            if not contenido.startswith(b"Trade Date,Futures,") or b",Settle," not in contenido:
                raise ValueError("Formato de Cboe inesperado")
            parcial = destino.with_suffix(".tmp")
            parcial.write_bytes(contenido)
            parcial.replace(destino)
            return "descargado"
        except (OSError, ValueError, HTTPException) as exc:
            if intento == 2:
                return f"{destino.name} {exc}"
            time.sleep(2**intento)


def descargar() -> None:
    """Obtiene exclusivamente los 108 archivos mensuales congelados."""
    CACHE.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as grupo:
        estados = list(grupo.map(_descargar, VENCIMIENTOS))
    print(f"{estados.count('descargado')} descargas y {estados.count('cache')} en caché")
    fallos = [e for e in estados if e not in ("descargado", "cache")]
    if fallos:
        raise SystemExit("\n".join(fallos))


def _liquidaciones(vencimiento: date, fechas: set[str]) -> dict[str, float]:
    """Lee únicamente Settle en las sesiones requeridas, sin imputación."""
    ruta = CACHE / f"VX_{vencimiento}.csv"
    if not fechas or not ruta.is_file():
        return {}
    i = vencimiento.month - 1
    mes = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][i]
    etiqueta = f"{'FGHJKMNQUVXZ'[i]} ({mes} {vencimiento.year})"
    resultado = {}
    with ruta.open(encoding="utf-8-sig", newline="") as f:
        for fila in csv.DictReader(f):
            fecha = fila["Trade Date"]
            if fecha not in fechas:
                continue
            if fecha in resultado or fila["Futures"] != etiqueta:
                resultado[fecha] = math.nan  # Duplicado o contrato incorrecto.
                continue
            try:
                valor = float(fila["Settle"])
            except (ValueError, TypeError):
                valor = math.nan
            resultado[fecha] = valor if math.isfinite(valor) and valor > 0 else math.nan
    return resultado


def vx(sesiones: pd.DatetimeIndex) -> pd.DataFrame:
    """Retornos y costes en pb de 107 pares, con sesiones NYSE como fechas locales."""
    if (
        sesiones.tz is not None
        or not sesiones.is_unique
        or not sesiones.is_monotonic_increasing
        or not sesiones.equals(sesiones.normalize())
    ):
        raise ValueError("Se requieren fechas NYSE únicas, ordenadas y sin zona horaria")
    indice = pd.DatetimeIndex(VENCIMIENTOS[:-1], name="fecha")
    eventos = pd.DataFrame(math.nan, index=indice, columns=["bruto", "coste"])
    # Cada contrato puede ser la segunda pata de un par y la primera del siguiente.
    ventanas = {}
    fechas = {d: set() for d in VENCIMIENTOS}
    for i, j in enumerate(sesiones.get_indexer(indice)):
        if j < 5:  # T ausente o calentamiento insuficiente.
            continue
        entrada = sesiones[j - 5].date().isoformat()
        salida = sesiones[j - 1].date().isoformat()
        corto, largo = VENCIMIENTOS[i : i + 2]
        ventanas[i] = (corto, largo, entrada, salida)
        for d in (corto, largo):
            fechas[d].update((entrada, salida))
    precios = {d: _liquidaciones(d, fechas[d]) for d in VENCIMIENTOS}
    for i, (corto, largo, entrada, salida) in ventanas.items():
        c, l = precios[corto], precios[largo]
        c0, l0 = c.get(entrada, math.nan), l.get(entrada, math.nan)
        c1, l1 = c.get(salida, math.nan), l.get(salida, math.nan)
        nocional = 1000 * (c0 + l0)
        bruto = 1000 * ((c0 - c1) + (l1 - l0))
        coste = 4 * (0.05 * 1000 + 2.50)
        eventos.iloc[i] = 10000 * bruto / nocional, 10000 * coste / nocional
    return eventos


if __name__ == "__main__":
    descargar()
