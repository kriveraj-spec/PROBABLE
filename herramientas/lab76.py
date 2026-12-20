"""LAB-76 (FLUJOS-01): seis pruebas de flujos obligados + auditoría adversaria de las señales que pasaron.

Protocolo congelado por Codex en `investigacion/FLUJOS_01_PRE.md` (commit 3422a1a) y adenda de Claude en
`investigacion/FLUJOS_01_ADENDA.md`, ambos fusionados antes de la corrida. Diseño 2016–21, juicio 2022–24,
Holm al 5 % sobre las seis p de juicio con permutación de signos por mes. 2025+ sellado.

Uso: uv run python -m herramientas.lab76 CARPETA_DATOS"""

from __future__ import annotations

import itertools
import json
import re
import sys
import urllib.request
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab39 import costo
from herramientas.lab45 import holm
from probable import intradia

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB76_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "lab76_resumen.json"
DISENO, JUICIO = (date(2016, 1, 1), date(2022, 1, 1)), (date(2022, 1, 1), date(2025, 1, 1))
SEMILLA, SORTEOS, ENUMERAR = 20261220, 20000, 16
PRESTAMO = 0.01  # 100 pb anuales por días naturales en cortos nocturnos
VX_PUNTO, VX_TICK, VX_COMISION = 1000.0, 0.05, 2.50
# Reconstitución anual de Russell: cierre efectivo (4.º viernes de junio en 2016–2024). Ver adenda.
RUSSELL = [date(2016, 6, 24), date(2017, 6, 23), date(2018, 6, 22), date(2019, 6, 28), date(2020, 6, 26),
           date(2021, 6, 25), date(2022, 6, 24), date(2023, 6, 23), date(2024, 6, 28)]
REEMBOLSO_URL = "https://home.treasury.gov/policy-issues/financing-the-government/quarterly-refunding/quarterly-refunding-archives"
VX_URL = "https://cdn.cboe.com/data/us/futures/market_statistics/historical_data/VX/VX_{:%Y-%m-%d}.csv"
MESES = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August",
                                     "September", "October", "November", "December"], 1)}


# ---------------- estadística ----------------

def permutacion(fechas: list[date], g: np.ndarray) -> float:
    """p de cola derecha (incluye igualdad) del promedio por evento con signos aleatorios por mes."""
    g = np.asarray(g, float)
    if not len(g):
        return 1.0
    s = pd.Series(g).groupby(np.array([d.year * 100 + d.month for d in fechas])).sum().to_numpy()
    obs, n, k = s.sum() / len(g), len(g), len(s)
    if k <= ENUMERAR:
        signos = np.array(list(itertools.product((1, -1), repeat=k)))
        return float(np.mean(signos @ s / n >= obs - 1e-15))
    signos = np.random.default_rng(SEMILLA).choice((1, -1), size=(SORTEOS, k))
    return float((np.sum(signos @ s / n >= obs - 1e-15) + 1) / (SORTEOS + 1))


def bloque(ev: pd.DataFrame, rango: tuple[date, date]) -> pd.DataFrame:
    return ev.loc[(ev.fecha >= rango[0]) & (ev.fecha < rango[1])]


# ---------------- datos ----------------

def tabla_intradia(b: pd.DataFrame) -> pd.DataFrame:
    """Por sesión completa (26 velas de 15 min): cierre anterior, apertura 9:30, cierre 15:15, apertura 15:30, cierre."""
    t = pd.to_datetime(b.timestamp, utc=True).dt.tz_convert(intradia.ZONA)
    m = t.dt.hour * 60 + t.dt.minute - (9 * 60 + 30)
    d = b.assign(fecha=t.dt.date, m=m).loc[(m >= 0) & (m < 390)].sort_values("timestamp")
    filas = []
    for f, g in d.groupby("fecha"):
        v = g.set_index("m")
        filas.append({"fecha": f, "n": len(g), "apertura": v.open.get(0), "c1515": v.close.get(330),
                      "a1530": v.open.get(360), "cierre": v.close.get(375)})
    x = pd.DataFrame(filas).sort_values("fecha").reset_index(drop=True)
    x["previo"] = x.cierre.shift(1)
    x["completa"] = (x.n == 26) & x[["apertura", "c1515", "a1530", "cierre"]].notna().all(axis=1)
    return x.set_index("fecha")


def barras_15m(carpeta: Path) -> dict[str, pd.DataFrame]:
    out = {}
    for f in sorted(carpeta.glob("*_15m_sip_*.parquet")):
        b = pd.read_parquet(f)
        out[str(b.symbol.iloc[0])] = b
    return out


def tercer_viernes(anio: int, mes: int) -> date:
    d = date(anio, mes, 15)
    return d + timedelta(days=(4 - d.weekday()) % 7)


def sesion_o_anterior(d: date, ses: set[date]) -> date:
    """La sesión del día o la anterior (hasta 10 días atrás; si no hay, el día tal cual)."""
    for k in range(11):
        if d - timedelta(days=k) in ses:
            return d - timedelta(days=k)
    return d


# ---------------- las seis pruebas ----------------

def p1_apalancados(it: pd.DataFrame, actividad: pd.Series) -> tuple[pd.DataFrame, int]:
    """Continuación SPY 15:30→16:00 con signo R(SPY) los días con actividad apalancada alta la sesión anterior."""
    a = actividad.sort_index()
    alta = a > a.rolling(20).median()
    dias = list(a.index)
    activos = [dias[i + 1] for i in range(len(dias) - 1) if alta.iloc[i]]
    filas = []
    for f in activos:
        if f in it.index and it.loc[f, "completa"] and pd.notna(it.loc[f, "previo"]):
            x = it.loc[f]
            s = np.sign(x.c1515 / x.previo - 1)
            bruto = s * (x.cierre / x.a1530 - 1)
            filas.append({"fecha": f, "bruto": bruto, "costo": costo("SPY") if s else 0.0})
    return pd.DataFrame(filas), len(activos)


def par_intradia(fechas: list[date], a: pd.DataFrame, b: pd.DataFrame, signo_fijo: int | None,
                 ca: str, cb: str) -> tuple[pd.DataFrame, int]:
    """Par A − B de 15:30 a 16:00. Signo fijo (+1 largo A) o continuación de R(A) − R(B) hasta 15:15."""
    filas = []
    for f in fechas:
        if f in a.index and f in b.index and a.loc[f, "completa"] and b.loc[f, "completa"]:
            xa, xb = a.loc[f], b.loc[f]
            if pd.isna(xa.previo) or pd.isna(xb.previo):
                continue
            s = signo_fijo if signo_fijo is not None else np.sign((xa.c1515 / xa.previo) - (xb.c1515 / xb.previo))
            bruto = s * ((xa.cierre / xa.a1530 - 1) - (xb.cierre / xb.a1530 - 1))
            filas.append({"fecha": f, "bruto": bruto, "costo": (costo(ca) + costo(cb)) if s else 0.0})
    return pd.DataFrame(filas), len(fechas)


def p5_trimestre(c: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Reversión SPY − TLT: señal hasta T−6, entra al cierre de T−5, sale al último cierre del trimestre T."""
    ses = list(c.index)
    por_trim: dict[tuple[int, int], list] = {}
    for d in ses:
        por_trim.setdefault((d.year, (d.month - 1) // 3), []).append(d)
    claves = sorted(por_trim)
    filas, esperados = [], 0
    for k_prev, k in itertools.pairwise(claves):
        if k == (2016, 0):
            continue
        dias, base = por_trim[k], por_trim[k_prev][-1]
        if len(dias) < 8:
            continue
        esperados += 1
        senal, entra, sale = dias[-7], dias[-6], dias[-1]
        mtd = (c.SPY[senal] / c.SPY[base]) - (c.TLT[senal] / c.TLT[base])
        s = -np.sign(mtd)
        bruto = s * ((c.SPY[sale] / c.SPY[entra] - 1) - (c.TLT[sale] / c.TLT[entra] - 1))
        dias_nat = (sale - entra).days
        filas.append({"fecha": sale, "bruto": bruto,
                      "costo": (costo("SPY") + costo("TLT") + PRESTAMO * dias_nat / 365) if s else 0.0})
    return pd.DataFrame(filas), esperados


def fechas_reembolso(html: str) -> list[date]:
    """Un miércoles por trimestre citado en el archivo del Tesoro, en las ventanas del anuncio (28-ene a 7-feb,
    28-abr a 8-may, 28-jul a 7-ago, 28-oct a 7-nov). Si hay varios, el más citado (empate: el primero)."""
    citas: dict[tuple[int, int], list[date]] = {}
    for mes, dia, anio in re.findall(r"(January|February|April|May|July|August|October|November)\s+(\d{1,2}),\s+(20\d\d)", html):
        try:
            d = date(int(anio), MESES[mes], int(dia))
        except ValueError:
            continue
        if d.weekday() != 2 or not 2016 <= d.year <= 2024:
            continue
        for q, (m1, m2) in enumerate(((1, 2), (4, 5), (7, 8), (10, 11)), 1):
            if (d.month == m1 and d.day >= 28) or (d.month == m2 and d.day <= 8):
                citas.setdefault((d.year, q), []).append(d)
    return sorted(max(sorted(set(v)), key=v.count) for v in citas.values())


def p6_reembolso(fechas: list[date], tlt: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Corto TLT del cierre anterior a la apertura del día del anuncio."""
    filas = []
    for f in fechas:
        if f in tlt.index and pd.notna(tlt.loc[f, "previo"]) and pd.notna(tlt.loc[f, "apertura"]):
            bruto = -(tlt.loc[f, "apertura"] / tlt.loc[f, "previo"] - 1)
            noches = max(1, (f - tlt.index[tlt.index.get_loc(f) - 1]).days)
            filas.append({"fecha": f, "bruto": bruto, "costo": costo("TLT") + PRESTAMO * noches / 365})
    return pd.DataFrame(filas), len(fechas)


def vencimientos_vx(ses: set[date]) -> list[date]:
    """Vencimiento mensual VX: miércoles 30 días antes del tercer viernes del mes siguiente (antes si es feriado)."""
    out = []
    for anio, mes in itertools.product(range(2016, 2025), range(1, 13)):
        sig = (anio + mes // 12, mes % 12 + 1)
        d = tercer_viernes(*sig) - timedelta(days=30)
        out.append(sesion_o_anterior(d, ses))
    return [d for d in out if d < date(2024, 12, 1)]


def p4_vx(vencen: list[date], liquidacion: dict[date, pd.Series], ses: list[date]) -> tuple[pd.DataFrame, int]:
    """Corto el VX que vence, largo el siguiente; de la liquidación T−5 a la de T−1."""
    pos = {d: i for i, d in enumerate(ses)}
    filas = []
    for v1, v2 in itertools.pairwise(vencen):
        if v1 not in pos or v1 not in liquidacion or v2 not in liquidacion:
            continue
        i = pos[v1]
        a, z = ses[i - 5], ses[i - 1]
        f1, f2 = liquidacion[v1], liquidacion[v2]
        if not all(x in f.index for x in (a, z) for f in (f1, f2)):
            continue
        nocional = (f1[a] + f2[a]) * VX_PUNTO
        bruto = (-(f1[z] - f1[a]) + (f2[z] - f2[a])) * VX_PUNTO / nocional
        cst = 4 * (VX_TICK * VX_PUNTO + VX_COMISION) / nocional
        filas.append({"fecha": z, "bruto": bruto, "costo": cst})
    return pd.DataFrame(filas), max(0, len(vencen) - 1)


# ---------------- descargas (solo en el runner) ----------------

def _get(url: str) -> bytes:
    pedido = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (investigacion PROBABLE)"})
    with urllib.request.urlopen(pedido, timeout=60) as r:
        return r.read()


def actividad_apalancada() -> pd.Series:
    """6 × US$ negociados de UPRO + 12 × los de SPXU (cierre sin ajustar × volumen), barras diarias SIP de Alpaca."""
    import os
    from datetime import UTC, datetime

    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame
    cli = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    b = cli.get_stock_bars(StockBarsRequest(symbol_or_symbols=["UPRO", "SPXU"], timeframe=TimeFrame.Day,
                                            start=datetime(2015, 11, 1, tzinfo=UTC), end=datetime(2025, 1, 1, tzinfo=UTC),
                                            feed=DataFeed.SIP, adjustment=Adjustment.RAW)).df.reset_index()
    b["fecha"] = pd.to_datetime(b.timestamp, utc=True).dt.tz_convert(intradia.ZONA).dt.date
    b["usd"] = b.close * b.volume
    p = b.pivot_table(index="fecha", columns="symbol", values="usd")
    return (6 * p.UPRO + 12 * p.SPXU).dropna()


def liquidaciones_vx(vencen: list[date]) -> dict[date, pd.Series]:
    out = {}
    for v in vencen + [vencen[-1] + timedelta(days=35)]:
        try:
            from io import BytesIO
            x = pd.read_csv(BytesIO(_get(VX_URL.format(v))))
            x.columns = [c.strip() for c in x.columns]
            out[v] = pd.Series(x["Settle"].to_numpy(float), index=pd.to_datetime(x["Trade Date"]).dt.date)
        except Exception as e:  # noqa: BLE001 — la cobertura lo registra
            print(f"VX {v}: {e}")
    return out


# ---------------- auditoría de las señales que pasaron (diagnóstico) ----------------

def auditar(nombre: str, ev: pd.DataFrame) -> list[str]:
    """Por año, coste doble, sin el 10 % de eventos más ganadores y permutación por mes (juicio)."""
    if ev.empty:
        return [f"| {nombre} | sin eventos | | | | |"]
    ev = ev.assign(neto=ev.bruto - ev.costo, neto2=ev.bruto - 2 * ev.costo)
    j = bloque(ev, JUICIO)
    recorte = j.loc[j.neto <= j.neto.quantile(0.9)] if len(j) >= 10 else j
    anios = " · ".join(f"{a}: {1e4 * g.neto.mean():+.0f}" for a, g in ev.groupby(ev.fecha.map(lambda d: d.year)))
    return [(f"| {nombre} | {len(j)} | {1e4 * j.neto.mean():+.1f} | {1e4 * j.neto2.mean():+.1f} | "
            f"{1e4 * recorte.neto.mean():+.1f} | {permutacion(list(j.fecha), j.neto.to_numpy()):.3f} | {anios} |")]


def eventos_previos(carpeta: Path, diarios: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Víspera Fed y subastas (como LAB-62) y rebalanceo de fin de mes (LAB-74 y pares de LAB-75)."""
    out = {}
    try:
        from herramientas import lab62
        ev = lab62.cargar(carpeta)
        for tipo, nombre in (("fed", "Víspera de la Fed (LAB-44)"), ("subasta", "TLT antes de subastas (LAB-50)")):
            e = ev.loc[ev.tipo == tipo]
            cst = float(np.mean([costo(a) for a in ("SPY", "QQQ", "IWM", "DIA")])) if tipo == "fed" else costo("TLT")
            out[nombre] = pd.DataFrame({"fecha": list(e.salida), "bruto": (e.dir * e.r).to_numpy(), "costo": cst})
    except Exception as e:  # noqa: BLE001
        print(f"auditoría Fed/subastas no disponible: {e}")
    from herramientas.lab74 import meses
    for nombre, pares in (("Rebalanceo SPY−TLT (LAB-74)", [("SPY", "TLT")]),
                          ("Rebalanceo 4 pares (LAB-75)", [("QQQ", "TLT"), ("IWM", "TLT"), ("EFA", "TLT"), ("SPY", "IEF")])):
        todos = []
        for a, b in pares:
            x = meses(diarios[[a, b]].dropna().rename(columns={a: "SPY", b: "TLT"}))
            todos.append(pd.DataFrame({"fecha": [d.date() for d in pd.to_datetime(x.mes)],
                                       "bruto": (-np.sign(x.mtd) * x.final).to_numpy(), "costo": costo(a) + costo(b)}))
        out[nombre] = pd.concat(todos).groupby("fecha", as_index=False).mean()
    return out


# ---------------- informe ----------------

def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    from herramientas import lab65
    from herramientas.lab71 import rendimientos

    carpeta_ = Path(carpeta)
    r = rendimientos(lab65.barras(carpeta_), ["SPY", "TLT", "IEF", "QQQ", "IWM", "EFA"])
    diarios = (1 + r.fillna(0)).cumprod()
    b15 = barras_15m(carpeta_)
    it = {s: tabla_intradia(b15[s]) for s in ("SPY", "IWM", "TLT") if s in b15}
    ses = [d for d in diarios.index if d < date(2025, 1, 1)]
    ses_set = set(ses)

    pruebas: dict[str, tuple[pd.DataFrame, int]] = {}
    try:
        pruebas["1 ETF apalancados (continuación SPY)"] = p1_apalancados(it["SPY"], actividad_apalancada())
    except Exception as e:  # noqa: BLE001
        print(f"P1 sin datos: {e}")
        pruebas["1 ETF apalancados (continuación SPY)"] = (pd.DataFrame(columns=["fecha", "bruto", "costo"]), 1)
    trim = [sesion_o_anterior(tercer_viernes(a, m), ses_set) for a in range(2016, 2025) for m in (3, 6, 9, 12)
            if (a, m) != (2020, 3)]
    pruebas["2 S&P 500 trimestral (SPY − IWM)"] = par_intradia(trim, it["SPY"], it["IWM"], None, "SPY", "IWM")
    pruebas["3 Russell de junio (largo IWM, corto SPY)"] = par_intradia(RUSSELL, it["IWM"], it["SPY"], 1, "IWM", "SPY")
    vencen = vencimientos_vx(ses_set)
    pruebas["4 traspaso de futuros VX"] = p4_vx(vencen, liquidaciones_vx(vencen), ses)
    pruebas["5 pensiones trimestrales (SPY − TLT)"] = p5_trimestre(diarios[["SPY", "TLT"]].dropna())
    try:
        reemb = fechas_reembolso(_get(REEMBOLSO_URL).decode("utf-8", "ignore"))
    except Exception as e:  # noqa: BLE001
        print(f"Reembolso sin fechas: {e}")
        reemb = []
    pruebas["6 reembolso trimestral del Tesoro (corto TLT)"] = p6_reembolso(reemb, it["TLT"]) if reemb else (
        pd.DataFrame(columns=["fecha", "bruto", "costo"]), 36)

    filas, ps, resumen = [], {}, {}
    for nombre, (ev, esperados) in pruebas.items():
        ev = ev.assign(neto=ev.bruto - ev.costo) if len(ev) else ev.assign(neto=pd.Series(dtype=float))
        res = {}
        for tn, rango in (("2016–21", DISENO), ("2022–24", JUICIO)):
            x = bloque(ev, rango) if len(ev) else ev
            n = len(x)
            res[tn] = {"n": n, "bruto": 1e4 * float(x.bruto.mean()) if n else np.nan,
                       "neto": 1e4 * float(x.neto.mean()) if n else np.nan,
                       "neto2": 1e4 * float((x.bruto - 2 * x.costo).mean()) if n else np.nan,
                       "gana": 100 * float((x.neto > 0).mean()) if n else np.nan,
                       "p": permutacion(list(x.fecha), x.neto.to_numpy()) if n else 1.0}
        cobertura = len(ev) / esperados if esperados else 0.0
        suficiente = cobertura >= 0.9 and res["2022–24"]["n"] > 0
        ok = suficiente and res["2016–21"]["neto"] > 0 and res["2022–24"]["neto"] > 0
        ps[nombre] = res["2022–24"]["p"] if ok else 1.0
        filas.append((nombre, res, cobertura))
        resumen[nombre] = {"cobertura": cobertura, **{k: v for k, v in res.items()}}
    pasa = holm(ps)

    txt = ["# LAB-76 (FLUJOS-01) · resultados", "",
           ("Generado por `herramientas/lab76.py` con el protocolo de Codex `investigacion/FLUJOS_01_PRE.md` y la adenda "
           "`investigacion/FLUJOS_01_ADENDA.md` (fusionados antes de la corrida). Media por evento en pb; p por "
           "permutación de signos por mes; Holm al 5 % sobre las seis p de juicio."), "",
           "| prueba | cobertura | tramo | eventos | bruto | neto | neto con coste doble | gana % | p |",
           "|---|---:|---|---:|---:|---:|---:|---:|---:|"]
    for nombre, res, cob in filas:
        for tn, x in res.items():
            txt.append(f"| {nombre} | {cob:.0%} | {tn} | {x['n']} | {x['bruto']:+.1f} | {x['neto']:+.1f} | "
                       f"{x['neto2']:+.1f} | {x['gana']:.0f} | {x['p']:.4f} |")
    txt += ["", *[f"- {n}: **{'PASA' if pasa[n] else 'no pasa'}**" for n in pruebas], "",
            "## Auditoría adversaria de las señales que ya pasaron (diagnóstico, no cambia veredictos)", "",
            ("Juicio 2022–24. Neto, neto con coste doble, neto sin el 10 % de eventos más ganadores y p por permutación "
            "de signos por mes; luego la media neta por año (pb)."), "",
            "| señal | eventos 2022–24 | neto | coste doble | sin el mejor 10 % | p permutación | por año |",
            "|---|---:|---:|---:|---:|---:|---|"]
    for nombre, ev in eventos_previos(carpeta_, diarios).items():
        txt += auditar(nombre, ev)
    RESULTADOS.write_text("\n".join(txt) + "\n", encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "detalle": resumen}, ensure_ascii=False, indent=1, default=float),
                       encoding="utf-8")
    print("\n".join(txt))


if __name__ == "__main__":
    main(sys.argv[1])
