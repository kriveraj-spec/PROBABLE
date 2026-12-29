"""LAB-R12: dos ideas que encontró el lector de YouTube el 28-dic-2026 (protocolo en investigacion/LAB_R12.md).

D1 y D2 comprar una cripto tras caer 15 % en 24 horas y vender 24 horas después: bitcoin en 2012–2016 y otras catorce en 2018–2024.
S1 cambio de tendencia: estructura diaria y ruptura a 15 minutos, en libra, yen y dólar australiano, 2010–2022.

Uso: uv run python -m herramientas.labr12 CARPETA_DATOS (SONDEO=1: solo revisar los datos)"""

from __future__ import annotations

import io
import json
import os
import sys
import time
import urllib.error
import urllib.request
import zipfile
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab45 import holm
from herramientas.labfd1 import resumir
from herramientas.labr1 import por_dia
from herramientas.labr10 import bajar
from herramientas.labr11 import pivotes

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_R12_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labr12_resumen.json"
D1, D2, S1 = "D1 bitcoin cae 15 % (2012–2016)", "D2 otras cripto caen 15 % (2018–2024)", "S1 cambio de tendencia en divisas (2010–2022)"
TRAMOS = {D1: (date(2012, 1, 1), date(2014, 7, 1), date(2017, 1, 1)), D2: (date(2018, 1, 1), date(2021, 7, 1), date(2025, 1, 1)),
          S1: (date(2010, 1, 1), date(2016, 7, 1), date(2023, 1, 1))}
# Las grandes que Binance ya cotizaba contra USDT a mediados de 2018, hayan ido bien o mal después
MONEDAS = ("ETH", "BNB", "LTC", "NEO", "QTUM", "ADA", "XRP", "EOS", "IOTA", "XLM", "ONT", "TRX", "ETC", "ICX")
CAIDA, HORAS = 0.15, 24
COSTO = {D1: 0.005, D2: 0.003}  # ida y vuelta, comisión y deslizamiento en un desplome
PARES = {"gbpusd": 1.5e-4, "usdjpy": 1.0e-2, "audusd": 1.5e-4}
VIDA = 30 * 96  # velas de 15 minutos: tope de una operación de S1
PLACEBOS, SEMILLA = 20, 2026
MES = "https://data.binance.vision/data/spot/monthly/klines/{0}/1h/{0}-1h-{1}.zip"
BITSTAMP = "https://www.bitstamp.net/api/v2/ohlc/btcusd/?step=3600&limit=1000&start={}"


def traer(url: str) -> bytes | None:
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as f:
                return f.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if i == 3:
                raise
        except OSError:
            if i == 3:
                raise
        time.sleep(3 * (i + 1))
    return None


def bitcoin() -> pd.Series:
    """Cierres por hora de Bitstamp; el índice es la hora en que cierra la vela (UTC)."""
    t, fin, filas = 1325376000 - 86400, 1483228800 + 90000, []
    while t < fin:
        v = json.loads(traer(BITSTAMP.format(t)))["data"]["ohlc"]
        filas += [(int(x["timestamp"]) + 3600, float(x["close"])) for x in v]
        t += 1000 * 3600
        time.sleep(0.3)
    s = pd.Series(dict(filas)).sort_index()
    s.index = pd.to_datetime(s.index, unit="s")
    return s[(s > 0) & (s.index < "2017-01-02")]


def moneda(x: str) -> pd.Series:
    partes = []
    for m in pd.period_range("2018-01", "2024-12", freq="M"):
        crudo = traer(MES.format(f"{x}USDT", m))
        if crudo is None:
            continue
        with zipfile.ZipFile(io.BytesIO(crudo)) as z:
            v = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])), header=None, usecols=[0, 4])
        partes.append(pd.Series(v[4].to_numpy(float), pd.to_datetime(v[0], unit="ms") + pd.Timedelta(hours=1)))
    s = pd.concat(partes).sort_index()
    return s[~s.index.duplicated()]


# ---------------- D1 y D2 ----------------

def desplomes(s: pd.Series, regla: str, activo: str, rng: np.random.Generator) -> pd.DataFrame:
    """Compra al cierre de la hora que está 15 % o más por debajo de 24 horas antes; vende 24 horas después. Una a la vez. El azar
    compra la misma cripto a horas cualesquiera de los 30 días de antes y de después."""
    s = s.reindex(pd.date_range(s.index[0], s.index[-1], freq="h")).ffill(limit=3)
    c = s.to_numpy()
    n = len(c)
    antes, luego = np.full(n, np.nan), np.full(n, np.nan)
    antes[HORAS:], luego[:-HORAS] = c[HORAS:] / c[:-HORAS] - 1, c[HORAS:] / c[:-HORAS] - 1
    a, _, z = TRAMOS[regla]
    filas, libre = [], -1
    for i in np.flatnonzero(antes <= -CAIDA):
        f = s.index[i].date()
        if i < libre or not np.isfinite(luego[i]) or not a <= f < z:
            continue
        libre = i + HORAS
        cerca = luego[max(0, i - 720):i + 721]
        g, azar = luego[i], rng.choice(cerca[np.isfinite(cerca)], PLACEBOS)
        filas.append((f, activo, g - COSTO[regla], g - azar.mean() - COSTO[regla], COSTO[regla], g > 0, (azar > 0).mean(), (c[i + 1:i + HORAS + 1] / c[i] - 1).min()))
    return pd.DataFrame(filas, columns=["fecha", "activo", "neto", "x", "costo", "acierto", "esperado", "peor"])


# ---------------- S1 ----------------

def velas15(d: pd.DataFrame) -> pd.DataFrame:
    return d.resample("15min").agg({"o": "first", "h": "max", "l": "min", "c": "last"}).dropna()


def diario(v: pd.DataFrame) -> pd.DataFrame:
    """Días de divisas: cierran a las 17:00 de Nueva York. Lo del domingo va con el lunes."""
    dia = (v.index + pd.Timedelta(hours=7)).normalize()
    return v.groupby(dia).agg({"o": "first", "h": "max", "l": "min", "c": "last"})


def senales(v: pd.DataFrame, d: pd.DataFrame, s: int) -> list[tuple[int, float, float]]:
    """Compra (s=1) o su espejo: (vela de 15 minutos en cuya apertura se entra, stop, objetivo)."""
    alto, bajo = (v.h.to_numpy(), v.l.to_numpy()) if s > 0 else (-v.l.to_numpy(), -v.h.to_numpy())
    c = s * v.c.to_numpy()
    da, db = (d.h.to_numpy(), d.l.to_numpy()) if s > 0 else (-d.l.to_numpy(), -d.h.to_numpy())
    pa, pb = pivotes(da, 2), pivotes(-db, 2)
    inicio = np.searchsorted((v.index + pd.Timedelta(hours=7)).normalize(), d.index)
    inicio = np.append(inicio, len(v))
    p15 = pivotes(alto, 6)
    ultimo = np.full(len(v), np.nan)
    ultimo[np.minimum(p15 + 6, len(v) - 1)] = alto[p15]
    ultimo = pd.Series(ultimo).ffill().to_numpy()
    out, usados = [], set()
    for k in range(5, len(d)):
        x, y = pa[pa + 2 < k], pb[pb + 2 < k]  # confirmados con días ya cerrados
        if len(x) < 2 or len(y) < 2 or da[x[-1]] <= da[x[-2]] or db[y[-1]] <= db[y[-2]]:
            continue
        techo, piso, caso = da[x[-1]], db[y[-1]], (x[-1], y[-1])
        if caso in usados or techo <= piso:
            continue
        a, b = inicio[k], inicio[k + 1]
        previo = bajo[inicio[x[-1] + 1]:a].min()
        for t in range(a, min(b, len(v) - 1)):
            previo = min(previo, bajo[t])
            if previo <= piso:  # rompió el mínimo: la estructura ya no vale
                usados.add(caso)
                break
            if previo <= (techo + piso) / 2 and c[t] > ultimo[t] and c[t - 1] <= ultimo[t] and c[t] < techo:
                usados.add(caso)
                out.append((t + 1, piso, techo))
                break
    return out


def salida(o: np.ndarray, h: np.ndarray, lo: np.ndarray, c: np.ndarray, j: int, stop: float, meta: float) -> tuple[float, int]:
    """Entra en la apertura de j. Stop u objetivo, lo primero; si la misma vela toca los dos, el stop; tope de 30 días."""
    z = min(j + VIDA, len(c))
    pierde, gana = lo[j:z] <= stop, h[j:z] >= meta
    a = int(pierde.argmax()) if pierde.any() else z - j
    b = int(gana.argmax()) if gana.any() else z - j
    if a == b == z - j:
        return float(c[z - 1]), z - 1
    return (float(min(stop, o[j + a])), j + a) if a <= b else (float(meta), j + b)


def tendencia(d: pd.DataFrame, par: str, rng: np.random.Generator) -> pd.DataFrame:
    v = velas15(d)
    dias = diario(v)
    m = v[["o", "h", "l", "c"]].to_numpy().T
    fechas = np.array(v.index.date)
    a, b, z = TRAMOS[S1]
    filas, libre = [], -1
    bloques = [np.flatnonzero((fechas >= p) & (fechas < q)) for p, q in ((a, b), (b, z))]
    ordenes = sorted((k, s, st, me) for s in (1, -1) for k, st, me in senales(v, dias, s))
    for j, s, stop, meta in ordenes:
        otros = next((x for x in bloques if len(x) and x[0] <= j <= x[-1]), None)
        w = m if s > 0 else -m[[0, 2, 1, 3]]
        entra = w[0][j]
        if otros is None or j <= libre or not stop < entra < meta:
            continue
        sale, libre = salida(*w, j, stop, meta)
        riesgo, premio = (entra - stop) / abs(entra), (meta - entra) / abs(entra)
        g, azar = (sale - entra) / abs(entra), []
        for q in rng.choice(otros[:-VIDA] if len(otros) > 2 * VIDA else otros, PLACEBOS):
            e = w[0][q]
            azar.append((salida(*w, q, e - riesgo * abs(e), e + premio * abs(e))[0] - e) / abs(e))
        k = PARES[par] / abs(entra)
        filas.append((fechas[j], par, g - k, g - np.mean(azar) - k, k, g > 0, np.mean(np.array(azar) > 0), premio / riesgo))
    return pd.DataFrame(filas, columns=["fecha", "activo", "neto", "x", "costo", "acierto", "esperado", "premio"])


# ---------------- informe ----------------

def juicio(ops: pd.DataFrame, regla: str) -> dict:
    ev, (a, b, z) = por_dia(ops), TRAMOS[regla]
    r = {n: resumir(ev[(ev.fecha >= p) & (ev.fecha < q)]) for n, (p, q) in zip(("mitad1", "mitad2"), ((a, b), (b, z)), strict=True)}
    r |= {"todo": resumir(ev), "operaciones": len(ops), "acierto": 100 * ops.acierto.mean(), "esperado": 100 * ops.esperado.mean(),
          "anios": {str(y): [len(g), 1e4 * g.x.mean()] for y, g in ops.groupby([f.year for f in ops.fecha])},
          "activos": {k: [len(g), 1e4 * g.x.mean()] for k, g in ops.groupby("activo")}}
    if "premio" in ops:
        r["premio"] = float(ops.premio.median())
    if "peor" in ops:
        r["peor"] = 100 * float(ops.peor.min())
    return r


def veredicto(res: dict) -> dict[str, bool]:
    """Holm al 5 % sobre tres; la que no gana en las dos mitades, o no gana neto, entra con p = 1."""
    return holm({k: v["todo"]["p"] if min(v["mitad1"]["x"], v["mitad2"]["x"], v["todo"]["neto"]) > 0 else 1.0 for k, v in res.items()})


def informe(res: dict, pasa: dict[str, bool]) -> str:
    t = ["# LAB-R12 · resultados: comprar el desplome en cripto y cambio de tendencia en divisas", "",
         ("Generado por `herramientas/labr12.py` con el protocolo de `investigacion/LAB_R12.md` (subido antes de la corrida). En pb (100 pb = 1 %), promedio "
          "por día con operaciones. «Exceso» resta el costo y lo que da la comparación al azar."), "",
         "| idea | operaciones | días | acierta | al azar | exceso 1.ª mitad | exceso 2.ª mitad | exceso | neto | p |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    t += [f"| {k} | {v['operaciones']} | {v['todo']['n']} | {v['acierto']:.1f} % | {v['esperado']:.1f} % | {v['mitad1']['x']:+.1f} | {v['mitad2']['x']:+.1f} | "
          f"{v['todo']['x']:+.1f} | {v['todo']['neto']:+.1f} | {v['todo']['p']:.4f} |" for k, v in res.items()]
    t += ["", "## Veredicto (Holm al 5 % sobre tres)", "", *[f"- {k}: **{'PASA' if pasa[k] else 'no pasa'}**" for k in res], "", "## Solo describe", ""]
    for k, v in res.items():
        extra = f"premio típico {v['premio']:.2f} veces el riesgo · " if "premio" in v else f"peor momento dentro de una operación {v['peor']:.0f} % · "
        t.append(f"- {k}: {extra}con costo doble {v['todo']['doble']:+.1f} · sin el 10 % de días mejores {v['todo']['sin_mejor']:+.1f}")
        t += [f"  - {n}: " + " · ".join(f"{a}: {x:+.0f} ({c})" for a, (c, x) in v[q].items()) for n, q in (("por año", "anios"), ("por activo", "activos"))]
    return "\n".join([*t, ""])


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    datos = Path(carpeta) / "labr12"
    datos.mkdir(parents=True, exist_ok=True)
    cripto = {(D1, "BTC"): bitcoin()} | {(D2, x): moneda(x) for x in MONEDAS}
    pares = {p: pd.concat([bajar(p, a, datos) for a in range(2010, 2023)]).sort_index() for p in PARES}
    for (_, x), s in cripto.items():
        print("datos", x, s.index[0], s.index[-1], "horas", len(s), "faltan", int((s.index[-1] - s.index[0]) / pd.Timedelta(hours=1)) + 1 - len(s), flush=True)
    for p, d in pares.items():
        print("datos", p, d.index[0], d.index[-1], "velas de 15 por año", d.resample("15min").c.last().dropna().groupby(lambda i: i.year).size().to_dict(), flush=True)
    if os.environ.get("SONDEO"):
        return
    rng = np.random.default_rng(SEMILLA)
    partes = {D1: [], D2: [], S1: []}
    for (k, x), s in cripto.items():
        partes[k].append(desplomes(s, k, x, rng))
    partes[S1] = [tendencia(d, p, rng) for p, d in pares.items()]
    res = {k: juicio(pd.concat([x for x in v if len(x)], ignore_index=True), k) for k, v in partes.items()}
    pasa = veredicto(res)
    txt = informe(res, pasa)
    RESULTADOS.write_text(txt, encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "detalle": res}, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1])
