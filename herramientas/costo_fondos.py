"""Cuánto cuesta de verdad comprar o vender los fondos cerrados de LAB-MM9 a MM13 (protocolo en investigacion/COSTO_FONDOS.md).

Mitad de la distancia entre la mejor compra y la mejor venta, diez minutos antes del cierre. No calcula rendimientos.
Uso: uv run python -m herramientas.costo_fondos CARPETA_DATOS"""

from __future__ import annotations

import itertools
import json
import os
import sys
import time
from datetime import date, datetime
from datetime import time as hora
from zoneinfo import ZoneInfo

import pandas as pd
import requests

from herramientas import labmm10, labmm11
from herramientas.labmm3 import RAIZ
from herramientas.labmm8 import archivo
from herramientas.labmm9 import CORTE, LISTA, fondos
from probable.adaptador_comparador import calendario_nyse

RESULTADOS = RAIZ / "investigacion" / "COSTO_FONDOS_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "costo_fondos.json"
NY = ZoneInfo("America/New_York")
DESDE, HASTA = hora(15, 50), hora(15, 52)
TRIMESTRES = {2, 5, 8, 11}
ANCHO = 0.10  # una distancia mayor es una cotización de relleno, no un precio
SUPUESTO = 15.0
GRUPOS = ("municipales", "municipales más baratos", "otros")


def dias(ses: list[date]) -> list[tuple[date, str]]:
    """Primera sesión de febrero, mayo, agosto y noviembre, y la penúltima de cada diciembre."""
    primeras = [(b, "trimestre") for a, b in itertools.pairwise(ses) if a.month != b.month and b.month in TRIMESTRES]
    dic = {y: [d for d in ses if (d.year, d.month) == (y, 12)] for y in {d.year for d in ses}}
    fin = [(d[-2], "fin de año") for d in dic.values() if d]
    return sorted(primeras + fin)


def medio_ancho(filas: list[dict]) -> float | None:
    """Mediana de la mitad de la distancia, en pb del precio medio. Sin cotizaciones sanas, nada."""
    x = [1e4 * (q["ap"] - q["bp"]) / (q["ap"] + q["bp"]) for q in filas
         if q["bp"] > 0 and 0 <= q["ap"] - q["bp"] <= ANCHO * (q["ap"] + q["bp"]) / 2]
    return float(pd.Series(x).median()) if x else None


def cotizaciones(simbolos: list[str], dia: date) -> dict[str, list[dict]]:
    cabeza = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
    a, z = (datetime.combine(dia, h, NY).isoformat() for h in (DESDE, HASTA))
    salida: dict[str, list[dict]] = {}
    pagina = None
    while True:
        for intento in range(6):
            time.sleep(1.0)
            r = requests.get("https://data.alpaca.markets/v2/stocks/quotes", headers=cabeza, timeout=60, params={
                "symbols": ",".join(simbolos), "start": a, "end": z, "feed": "sip", "asof": dia.isoformat(), "limit": 10000,
                **({"page_token": pagina} if pagina else {})})
            if r.status_code != 429 and r.status_code < 500:
                break
            time.sleep(5 * (intento + 1))
        r.raise_for_status()
        x = r.json()
        for s, q in (x.get("quotes") or {}).items():
            salida.setdefault(s, []).extend(q)
        pagina = x.get("next_page_token")
        if not pagina:
            return salida


def resumen(t: pd.DataFrame) -> dict:
    """Por fecha se promedian los fondos, porque la regla compra todos por igual, y luego se promedian las fechas."""
    por = t.groupby("fecha").pb.mean()
    return {"fechas": len(por), "fondos": round(float(t.groupby("fecha").size().mean()), 1), "media": float(por.mean()),
            "mediana": float(t.pb.median()), "peor_fecha": float(por.max()), "caros_pct": 100 * float((t.pb > SUPUESTO).mean())}


def main(carpeta: str) -> None:
    del carpeta
    sys.stdout.reconfigure(encoding="utf-8")
    texto = archivo(LISTA)
    ses = [d for d in calendario_nyse(date(2007, 9, 10), date(2024, 12, 31)) if d < CORTE]
    _, p, v = labmm10.tablas(fondos(texto), ses)
    otros = list(labmm11.tablas(labmm11.candidatos(texto), ses)[1])
    entradas = {e: s for s, e, _ in labmm10.fechas(ses)}
    filas, pedidos = [], 0
    for d, tipo in dias(calendario_nyse(date(2016, 1, 4), date(2026, 11, 30))):
        q = cotizaciones([*p, *otros], d)
        pedidos += len(p.columns) + len(otros)
        z = labmm10.baratos(p, v, entradas[d]) if d in entradas else pd.Series(dtype=float)
        bajos = set(z.index[:int(len(z) * labmm10.QUINTA)])
        for s, c in q.items():
            x = medio_ancho(c)
            if x is not None:
                g = ["municipales", *(["municipales más baratos"] if s in bajos else [])] if s in p else ["otros"]
                filas += [{"fecha": d, "tipo": tipo, "grupo": k, "fondo": s, "pb": x} for k in g]
    t = pd.DataFrame(filas)
    viejo = t.fecha < CORTE
    partes = {"2016–2019, trimestres": viejo & (t.fecha < date(2020, 1, 1)) & (t.tipo == "trimestre"),
              "2020–2024, trimestres": viejo & (t.fecha >= date(2020, 1, 1)) & (t.tipo == "trimestre"),
              "2016–2024, trimestres": viejo & (t.tipo == "trimestre"), "2016–2024, fin de diciembre": viejo & (t.tipo == "fin de año"),
              "2025–2026, trimestres": ~viejo & (t.tipo == "trimestre"), "2025, fin de diciembre": ~viejo & (t.tipo == "fin de año")}
    r = {g: {k: resumen(t[f & (t.grupo == g)]) for k, f in partes.items() if (f & (t.grupo == g)).any()} for g in GRUPOS}
    unicas = t[t.grupo != "municipales más baratos"]
    txt = ["# Costo real de los fondos cerrados · resultados", "",
           ("Generado por `herramientas/costo_fondos.py` con el protocolo de `investigacion/COSTO_FONDOS.md` (subido antes de medir). "
            "Mitad de la distancia entre compra y venta, en pb por cada lado, de 15:50 a 15:52 de Nueva York. El supuesto era 15."), "",
           "| fondos | años y fechas | fechas | fondos por fecha | media | mediana | peor fecha | % por encima de 15 |",
           "|---|---|---:|---:|---:|---:|---:|---:|"]
    txt += [f"| {g} | {k} | {x['fechas']} | {x['fondos']:.0f} | {x['media']:.1f} | {x['mediana']:.1f} | {x['peor_fecha']:.1f} | "
            f"{x['caros_pct']:.0f} |" for g, a in r.items() for k, x in a.items()]
    txt += ["", f"Con cotización sana: {100 * len(unicas) / pedidos:.0f} % de los pares de fondo y fecha pedidos ({pedidos})."]
    RESULTADOS.write_text("\n".join(txt) + "\n", encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pb_por_lado": r, "cobertura": len(unicas) / pedidos}, ensure_ascii=False, indent=1) + "\n",
                       encoding="utf-8")
    print("\n".join(txt))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
