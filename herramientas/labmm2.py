"""LAB-MM2: tres señales semanales en contratos perpetuos de cripto (protocolo en investigacion/LAB_MM2.md).

C1 fuerza relativa entre 50 criptos, C2 financiación barata contra cara y C3 cobrar la financiación de BTC y ETH sin
apostar a la dirección. Historia de data.binance.vision, que conserva los contratos retirados (uso personal, CC BY-NC-SA).
Diseño 2020–21, juicio 2022–24 con Holm sobre tres. 2025+ sellado.
Uso: uv run python -m herramientas.labmm2 CARPETA_DATOS"""

from __future__ import annotations

import io
import itertools
import json
import re
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from herramientas.lab76 import JUICIO, bloque
from herramientas.labmm1 import juzgar

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_MM2_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labmm2_resumen.json"
SELLO = date(2025, 1, 1)
INICIO = date(2020, 1, 1)
LISTA = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
ARCHIVO = "https://data.binance.vision/"
LETRAS = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v2/accounting/od/avg_interest_rates"
# Monedas atadas al dólar e índices de varias monedas: no son una cripto suelta.
FUERA = {"USDCUSDT", "BTCDOMUSDT", "DEFIUSDT", "FOOTBALLUSDT", "BLUEBIRDUSDT"}
MAYORES = ["BTCUSDT", "ETHUSDT"]
UNIVERSO, MINIMO, QUINTO = 50, 25, 5
DIAS_VOLUMEN, DIAS_IMPULSO, DIAS_FINANCIACION = 30, 21, 7
COSTO_PERP = 10e-4  # por lado: comisión 5 pb + 5 pb de spread y deslizamiento
COSTO_BASE = 19e-4  # por lado en C3: contado 10 + 2 pb y perpetuo 5 + 2 pb
CAPITAL_BASE = 1.5  # C3: 1 de contado y 0,5 de garantía del perpetuo
PRUEBAS_ACUMULADAS = 107  # 104 entradas en el registro antes de esta tanda + estas tres


# ---------------- señales ----------------

def domingos(c: pd.DataFrame) -> list[date]:
    """La vela UTC del domingo cierra el lunes a las 00:00: ahí se decide y se opera."""
    return [d for d in c.index if d.weekday() == 6]


def elegibles(c: pd.DataFrame, v: pd.DataFrame, t: date) -> list[str]:
    """Las 50 de más volumen en 30 días, con todos los días de precio y volumen hasta `t`. Nada posterior."""
    ventana = [t - timedelta(days=k) for k in range(DIAS_VOLUMEN)]
    if not set(ventana) <= set(v.index):
        return []
    vol = v.loc[ventana]
    ok = (vol > 0).all() & c.loc[ventana].notna().all()
    return list(vol.loc[:, ok].mean().sort_values(ascending=False).index[:UNIVERSO])


def cartera(nota: pd.Series) -> pd.Series:
    """Largo el quinto con mejor nota y corto el peor, a partes iguales; el total de las dos patas suma 1."""
    n = len(nota) // QUINTO
    orden = nota.sort_values(kind="stable").index
    return pd.concat([pd.Series(-0.5 / n, index=orden[:n]), pd.Series(0.5 / n, index=orden[-n:])])


def semana(c: pd.DataFrame, f: pd.DataFrame, a: date, z: date, nombres: list[str]) -> tuple[pd.Series, pd.Series]:
    """Del cierre `a` al cierre `z`: precio (el último disponible si el contrato se retira) y financiación pagada,
    vacía si falta algún día en que el contrato cotizó."""
    p = c.loc[[d for d in c.index if a <= d <= z], nombres]
    g = f.loc[[d for d in f.index if a < d <= z], nombres]
    activo = p.iloc[1:].notna()
    exigido = activo & (activo.shift(-1, fill_value=False) | activo.iloc[-1])  # el día del retiro puede no tener pago
    pago = g.sum().where(~(exigido & g.reindex(activo.index).isna()).any())
    return p.ffill().iloc[-1] / p.iloc[0] - 1, pago


def cruzada(c: pd.DataFrame, v: pd.DataFrame, f: pd.DataFrame, puntaje) -> pd.DataFrame:
    """Cartera semanal larga y corta. Neto = precio − financiación de lo largo + la de lo corto − costo del cambio."""
    dom, filas, previa = domingos(c), [], pd.Series(dtype=float)
    for a, z in itertools.pairwise(dom):
        nombres = elegibles(c, v, a)
        nota = puntaje(c, f, a, nombres).dropna() if nombres else pd.Series(dtype=float)
        if len(nota) < MINIMO:
            previa = pd.Series(dtype=float)
            continue
        w = cartera(nota)
        r, g = semana(c, f, a, z, list(w.index))
        cambio = w.sub(previa, fill_value=0).abs().sum()
        aporte = w * (r - g)
        todas, _ = semana(c, f, a, z, list(nota.index))
        filas.append({"fecha": z, "neto": aporte.sum() - cambio * COSTO_PERP, "costo": cambio * COSTO_PERP,
                      "validos": int(aporte.notna().sum()), "esperados": len(w), "n": len(nota),
                      "mercado": todas.mean(), "largos": r[w > 0].mean() - todas.mean(),
                      "cortos": todas.mean() - r[w < 0].mean(), "cobrado": -(w * g).sum()})
        previa = w
    return pd.DataFrame(filas)


def impulso(c: pd.DataFrame, f: pd.DataFrame, a: date, nombres: list[str]) -> pd.Series:
    antes = a - timedelta(days=DIAS_IMPULSO)
    return c.loc[a, nombres] / c.loc[antes, nombres] - 1


def financiacion_barata(c: pd.DataFrame, f: pd.DataFrame, a: date, nombres: list[str]) -> pd.Series:
    """Nota alta = pagar poco (o cobrar) por estar comprado en los últimos 7 días."""
    dias = [d for d in f.index if a - timedelta(days=DIAS_FINANCIACION) < d <= a]
    return -f.loc[dias, nombres].sum(min_count=DIAS_FINANCIACION)


def c3_base(contado: pd.DataFrame, perp: pd.DataFrame, f: pd.DataFrame, letra: pd.Series) -> pd.DataFrame:
    """BTC y ETH: contado comprado y perpetuo vendido mientras la financiación de 7 días, por año, supere a la letra
    del Tesoro. Resultado sobre el capital puesto y por encima de la letra; fuera, el dinero está en la letra: 0."""
    dom, filas, previa = domingos(perp), [], dict.fromkeys(MAYORES, 0)
    for a, z in itertools.pairwise(dom):
        tasa = letra[letra.index <= a]
        if not len(tasa):
            continue
        tasa, partes, costos, dentro = float(tasa.iloc[-1]), [], [], 0
        for m in MAYORES:
            dias = [d for d in f.index if a - timedelta(days=7) < d <= a]
            anual = f.loc[dias, m].sum(min_count=7) * 365 / 7
            pos = int(anual > tasa)
            pago = f.loc[[d for d in f.index if a < d <= z], m].sum(min_count=7)
            r = (contado.at[z, m] / contado.at[a, m] - perp.at[z, m] / perp.at[a, m] + pago) / CAPITAL_BASE
            cst = abs(pos - previa[m]) * COSTO_BASE / CAPITAL_BASE
            partes.append(np.nan if not np.isfinite(anual) else (r - tasa * 7 / 365 if pos else 0.0) - cst)
            costos.append(cst)
            previa[m], dentro = pos, dentro + pos
        filas.append({"fecha": z, "neto": float(np.mean(partes)), "costo": float(np.mean(costos)), "dentro": dentro / 2})
    return pd.DataFrame(filas)


# ---------------- datos (solo en el runner) ----------------

def _get(url: str, **parametros) -> bytes | None:
    for intento in range(5):
        try:
            r = requests.get(url, params=parametros or None, timeout=60)
            if r.status_code == 404:
                return None
            r.raise_for_status()
            return r.content
        except requests.RequestException:
            if intento == 4:
                raise
            time.sleep(3 * (intento + 1))
    return None


def listar(prefijo: str, carpetas: bool) -> list[str]:
    """Claves (o subcarpetas) bajo un prefijo del archivo público, página por página."""
    out, marca = [], ""
    while True:
        x = _get(LISTA, prefix=prefijo, marker=marca, **({"delimiter": "/"} if carpetas else {})).decode()
        etiqueta = r"<CommonPrefixes><Prefix>([^<]+)</Prefix>" if carpetas else r"<Key>([^<]+)</Key>"
        nuevos = re.findall(etiqueta, x)
        out += nuevos
        if "<IsTruncated>true" not in x or not nuevos:
            return out
        marca = nuevos[-1]


def meses(clave: str) -> bool:
    m = re.search(r"-(\d{4})-(\d{2})\.zip$", clave)
    return bool(m) and INICIO <= date(int(m[1]), int(m[2]), 1) < SELLO


def leer(crudo: bytes, columnas: list[int]) -> pd.DataFrame:
    """Columnas pedidas de un CSV comprimido, con o sin encabezado."""
    with zipfile.ZipFile(io.BytesIO(crudo)) as z:
        t = z.read(z.namelist()[0])
    d = pd.read_csv(io.BytesIO(t), header=None if t[:1].isdigit() else 0)
    return d.iloc[:, columnas].astype(float)


def velas(simbolo: str, mercado: str) -> pd.DataFrame:
    """Cierre y volumen en dólares por día UTC."""
    claves = [k for k in listar(f"data/{mercado}/monthly/klines/{simbolo}/1d/", False) if meses(k)]
    partes = [leer(_get(ARCHIVO + k), [0, 4, 7]).set_axis(["t", "c", "v"], axis=1) for k in claves]
    if not partes:
        return pd.DataFrame(columns=["c", "v"])
    d = pd.concat(partes)
    d.index = [x.date() for x in pd.to_datetime(d.t, unit="ms", utc=True)]
    return d.loc[~d.index.duplicated(), ["c", "v"]]


def pagos(simbolo: str) -> pd.Series:
    """Financiación sumada por día. El pago de las 00:00 pertenece al día que termina a esa hora."""
    claves = [k for k in listar(f"data/futures/um/monthly/fundingRate/{simbolo}/", False) if meses(k)]
    partes = [leer(_get(ARCHIVO + k), [0, -1]).set_axis(["t", "f"], axis=1) for k in claves]
    if not partes:
        return pd.Series(dtype=float)
    d = pd.concat(partes).drop_duplicates("t")
    dia = [x.date() for x in pd.to_datetime(d.t, unit="ms", utc=True) - pd.Timedelta(minutes=1)]
    s = d.f.groupby(dia).sum()
    return s[s.index < SELLO]


def letras() -> pd.Series:
    """Tasa media mensual de las letras del Tesoro, usable desde el fin de ese mes."""
    x = json.loads(_get(LETRAS, filter="security_desc:eq:Treasury Bills,record_date:gte:2019-10-01,record_date:lt:2025-01-01",
                        fields="record_date,avg_interest_rate_amt", **{"page[size]": "200"}))["data"]
    return pd.Series({date.fromisoformat(d["record_date"]): float(d["avg_interest_rate_amt"]) / 100 for d in x}).sort_index()


def bajar() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    nombres = [p.rstrip("/").split("/")[-1] for p in listar("data/futures/um/monthly/klines/", True)]
    nombres = sorted({n for n in nombres if re.search(r"USDT(SETTLED)?$", n) and n not in FUERA} | set(MAYORES))
    with ThreadPoolExecutor(8) as ex:
        barras = dict(zip(nombres, ex.map(lambda n: velas(n, "futures/um"), nombres), strict=True))
        barras = {n: b for n, b in barras.items() if len(b)}
        fin = dict(zip(barras, ex.map(pagos, barras), strict=True))
    for n in [n for n in barras if n.endswith("SETTLED")]:  # contrato liquidado que volvió a cotizar con el mismo nombre
        base = barras.get(n.removesuffix("SETTLED"))
        if base is not None:
            barras[n] = barras[n].loc[~barras[n].index.isin(base.index)]
    print(f"{len(nombres)} contratos en el archivo, {len(barras)} con datos 2020–24", flush=True)
    c = pd.DataFrame({n: b.c for n, b in barras.items()}).sort_index()
    v = pd.DataFrame({n: b.v for n, b in barras.items()}).sort_index()
    f = pd.DataFrame(fin).reindex(index=c.index, columns=c.columns)
    contado = pd.DataFrame({m: velas(m, "spot").c for m in MAYORES}).reindex(c.index)
    return c, v, f, contado


# ---------------- informe ----------------

def informe(res: dict, pasa: dict[str, bool], notas: list[str]) -> str:
    txt = ["# LAB-MM2 · resultados", "",
           ("Generado por `herramientas/labmm2.py` con el protocolo de `investigacion/LAB_MM2.md` (subido antes de la "
            "corrida). En pb por semana sobre el capital, después de costos. C3 es además por encima de la letra del "
            "Tesoro. «Error» es el error típico agrupado por mes."), "",
           "| prueba | tramo | semanas | neto | error | con costo doble | sin el mejor 10 % | peor | gana % | p |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for h, r in res.items():
        for k, tramo in (("diseno", "2020–21"), ("juicio", "2022–24")):
            a = r[k]
            txt.append(f"| {h} | {tramo} | {a['n']} | {a['neto']:+.1f} | {a['error']:.1f} | {a['doble']:+.1f} | "
                       f"{a['sin_mejor']:+.1f} | {a['peor']:+.0f} | {a['gana']:.0f} | {a['p']:.4f} |")
    txt += ["", f"## Veredicto (Holm al 5 % sobre {len(res)})", ""]
    dura = 0.05 / PRUEBAS_ACUMULADAS
    for h, r in res.items():
        dicho = "PASA" if pasa[h] else ("no pasa" if r["datos"] else "faltan datos")
        extra = f"; barra dura (p < {dura:.5f}): {'sí' if r['juicio']['p'] < dura else 'no'}" if pasa[h] else ""
        txt.append(f"- {h}: **{dicho}**{extra}")
    txt += ["", "## Neto medio por año (descriptivo)", ""]
    txt += [f"- {h}: " + " · ".join(f"{a}: {x:+.0f}" for a, x in r["anios"].items()) for h, r in res.items()]
    return "\n".join([*txt, "", "## Datos y detalle (descriptivo)", "", *[f"- {n}" for n in notas]]) + "\n"


def detalle(h: str, ev: pd.DataFrame) -> str:
    j = bloque(ev, JUICIO)
    return (f"{h}, 2022–24, pb por semana: los comprados le ganan a la media de las criptos por {1e4 * j.largos.mean():+.0f}, "
            f"los vendidos pierden contra ella {1e4 * j.cortos.mean():+.0f}, financiación {1e4 * j.cobrado.mean():+.0f}, "
            f"costo {-1e4 * j.costo.mean():.0f}; correlación con la media de las criptos {j.neto.corr(j.mercado):+.2f}")


def main(carpeta: str) -> None:
    del carpeta  # el flujo la pasa siempre; aquí no se guarda ninguna vela
    sys.stdout.reconfigure(encoding="utf-8")
    c, v, f, contado = bajar()
    c1, c2 = cruzada(c, v, f, impulso), cruzada(c, v, f, financiacion_barata)
    c3 = c3_base(contado, c, f, letras())
    pruebas = {"C1 fuerza relativa": c1, "C2 financiación barata contra cara": c2, "C3 cobrar la financiación": c3}
    vivos = int(c.iloc[-1].notna().sum())
    j3 = bloque(c3, JUICIO)
    notas = [f"{c.shape[1]} contratos en USDT con datos en 2020–24; {c.shape[1] - vivos} ya no cotizaban al final",
             f"Primera semana con al menos {MINIMO} criptos: {c1.fecha.min()}",
             detalle("C1", c1), detalle("C2", c2),
             f"C1 y C2, correlación semanal: {c1.set_index('fecha').neto.corr(c2.set_index('fecha').neto):+.2f}",
             f"C3 estuvo dentro el {100 * j3.dentro.mean():.0f} % del tiempo en 2022–24"]
    res, pasa = juzgar(pruebas)
    txt = informe(res, pasa, notas)
    RESULTADOS.write_text(txt, encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "detalle": res}, ensure_ascii=False, indent=1, default=float),
                       encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1])
