"""Revisión de Claude del PR 243 (LAB-M03): rehace con código propio las cifras que sostienen el informe de Codex.

    uv run python -m herramientas.revision_m03 datos

1. LAB-E1 con el calendario corregido y la tendencia medida al cierre D−1 o D−2 (índice de French y bono a 10 años).
2. Lo mismo con SPY y TLT reales (Alpaca, 2016–2024).
3. Vísperas del BCE y del BoE, separando las que caen el mismo día de la decisión de la Fed: la ventana de Codex
   (cierre europeo D−2 → D−1) coincide entonces con la víspera de la Fed, que ya es una señal conocida.

Es un diagnóstico sobre años ya vistos: no elige reglas, no da valores p ni habilita nada. Corre en laboratorio.yml
(opción `revision_m03`). No lee precios posteriores al 31-dic-2024 ni opera. Escribe investigacion/revision_m03.json.
"""

from __future__ import annotations

import io
import json
import sys
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
FIN = pd.Timestamp("2024-12-31")
FRENCH = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/{}_CSV.zip"
TESORO = ("https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/"
          "{y}/all?type=daily_treasury_yield_curve&field_tdr_date_value={y}&page&_format=csv")
COSTO_INDICE, COSTO_ETF, COSTO_VISPERA = 8.36, 5.18, 6.0  # pb por vuelta, los mismos supuestos de LAB-M03


def bajar(url: str) -> bytes:
    pedido = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(pedido, timeout=90) as r:
        return r.read()


def leer_french(crudo: bytes, desde: str) -> pd.Series:
    """Nivel acumulado (Mkt−RF + RF) hasta 2024. Descarta las filas posteriores antes de convertirlas en precios."""
    with zipfile.ZipFile(io.BytesIO(crudo)) as z:
        lineas = z.read(z.namelist()[0]).decode("latin-1").splitlines()
    filas = {}
    for linea in lineas:
        x = [c.strip() for c in linea.split(",")]
        if len(x[0]) == 8 and x[0].isdigit() and desde <= x[0] <= "20241231":
            mercado, libre = float(x[1]), float(x[-1])
            if min(mercado, libre) <= -99:
                raise ValueError(f"Dato ausente en French: {x[0]}")
            filas[pd.Timestamp(x[0])] = 1 + (mercado + libre) / 100
    return pd.Series(filas).sort_index().cumprod()


def bono_par(tasa: pd.Series) -> pd.Series:
    """Bono a la par a 10 años renovado a diario: cupón de ayer valuado a la tasa de hoy, más un día de devengo."""
    ayer, v = tasa.shift(1), (1 + tasa / 2) ** -20
    return ((ayer / tasa) * (1 - v) + v + ayer / 252).fillna(1.0).cumprod()


def evento_empleo(a: pd.Series, b: pd.Series, nyse: pd.DatetimeIndex, fechas: pd.DatetimeIndex) -> pd.DataFrame:
    """Acciones menos bonos (pb) del cierre D−1 al cierre D y tendencia (media de 50) conocida en D−1 y en D−2."""
    c = pd.concat({"a": a, "b": b}, axis=1).dropna()
    arriba = c.a > c.a.rolling(50).mean()
    filas = {}
    for d in fechas:
        i = nyse.searchsorted(d)
        if i < 2 or i >= len(nyse) or nyse[i] != d:
            continue  # festivo (Viernes Santo): no se traslada
        d2, d1 = nyse[i - 2], nyse[i - 1]
        if not all(x in c.index for x in (d2, d1, d)):
            continue
        r = c.loc[d] / c.loc[d1] - 1
        filas[d] = (1e4 * (r.a - r.b), bool(arriba[d1]), bool(arriba[d2]))
    return pd.DataFrame.from_dict(filas, orient="index", columns=["pb", "d1", "d2"])


def resumen(x: pd.Series, costo: float) -> dict:
    if x.empty:
        return {"n": 0}
    return {"n": len(x), "direccion": int((x > 0).sum()), "ganancias": int((x > costo).sum()),
            "neto_pb": round(float(x.mean() - costo), 2)}


def vispera(precio: pd.Series, ses: pd.DatetimeIndex, fechas: pd.DatetimeIndex) -> pd.DataFrame:
    """Retorno (pb) de la sesión anterior a cada anuncio, con la fecha de esa sesión."""
    filas = {}
    for d in fechas:
        i = ses.searchsorted(d)  # la sesión anterior es ses[i−1] aunque el anuncio caiga en festivo
        filas[d] = (ses[i - 1], 1e4 * (precio[ses[i - 1]] / precio[ses[i - 2]] - 1))
    return pd.DataFrame.from_dict(filas, orient="index", columns=["sesion", "pb"])


def separar_fed(v: pd.DataFrame, fed: pd.DatetimeIndex) -> dict:
    es_fed = v.sesion.isin(fed)
    return {"todas": resumen(v.pb, COSTO_VISPERA), "dia_fed": resumen(v.pb[es_fed], COSTO_VISPERA),
            "sin_fed": resumen(v.pb[~es_fed], COSTO_VISPERA)}


def alpaca() -> pd.DataFrame:
    from herramientas.labfd1 import barras
    b = barras(["SPY", "TLT"], True)
    c = b.assign(dia=pd.to_datetime(b.timestamp, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
                 .dt.normalize()).pivot(index="dia", columns="symbol", values="close")
    return c.loc[c.index <= FIN]


def main() -> None:
    import pandas_market_calendars as mcal

    from probable.calendario import FOMC
    inv = RAIZ / "investigacion"
    fed = pd.DatetimeIndex(sorted(FOMC))

    def sesiones(k: str, desde: str) -> pd.DatetimeIndex:
        return mcal.get_calendar(k).schedule(desde, FIN).index

    nyse = sesiones("NYSE", "1993-01-01")
    fechas = pd.DatetimeIndex(pd.read_csv(inv / "mente03" / "empleo.csv", parse_dates=["fecha"]).fecha)
    fechas = fechas[(fechas >= "1994-02-01") & (fechas != "1998-11-05")]
    acciones = leer_french(bajar(FRENCH.format("F-F_Research_Data_Factors_daily")), "19930101")
    tasa = pd.concat([pd.read_csv(io.BytesIO(bajar(TESORO.format(y=y))), index_col="Date", parse_dates=["Date"])["10 Yr"]
                      for y in range(1993, 2025)]).dropna().sort_index() / 100
    indice = evento_empleo(acciones, bono_par(tasa), nyse, fechas)
    c = alpaca()
    etf = evento_empleo(c.SPY, c.TLT, nyse, fechas[fechas >= "2016-04-01"])
    out: dict = {"empleo_indice": {}, "empleo_spy_tlt": {}, "visperas": {}}
    for nombre, tabla, costo, tramos in (("empleo_indice", indice, COSTO_INDICE, ((1994, 2015), (2016, 2021), (2022, 2024))),
                                         ("empleo_spy_tlt", etf, COSTO_ETF, ((2016, 2021), (2022, 2024)))):
        for a, z in tramos:
            t = tabla[(tabla.index.year >= a) & (tabla.index.year <= z)]
            out[nombre][f"{a}-{z}"] = {"sin_filtro": resumen(t.pb, costo), "d1": resumen(t.pb[t.d1], costo),
                                       "d2": resumen(t.pb[t.d2], costo),
                                       "cambia_filtro": int((t.d1 != t.d2).sum())}

    europa = leer_french(bajar(FRENCH.format("Europe_3_Factors_Daily")), "20151101")
    bancos = pd.read_csv(inv / "mente03" / "bancos.csv", parse_dates=["fecha"])
    anuncios = set(bancos.fecha)
    partes = {}
    for banco, bolsa in (("BCE", "XETR"), ("BoE", "LSE")):
        ses = sesiones(bolsa, "2015-12-01")
        partes[banco] = vispera(europa, ses, pd.DatetimeIndex(bancos.fecha[bancos.banco == banco]))
    # Una sola vez cada sesión cuando ambos bancos anuncian el mismo día.
    juntos = pd.concat(partes.values())
    partes["juntos_sin_repetir"] = juntos[~juntos.index.duplicated()].sort_index()
    # Días de la Fed que NO son víspera de ningún banco europeo: ¿la señal es de la Fed o del banco local?
    ses = sesiones("XETR", "2015-12-01")
    solo = [ses[ses.searchsorted(f) + 1] for f in fed if pd.Timestamp("2016-01-01") <= f < pd.Timestamp("2024-12-20")
            and f in ses and ses[ses.searchsorted(f) + 1] not in anuncios]
    partes["fed_sin_banco_europeo"] = vispera(europa, ses, pd.DatetimeIndex(solo))
    for nombre, v in partes.items():
        out["visperas"][nombre] = {f"{a}-{z}": separar_fed(v[(v.index.year >= a) & (v.index.year <= z)], fed)
                                   for a, z in ((2016, 2021), (2022, 2024), (2016, 2024))}
    miercoles = pd.Series(1e4 * (europa / europa.shift(1) - 1)).loc["2016":]
    libres = miercoles[(miercoles.index.dayofweek == 2) & ~miercoles.index.isin(fed)
                       & ~miercoles.index.isin(partes["juntos_sin_repetir"].sesion)]
    out["visperas"]["miercoles_normales"] = resumen(libres, COSTO_VISPERA)
    if not np.isfinite(indice.pb).all():
        raise ValueError("Retornos no finitos")
    texto = json.dumps(out, ensure_ascii=False, indent=1)
    (inv / "revision_m03.json").write_text(texto + "\n", encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
