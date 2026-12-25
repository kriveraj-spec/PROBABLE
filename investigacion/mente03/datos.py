"""Fuentes privadas de investigación. No publica niveles ni necesita claves."""

import ssl
import zipfile
from pathlib import Path
from urllib.request import urlopen

import certifi
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
CACHE = RAIZ / "salidas" / "mente03"
MOF = "https://www.mof.go.jp/english/policy/jgbs/reference/interest_rate/historical/jgbcme_all.csv"
SERIES = {"EXR": "D.USD+JPY.EUR.SP00.A", "YC": "B.U2.EUR.4F.G_N_A.SV_C_YM.SR_10Y"}
INICIO = pd.Timestamp("2015-12-01")
FIN = pd.Timestamp("2024-12-31")


def abrir(url):
    return urlopen(url, timeout=120, context=ssl.create_default_context(cafile=certifi.where()))


def jgb_acotado(f):
    """El CSV histórico inglés es ascendente. 30-dic es la última sesión de 2024."""
    next(f)
    titulo = next(f)
    if not titulo.startswith(b"Date,1Y,"):
        raise ValueError("Cabecera MOF desconocida")
    filas = [titulo]
    for linea in f:
        fecha = linea.partition(b",")[0]
        if fecha[:4] > b"2024":
            raise ValueError("Fecha de JGB fuera de muestra")
        if fecha.startswith(b"2015/12/") or fecha[:4] > b"2015":
            filas.append(linea)
        if fecha == b"2024/12/30":
            return b"".join(filas)
    raise ValueError("Falta el cierre de 2024 en MOF")


def descargar():
    CACHE.mkdir(parents=True, exist_ok=True)
    for nombre, clave in SERIES.items():
        destino = CACHE / f"{nombre}.csv"
        if destino.exists():
            continue
        url = f"https://data-api.ecb.europa.eu/service/data/{nombre}/{clave}?startPeriod=2015-12-01&endPeriod=2024-12-31&format=csvdata"
        with abrir(url) as f:
            contenido = f.read()
        if not contenido.startswith(b"KEY,"):
            raise ValueError(nombre)
        destino.write_bytes(contenido)
    destino = CACHE / "jgb.csv"
    if not destino.exists():
        with abrir(MOF) as f:
            destino.write_bytes(jgb_acotado(f))


def validar(x):
    if (
        x.empty
        or not x.index.is_unique
        or not x.index.is_monotonic_increasing
        or x.index.min() < INICIO
        or x.index.max() > FIN
        or not np.isfinite(x.to_numpy()).all()
    ):
        raise ValueError("Fechas, orden o valores inválidos")
    return x


def french_filas(f):
    """Procesar la copia local hasta el último cierre usado, nunca la serie completa."""
    niveles = {}
    nivel = 1.0
    for linea in f:
        d, *xs = linea.split(b",")
        d = d.strip()
        if len(d) != 8 or not d.isdigit() or d < b"20151201":
            continue
        if d > b"20241230":
            raise ValueError("Falta el 30 de diciembre de 2024")
        m, rf = float(xs[0]), float(xs[-1])
        if min(m, rf) <= -99 or d in niveles:
            raise ValueError("Ausencia o duplicado en French")
        nivel *= 1 + (m + rf) / 100
        niveles[d] = nivel
        if d == b"20241230":
            return validar(
                pd.Series(
                    list(niveles.values()),
                    index=pd.to_datetime([k.decode() for k in niveles], format="%Y%m%d"),
                )
            )
    raise ValueError("Historia de French incompleta")


def french(datos, nombre):
    with (
        zipfile.ZipFile(datos / "french" / f"{nombre}_3_Factors_Daily_CSV.zip") as z,
        z.open(z.namelist()[0]) as f,
    ):
        return french_filas(f)


def oficiales():
    def bce(nombre):
        t = pd.read_csv(
            CACHE / f"{nombre}.csv", index_col="TIME_PERIOD", parse_dates=["TIME_PERIOD"]
        )
        esperadas = {f"{nombre}.{SERIES[nombre].replace('USD+JPY', div)}" for div in ("USD", "JPY")}
        if set(t.KEY) != esperadas:
            raise ValueError("Series del BCE inesperadas")
        return t

    fx = validar(bce("EXR").pivot(columns="CURRENCY", values="OBS_VALUE"))
    eur = validar(bce("YC").OBS_VALUE / 100)
    jpy = pd.read_csv(
        CACHE / "jgb.csv", parse_dates=["Date"], index_col="Date", date_format="%Y/%m/%d"
    )
    jp = validar(jpy.loc[INICIO:, "10Y"].astype(float) / 100)
    return fx, eur, jp


def bono(tasas, euro):
    antes = tasas.shift()
    if euro:
        r = np.expm1(-10 * tasas.diff() + antes / 252)
    else:
        # 20 pagos semestrales. No dividir por el tipo, que puede valer cero.
        descuento = 1 / (1 + tasas / 2)
        anualidad = sum(descuento**t for t in range(1, 21))
        r = (antes - tasas) * anualidad / 2 + antes / 252
    return (1 + r.iloc[1:]).cumprod()


if __name__ == "__main__":
    descargar()
