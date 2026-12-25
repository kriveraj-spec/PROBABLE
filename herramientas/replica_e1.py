"""Auditoría independiente LAB-E1 según LAB_M03.md. Sólo 1993–2024."""

import argparse
import hashlib
import io
import json
import ssl
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile

import certifi
import numpy as np
import pandas as pd
import pandas_market_calendars as mcal

RAIZ = Path(__file__).resolve().parents[1]
INV = RAIZ / "investigacion" / "mente03"
LOCAL = RAIZ / "salidas" / "mente03" / "us"
TESORO = (
    "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/"
    "daily-treasury-rates.csv/{y}/all?type=daily_treasury_yield_curve"
    "&field_tdr_date_value={y}&page&_format=csv"
)
C_PROXY, C_ETF = 8.36, 5.18
FIN = pd.Timestamp("2024-12-31")


def acotar(lineas, formato):
    """No solicita ni una fila posterior al límite. Los dos ficheros son ascendentes."""
    fin = FIN.strftime(formato).encode()
    inicio = b"19930101" if formato == "%Y%m%d" else b"1993-01-01"
    anterior = b""
    for linea in lineas:
        dia = linea.partition(b",")[0]
        if not (anterior < dia <= fin and len(dia) == len(fin)):
            raise ValueError("Histórico desordenado o fuera de plazo")
        anterior = dia
        if dia >= inicio:
            yield linea
        if dia == fin:
            return
    raise ValueError("Histórico truncado antes del límite")


def acciones(datos):
    with (
        ZipFile(datos / "french" / "F-F_Research_Data_Factors_daily_CSV.zip") as z,
        z.open(z.namelist()[0]) as f,
    ):
        cab = next(linea for linea in f if linea.startswith(b",Mkt-RF"))
        r = pd.read_csv(io.BytesIO(cab + b"".join(acotar(f, "%Y%m%d"))), index_col=0)
    r.index = pd.to_datetime(r.index.astype(str), format="%Y%m%d")
    r.columns = r.columns.str.strip()
    x = r[["Mkt-RF", "RF"]]
    if not np.isfinite(x).all().all() or x.isin([-99.99, -999]).any().any():
        raise ValueError("French incompleto")
    return (1 + x.sum(axis=1) / 100).cumprod()


def etf(datos, nombre):
    with (datos / "stooq" / f"{nombre}_us_d.csv").open("rb") as f:
        tabla = pd.read_csv(
            io.BytesIO(next(f) + b"".join(acotar(f, "%Y-%m-%d"))),
            index_col="Date",
            parse_dates=["Date"],
        )
    return tabla.Close


def curva(y):
    if not 1993 <= y <= 2024:
        raise ValueError("Año no permitido")
    ruta = LOCAL / f"tesoro_{y}.csv"
    if ruta.exists():
        raw = ruta.read_bytes()
    else:
        req = Request(TESORO.format(y=y), headers={"User-Agent": "PROBABLE/1.0"})
        with urlopen(
            req, context=ssl.create_default_context(cafile=certifi.where()), timeout=40
        ) as f:
            raw = f.read()
    t = pd.read_csv(io.BytesIO(raw), index_col="Date", parse_dates=["Date"])["10 Yr"]
    if not len(t) or not t.index.is_unique or not (t.index.year == y).all():
        raise ValueError(f"Año incorrecto o duplicado {y}")
    if not ruta.exists():
        ruta.write_bytes(raw)
    return t.dropna().sort_index() / 100


def bono(tasas):
    """Valorar por separado cupones y principal del bono previo, a tasa plana del día."""
    descuento = (1 + tasas.to_numpy()[1:, None] / 2) ** -np.arange(1, 21)
    previa = tasas.to_numpy()[:-1]
    valor = descuento[:, -1] + (previa / 2) * descuento.sum(1) + previa / 252
    return pd.Series(np.r_[1.0, np.cumprod(valor)], index=tasas.index)


def par(a, b):
    cierres = pd.concat({"acciones": a, "bonos": b}, axis=1, join="inner").sort_index()
    if (
        not cierres.index.is_unique
        or not len(cierres)
        or cierres.index[-1] > FIN
        or not np.isfinite(cierres).all().all()
        or (cierres <= 0).any().any()
    ):
        raise ValueError("Panel inválido")
    return cierres


def serie(cierres, calendario=None):
    """Sin calendario replica sesiones comunes. Con NYSE no puentea días ausentes."""
    # La media de #241 usa 50 observaciones comunes, aunque una fiesta del
    # Tesoro interrumpa el calendario NYSE. Sólo D−2, D−1 y D exigen fecha exacta.
    act = cierres.acciones
    sube = act > act.rolling(50).mean()
    if calendario is not None:
        cierres = cierres.reindex(calendario)
        sube = sube.reindex(calendario, fill_value=False)
    r = cierres.pct_change(fill_method=None)
    return pd.DataFrame(
        {
            "pb": (r.acciones - r.bonos) * 10000,
            "d1": sube.shift(1, fill_value=False),
            "d2": sube.shift(2, fill_value=False),
        }
    )


def resumen(x, coste):
    if x.empty:
        return {"n": 0}
    return {
        "n": len(x),
        "direcciones": int((x > 0).sum()),
        "ganancias": int((x > coste).sum()),
        "bruto_pb": round(float(x.mean()), 4),
        "neto_pb": round(float(x.mean() - coste), 4),
        "doble_pb": round(float(x.mean() - 2 * coste), 4),
    }


def reproducir(cierres, original):
    z = serie(cierres).loc["1994":"2015"]
    fechas = z.index[z.index.searchsorted(original)]
    muestra = z.loc[z.d1, "pb"].dropna()
    eventos = muestra[muestra.index.isin(fechas)]
    rng = np.random.default_rng(20261222)
    salida = {
        "desplazados": {str(a.date()): str(b.date()) for a, b in zip(original, fechas) if a != b},
        "evento": resumen(eventos, C_PROXY),
    }
    for nombre, base in (
        ("h1", muestra),
        ("h2", muestra[(muestra.index.day_of_week == 4) & ~muestra.index.isin(fechas)]),
    ):
        nulos = rng.choice(base.to_numpy(), size=(20000, len(eventos))).mean(axis=1)
        k = int((nulos >= eventos.mean()).sum())
        salida[nombre] = {**resumen(base, C_PROXY), "excesos": k, "p": (1 + k) / 20001}
    return salida


def influencia(x):
    grupos = x.groupby(x.index.year)
    mejores = (grupos.sum() - C_PROXY * grupos.size()).nlargest(3).index
    return {
        "por_anio": {str(y): resumen(v, C_PROXY) for y, v in grupos},
        "sin_cada_anio_pb": {
            str(y): round(float(x.drop(v.index).mean() - C_PROXY), 4)
            for y, v in grupos
            if len(v) < len(x)
        },
        "mayores_aportes": mejores.tolist() if len(grupos) > 3 else [],
        "sin_tres": resumen(x[~x.index.year.isin(mejores)], C_PROXY) if len(grupos) > 3 else None,
    }


def comparar(p, t, fechas):
    a, b = [z.reindex(fechas).dropna(subset=["pb"]) for z in (p, t)]
    x = a.loc[a.d2, "pb"]
    y = b.loc[b.d2, "pb"]
    comunes = x.index.intersection(b.index)
    uno, dos = x.loc[comunes], b.loc[comunes, "pb"]
    dif = {}
    if len(comunes):
        dif = {
            "neto_pb": round(float((uno - dos).mean() - C_PROXY + C_ETF), 4),
            "direccion_pp": round(100 * float((uno > 0).mean() - (dos > 0).mean()), 4),
            "ganancia_pp": round(100 * float((uno > C_PROXY).mean() - (dos > C_ETF).mean()), 4),
        }
    return {
        "fechas": len(fechas),
        "sin_filtro": resumen(a.pb, C_PROXY),
        "filtro_d1": resumen(a.loc[a.d1, "pb"], C_PROXY),
        "filtro_d2": resumen(x, C_PROXY),
        "etf_sin_filtro": resumen(b.pb, C_ETF),
        "etf_filtro_propio_d2": resumen(y, C_ETF),
        "proxy_comun": resumen(uno, C_PROXY),
        "etf_comun": resumen(dos, C_ETF),
        "proxy_menos_etf": dif,
        **influencia(x),
    }


def ejecutar(datos):
    LOCAL.mkdir(parents=True, exist_ok=True)
    original = pd.to_datetime(
        json.loads((INV / "empleo_original.json").read_text("utf8"))["empleo"]
    )
    fechas = pd.DatetimeIndex(pd.read_csv(INV / "empleo.csv", parse_dates=["fecha"]).fecha)
    fechas = fechas[(fechas >= "1994-02-01") & (fechas != "1998-11-05")]
    if not fechas.is_unique or not fechas.is_monotonic_increasing or fechas.max() > FIN:
        raise ValueError("Fechas fuera del protocolo")
    ny = mcal.get_calendar("NYSE").valid_days("1993-01-01", FIN).tz_localize(None)
    a = acciones(datos)
    tasas = pd.concat([curva(y) for y in range(1993, 2025)])
    proxy = par(a, bono(tasas))
    reales = par(etf(datos, "spy"), etf(datos, "tlt"))
    p, t = serie(proxy, ny), serie(reales, ny)
    salida = {"replica": reproducir(proxy, original)}
    for nombre, paridad in [("proxy", proxy), ("spy_tlt", reales)]:
        salida[nombre] = {
            "desde": str(paridad.index[0].date()),
            "hasta": str(paridad.index[-1].date()),
            "n": len(paridad),
            "sha256": hashlib.sha256(paridad.to_csv(lineterminator="\n").encode()).hexdigest(),
        }
    for nombre, i, j in (("extra", 1994, 2015), ("diseno", 2016, 2021), ("juicio", 2022, 2024)):
        salida[nombre] = comparar(p, t, fechas[(fechas.year >= i) & (fechas.year <= j)])
    return salida


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("datos", type=Path)
    data = ejecutar(parser.parse_args().datos)
    destino = LOCAL / "replica_e1.json"
    destino.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf8")
    print(destino)
