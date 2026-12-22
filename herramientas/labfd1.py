"""LAB-FD1: seis fechas nuevas de flujos obligados o anuncios (protocolo en investigacion/LAB_FD1.md).

F1 cobertura de divisas a fin de mes, F2 pago de dividendos, F3 inventario semanal de gas, F4 efectivo de fin de mes,
F5 rebalanceo entre países y F6 informe WASDE. Diseño 2016–21, juicio 2022–24 con Holm sobre seis. 2025+ sellado.
Uso: uv run python -m herramientas.labfd1 CARPETA_DATOS"""

from __future__ import annotations

import itertools
import json
import os
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar

from herramientas import lab39
from herramientas.lab45 import holm
from herramientas.lab71 import rendimientos
from herramientas.lab76 import DISENO, JUICIO, bloque, permutacion

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_FD1_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labfd1_resumen.json"
WASDE = RAIZ / "calibraciones" / "wasde_fechas.json"
SELLO = date(2025, 1, 1)
DIVISAS = ["FXE", "FXB", "FXY", "FXA", "FXC", "FXF"]
GRANOS = ["CORN", "SOYB", "WEAT"]
PAISES = ["EFA", "EEM"]
ACTIVOS = ["SPY", "UNG", *PAISES, *DIVISAS, *GRANOS]
COSTO_ANCHO = 12e-4  # UNG y granos: ida y vuelta con medio spread de 5 pb + 1 pb de deslizamiento
PRESTAMO, PRESTAMO_UNG = 0.01, 0.05
PRUEBAS_ACUMULADAS = 30
LIQUIDACION = ((date(2017, 9, 5), 3), (date(2024, 5, 28), 2), (date.max, 1))
SIN_FECHA_SEGURA = [date(2018, 12, 5)]  # duelo nacional: la EIA movió el informe
# Capitalización aproximada de 2019 (miles de millones de US$): solo pesa los pagos, no es una señal.
CAPITAL = {
    "AAPL": 910, "MSFT": 1030, "XOM": 320, "JNJ": 370, "JPM": 360, "WFC": 210, "T": 245, "VZ": 235, "PFE": 240,
    "CVX": 235, "PG": 275, "KO": 215, "PEP": 180, "MRK": 215, "INTC": 215, "CSCO": 235, "HD": 230, "BAC": 275,
    "C": 160, "IBM": 122, "PM": 122, "MO": 88, "ABBV": 108, "BMY": 75, "LLY": 107, "AMGN": 112, "MCD": 158,
    "WMT": 315, "CMCSA": 192, "UNH": 232, "MMM": 100, "CAT": 78, "HON": 127, "UNP": 120, "UPS": 88, "LMT": 103,
    "TXN": 108, "QCOM": 92, "AVGO": 114, "ORCL": 190, "V": 378, "MA": 270, "NKE": 132, "SBUX": 101, "COST": 116,
    "TGT": 44, "LOW": 79, "DUK": 64, "SO": 58, "D": 62, "NEE": 98, "EXC": 46, "COP": 68, "SLB": 55, "MDT": 131,
    "ABT": 147, "GILD": 86, "USB": 84, "GS": 75, "MS": 72, "PNC": 62, "AXP": 103, "BLK": 72, "CL": 62, "MDLZ": 78,
    "KMB": 46, "KMI": 47, "WMB": 34, "SPG": 50, "GIS": 32,
}


def costo(activo: str) -> float:
    return COSTO_ANCHO if activo in ("UNG", *GRANOS) else lab39.costo(activo)


def fines_de_mes(ses: list[date]) -> list[int]:
    """Posición de la última sesión de cada mes completo (la última de la lista cierra el mes: llega hasta el sello)."""
    return [i for i in range(len(ses)) if i + 1 == len(ses) or ses[i].month != ses[i + 1].month]


def evento(ses: list[date], entra: int, sale: int, s: float, cst: float, tasa: float = PRESTAMO) -> dict:
    """Un evento va del cierre `entra` al cierre `sale`; el préstamo se paga por días naturales de las patas cortas."""
    return {"fecha": ses[sale], "entra": entra, "sale": sale, "s": float(s),
            "costo": (cst + tasa * (ses[sale] - ses[entra]).days / 365) if s else 0.0}


# ---------------- eventos de cada prueba (solo usan datos hasta el cierre `entra`) ----------------

def f1_divisas(ses: list[date], spy: np.ndarray) -> list[dict]:
    fin, cst = fines_de_mes(ses), float(np.mean([costo(a) for a in DIVISAS]))
    out = []
    for prev, t in itertools.pairwise(fin):
        if t - 2 > prev:
            s = np.sign(spy[t - 2] / spy[prev] - 1)
            out.append(evento(ses, t - 2, t, s, cst, PRESTAMO if s < 0 else 0.0))
    return out


def dias_de_pago(ses: list[date], pagos: pd.Series) -> np.ndarray:
    """Lo pagado hoy y ayer frente al percentil 80 de las 252 sesiones previas. Un pago en feriado cae en la siguiente."""
    x = np.zeros(len(ses))
    for d, v in pagos.items():
        i = int(np.searchsorted(ses, d))
        if i < len(ses):
            x[i] += v
    dos = pd.Series(x).rolling(2).sum()
    return (dos > dos.shift(1).rolling(252).quantile(0.8)).to_numpy()


def f2_dividendos(ses: list[date], alto: np.ndarray) -> list[dict]:
    """Día suelto de SPY; los días seguidos comparten una entrada y una salida."""
    medio, out = costo("SPY") / 2, []
    for i in np.flatnonzero(alto):
        if i == 0:
            continue
        sigue = i + 1 < len(alto) and alto[i + 1]
        ev = evento(ses, i - 1, i, 1, 0.0, 0.0)
        ev["costo"] = medio * (not alto[i - 1]) + medio * (not sigue)
        out.append(ev)
    return out


def jueves_de_gas(ses: list[date]) -> list[int]:
    """Jueves de informe con fecha segura: sin feriado federal ese día ni el anterior."""
    feriados = {d.date() for d in USFederalHolidayCalendar().holidays(str(ses[0]), str(ses[-1] + timedelta(days=7)))}
    raros = feriados | set(SIN_FECHA_SEGURA)
    return [i for i, d in enumerate(ses) if i and d.weekday() == 3 and not {d, d - timedelta(days=1)} & raros
            and ses[i - 1] == d - timedelta(days=1)]


def f3_gas(ses: list[date]) -> list[dict]:
    return [evento(ses, i - 1, i, -1, costo("UNG"), PRESTAMO_UNG) for i in jueves_de_gas(ses)]


def liquidacion(d: date) -> int:
    return next(dias for hasta, dias in LIQUIDACION if d < hasta)


def f4_efectivo(ses: list[date], spy: np.ndarray) -> list[dict]:
    out = []
    for t in fines_de_mes(ses):
        e = t - (liquidacion(ses[t]) + 1)
        if e >= 5:
            s = -np.sign(spy[e] / spy[e - 5] - 1)
            out.append(evento(ses, e, t, s, costo("SPY"), PRESTAMO if s < 0 else 0.0))
    return out


def f5_paises(ses: list[date], spy: np.ndarray, otro: np.ndarray, nombre: str) -> list[dict]:
    fin = fines_de_mes(ses)
    return [evento(ses, t - 5, t, -np.sign(spy[t - 5] / spy[prev] - otro[t - 5] / otro[prev]),
                   costo("SPY") + costo(nombre)) for prev, t in itertools.pairwise(fin) if t - 5 > prev]


def f6_wasde(ses: list[date], fechas: list[date]) -> list[dict]:
    pos, cst = {d: i for i, d in enumerate(ses)}, float(np.mean([costo(a) for a in GRANOS]))
    return [evento(ses, pos[f] - 1, pos[f], 1, cst, 0.0) for f in fechas if pos.get(f, 0) > 0]


# ---------------- medida ----------------

def compuesto(r: np.ndarray, a: int, z: int) -> float:
    """Rendimiento del cierre `a` al cierre `z`: cada activo se compone por separado y la canasta pesa igual al entrar."""
    return float((np.prod(1 + r[a + 1: z + 1], axis=0) - 1).mean())


def medir(evs: list[dict], r: np.ndarray, ses: list[date], contra: np.ndarray | None = None) -> pd.DataFrame:
    """Neto (`neto`) y exceso (`x`): el exceso resta la media diaria de los días sin evento del mismo tramo.
    `r` es sesiones × activos de la canasta; `contra`, la pata contraria de un par. Un evento al que le falte un precio
    queda con x vacío: se descarta al resumir, pero cuenta como esperado en la cobertura."""
    r = np.asarray(r, float).reshape(len(ses), -1)
    diario = r.mean(axis=1) - (0 if contra is None else contra)
    ev = pd.DataFrame(evs)
    ev = ev.loc[(ev.fecha >= DISENO[0]) & (ev.fecha < JUICIO[1])].reset_index(drop=True)
    en_evento = np.zeros(len(ses), bool)
    for a, z in zip(ev.entra, ev.sale, strict=True):
        en_evento[a + 1: z + 1] = True
    f = np.array(ses)
    bruto = np.array([compuesto(r, a, z) - (0 if contra is None else compuesto(contra[:, None], a, z))
                      for a, z in zip(ev.entra, ev.sale, strict=True)])
    media = np.zeros(len(ev))
    for a, z in (DISENO, JUICIO):
        resto = diario[(f >= a) & (f < z) & ~en_evento]
        media[((ev.fecha >= a) & (ev.fecha < z)).to_numpy()] = np.nanmean(resto) if len(resto) else 0.0
    ev["neto"] = ev.s * bruto - ev.costo
    ev["x"] = ev.s * (bruto - media * (ev.sale - ev.entra)) - ev.costo
    return ev


def cobertura_eventos(ev: pd.DataFrame, esperados: list[date] | None = None) -> bool:
    """Al menos 90 % de los eventos esperados con todos sus precios, en cada tramo por separado."""
    validos = ev.loc[np.isfinite(ev.x)]
    todos = pd.DataFrame({"fecha": esperados if esperados is not None else list(ev.fecha)})
    return all(len(bloque(validos, t)) >= 0.9 * max(1, len(bloque(todos, t))) for t in (DISENO, JUICIO))


def resumir(ev: pd.DataFrame) -> dict:
    n = len(ev)
    if not n:
        return {"n": 0, "x": np.nan, "neto": np.nan, "doble": np.nan, "sin_mejor": np.nan, "gana": np.nan, "p": 1.0}
    recorte = ev.x[ev.x <= ev.x.quantile(0.9)]
    return {"n": n, "x": 1e4 * ev.x.mean(), "neto": 1e4 * ev.neto.mean(), "doble": 1e4 * (ev.x - ev.costo).mean(),
            "sin_mejor": 1e4 * recorte.mean(), "gana": 100 * float((ev.neto > 0).mean()),
            "p": permutacion(list(ev.fecha), ev.x.to_numpy())}


def juzgar(pruebas: dict[str, tuple[pd.DataFrame, bool]]) -> tuple[dict, dict[str, bool]]:
    res, ps = {}, {}
    for h, (ev, suficiente) in pruebas.items():
        ev = ev.loc[np.isfinite(ev.x.astype(float))]
        d, j = resumir(bloque(ev, DISENO)), resumir(bloque(ev, JUICIO))
        ok = suficiente and d["x"] > 0 and j["x"] > 0 and j["neto"] > 0
        res[h] = {"datos": suficiente, "diseno": d, "juicio": j,
                  "anios": {str(a): 1e4 * g.x.mean() for a, g in ev.groupby(ev.fecha.map(lambda v: v.year))}}
        ps[h] = j["p"] if ok else 1.0
    return res, holm(ps)


# ---------------- datos (Alpaca, solo en el runner) ----------------

def barras(simbolos: list[str], ajustadas: bool) -> pd.DataFrame:
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame

    cli = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    b = cli.get_stock_bars(StockBarsRequest(
        symbol_or_symbols=simbolos, timeframe=TimeFrame.Day, start=datetime(2015, 1, 1, tzinfo=UTC),
        end=datetime(2025, 1, 1, tzinfo=UTC), feed=DataFeed.SIP,
        adjustment=Adjustment.ALL if ajustadas else Adjustment.RAW)).df.reset_index()
    return b.loc[pd.to_datetime(b.timestamp, utc=True) < pd.Timestamp("2025-01-01", tz="UTC")]


def dividendos() -> pd.DataFrame:
    """Dividendos en efectivo 2015–2024: símbolo, ex-fecha, fecha de pago y monto por acción."""
    from alpaca.data.enums import CorporateActionsType
    from alpaca.data.historical.corporate_actions import CorporateActionsClient
    from alpaca.data.requests import CorporateActionsRequest

    cli = CorporateActionsClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"), raw_data=True)
    filas = []
    for anio in range(2015, 2025):
        crudo = cli.get_corporate_actions(CorporateActionsRequest(
            symbols=list(CAPITAL), types=[CorporateActionsType.CASH_DIVIDEND], start=date(anio, 1, 1),
            end=date(anio, 12, 31), limit=None))
        filas += crudo.get("cash_dividends", [])
    x = pd.DataFrame(filas, columns=["symbol", "ex_date", "payable_date", "rate"]).dropna().drop_duplicates()
    for c in ("ex_date", "payable_date"):
        x[c] = pd.to_datetime(x[c]).dt.date
    return x


def pagos_en_dinero(div: pd.DataFrame, crudas: pd.DataFrame) -> pd.Series:
    """Pago por fecha: monto / cierre sin ajustar previo a la ex-fecha × capitalización fija."""
    c = crudas.assign(fecha=pd.to_datetime(crudas.timestamp, utc=True).dt.tz_convert("America/New_York").dt.date)
    c = c.pivot_table(index="fecha", columns="symbol", values="close").sort_index()
    fechas, filas = list(c.index), []
    for d in div.itertuples():
        i = int(np.searchsorted(fechas, d.ex_date)) - 1
        if d.symbol in c.columns and i >= 0 and d.payable_date < SELLO:
            precio = c[d.symbol].iloc[i]
            if np.isfinite(precio) and precio > 0:
                filas.append((d.payable_date, float(d.rate) / precio * CAPITAL[d.symbol]))
    return pd.DataFrame(filas, columns=["fecha", "monto"]).groupby("fecha").monto.sum()


def cobertura_dividendos(div: pd.DataFrame) -> float:
    """Parte de las empresas con al menos 3 dividendos en cada año de 2016 a 2024."""
    anio = div.payable_date.map(lambda d: d.year)
    n = div.groupby(["symbol", anio]).size().unstack(fill_value=0).reindex(columns=range(2016, 2025), fill_value=0)
    return float((n >= 3).all(axis=1).sum() / len(CAPITAL))


# ---------------- informe ----------------

def informe(res: dict, pasa: dict[str, bool], notas: list[str]) -> str:
    txt = ["# LAB-FD1 · resultados", "",
           ("Generado por `herramientas/labfd1.py` con el protocolo de `investigacion/LAB_FD1.md` (subido antes de la "
            "corrida). En pb por evento. «Exceso» resta la media de los días sin evento y el costo; «neto» solo el costo."),
           "", "| prueba | tramo | eventos | exceso | neto | exceso con costo doble | exceso sin el mejor 10 % | gana % | p |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for h, v in res.items():
        for k, tramo in (("diseno", "2016–21"), ("juicio", "2022–24")):
            a = v[k]
            txt.append(f"| {h} | {tramo} | {a['n']} | {a['x']:+.1f} | {a['neto']:+.1f} | {a['doble']:+.1f} | "
                       f"{a['sin_mejor']:+.1f} | {a['gana']:.0f} | {a['p']:.4f} |")
    txt += ["", "## Veredicto (Holm al 5 % sobre seis)", ""]
    dura = 0.05 / PRUEBAS_ACUMULADAS
    for h, v in res.items():
        dicho = "PASA" if pasa[h] else ("no pasa" if v["datos"] else "faltan datos")
        extra = f"; barra dura (p < {dura:.4f}): {'sí' if v['juicio']['p'] < dura else 'no'}" if pasa[h] else ""
        txt.append(f"- {h}: **{dicho}**{extra}")
    txt += ["", "## Exceso medio por año (descriptivo)", ""]
    txt += [f"- {h}: " + " · ".join(f"{a}: {x:+.0f}" for a, x in v["anios"].items()) for h, v in res.items()]
    return "\n".join([*txt, "", "## Datos", "", *[f"- {n}" for n in notas]]) + "\n"


def main(carpeta: str) -> None:
    del carpeta  # el flujo la pasa siempre; aquí no se guarda ninguna barra
    sys.stdout.reconfigure(encoding="utf-8")
    r = rendimientos(barras(ACTIVOS, True), ACTIVOS)
    r = r.loc[r.SPY.notna() | (r.index == r.index[0])]
    ses = list(r.index)
    c = (1 + r.fillna(0)).cumprod()
    spy = c.SPY.to_numpy()
    cobertura = r.loc[[d >= DISENO[0] for d in ses]].notna().mean()
    notas = ["Sesiones con precio, 2016–24: " + ", ".join(f"{a} {100 * v:.1f} %" for a, v in cobertura.items())]

    pares = {a: medir(f5_paises(ses, spy, c[a].to_numpy(), a), r.SPY.to_numpy(), ses, r[a].to_numpy()) for a in PAISES}
    f5 = pares["EFA"][["fecha"]].assign(**{k: (pares["EFA"][k] + pares["EEM"][k]) / 2 for k in ("x", "neto", "costo")})
    f1 = medir(f1_divisas(ses, spy), r[DIVISAS].to_numpy(), ses)
    f3, f4 = medir(f3_gas(ses), r.UNG.to_numpy(), ses), medir(f4_efectivo(ses, spy), r.SPY.to_numpy(), ses)
    wasde = [date.fromisoformat(d) for d in json.loads(WASDE.read_text(encoding="utf-8"))["fechas"]]
    f6 = medir(f6_wasde(ses, wasde), r[GRANOS].to_numpy(), ses)
    pruebas = {
        "F1 cobertura de divisas": (f1, cobertura_eventos(f1)),
        "F2 pago de dividendos": (pd.DataFrame(columns=["fecha", "x", "neto", "costo"]), False),
        "F3 inventario de gas": (f3, cobertura_eventos(f3)),
        "F4 efectivo de fin de mes": (f4, cobertura_eventos(f4)),
        "F5 rebalanceo entre países": (f5, cobertura_eventos(f5)),
        "F6 informe WASDE": (f6, cobertura_eventos(f6, wasde)),
    }
    try:
        div = dividendos()
        cob = cobertura_dividendos(div)
        notas.append(f"Dividendos: {len(div)} pagos; {100 * cob:.0f} % de {len(CAPITAL)} empresas con 3 o más cada año")
        alto = dias_de_pago(ses, pagos_en_dinero(div, barras(list(CAPITAL), False)))
        evs = f2_dividendos(ses, alto)
        if evs:
            pruebas["F2 pago de dividendos"] = (medir(evs, r.SPY.to_numpy(), ses), cob >= 0.8)
    except Exception as e:  # noqa: BLE001 — sin dividendos la prueba cuenta como «faltan datos»
        notas.append(f"Dividendos no disponibles: {type(e).__name__}")
        print(f"Dividendos: {e}")
    res, pasa = juzgar(pruebas)
    txt = informe(res, pasa, notas)
    RESULTADOS.write_text(txt, encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "detalle": res}, ensure_ascii=False, indent=1, default=float),
                       encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1])
