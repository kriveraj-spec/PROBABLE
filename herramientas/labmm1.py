"""LAB-MM1: cinco señales de corto plazo en mercados distintos (protocolo en investigacion/LAB_MM1.md).

M1 fondos de países de noche, M2 prima de volatilidad (VIXY), M3 tendencia semanal en cripto, M4 petróleo y gas tras el
inventario y M5 parejas de activos parecidos. Diseño 2016–21, juicio 2022–24 con Holm sobre cinco. 2025+ sellado.
Uso: uv run python -m herramientas.labmm1 CARPETA_DATOS"""

from __future__ import annotations

import io
import itertools
import json
import sys
import time
import urllib.request
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar

from herramientas import lab39
from herramientas.lab45 import holm
from herramientas.lab76 import DISENO, JUICIO, bloque, permutacion
from herramientas.labfd1 import SIN_FECHA_SEGURA, barras, jueves_de_gas
from probable import intradia

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_MM1_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labmm1_resumen.json"
SELLO = date(2025, 1, 1)
PRUEBAS_ACUMULADAS = 89  # 84 hipótesis en el registro antes de esta tanda + estas cinco

ASIA = ["EWJ", "EWH", "EWT", "EWY", "EWA", "FXI"]
EUROPA = ["EWG", "EWU", "EWQ", "EWI", "EWP", "EWL"]
CIERRE_LOCAL = {**dict.fromkeys(ASIA, 0), **dict.fromkeys(EUROPA, 120)}  # minutos desde 9:30: 9:30 y 11:30
DECIDE = ULTIMA = 375  # vela de 15:45, la última de la sesión
UMBRAL_SPY = 0.005
MONEDAS = ["BTC-USD", "ETH-USD", "LTC-USD"]
SEMANAS = 4
PAREJAS = [("GDX", "GDXJ"), ("GLD", "SLV"), ("FCX", "SCCO"), ("XOM", "CVX"), ("COP", "EOG"), ("SLB", "HAL"),
           ("USO", "BNO"), ("EWG", "EWQ"), ("EWA", "EWC"), ("EWI", "EWP"), ("EWT", "EWY"), ("FXI", "MCHI"),
           ("KO", "PEP"), ("V", "MA"), ("HD", "LOW"), ("JPM", "BAC"), ("GS", "MS"), ("UPS", "FDX"), ("PG", "CL"),
           ("T", "VZ"), ("MRK", "PFE"), ("WMT", "TGT"), ("UNP", "CSX"), ("LMT", "NOC")]
VENTANA, ENTRADA_Z, DURACION = 20, 2.0, 5
COSTO_ANCHO = 12e-4  # UNG y VIXY: medio spread de 5 pb + 1 pb de deslizamiento, ida y vuelta
PRESTAMO, PRESTAMO_VIXY = 0.01, 0.05
COSTO_CRIPTO = intradia.TARIFA_CRIPTO + intradia.MEDIO_SPREAD_CRIPTO  # por lado


def costo(activo: str) -> float:
    return COSTO_ANCHO if activo in ("UNG", "VIXY") else lab39.costo(activo)


# ---------------- tabla intradía ----------------

def velas(b: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Aperturas y cierres por sesión (filas) y minuto desde las 9:30 (columnas), solo horario regular."""
    t = pd.to_datetime(b.timestamp, utc=True).dt.tz_convert(intradia.ZONA)
    m = t.dt.hour * 60 + t.dt.minute - (9 * 60 + 30)
    d = b.assign(fecha=t.dt.date, m=m).loc[(m >= 0) & (m < 390) & (t.dt.date < SELLO)]
    columnas = range(0, 390, 15)
    return tuple(d.pivot_table(index="fecha", columns="m", values=v, aggfunc="last").reindex(columns=columnas)
                 for v in ("open", "close"))


# ---------------- M1: países de noche ----------------

def m1_paises(ab: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Entra a las 15:45 contra el movimiento de SPY desde el cierre local y sale a la apertura siguiente, contra SPY."""
    spy = ab["SPY"]
    partes = []
    for a, desde in CIERRE_LOCAL.items():
        o = ab[a].reindex(spy.index)
        previo = spy[DECIDE] / spy[desde] - 1
        s = -np.sign(previo).where(previo.abs() >= UMBRAL_SPY)
        par = (o[0].shift(-1) / o[DECIDE] - 1) - (spy[0].shift(-1) / spy[DECIDE] - 1)
        partes.append(pd.DataFrame({"fecha": spy.index, "activo": a, "s": s.to_numpy(), "bruto": par.to_numpy(),
                                    "sale": pd.Series(spy.index).shift(-1).to_numpy(),
                                    "costo": costo(a) + costo("SPY") + PRESTAMO / 365}))
    x = pd.concat(partes).dropna(subset=["s", "sale"])
    return agrupar(x)


def agrupar(x: pd.DataFrame) -> pd.DataFrame:
    """Un evento por fecha de decisión: media de los activos con señal. `esperados` guarda cuántos debía haber."""
    x = x.assign(neto=x.s * x.bruto - x.costo)
    g = x.groupby("fecha")
    return pd.DataFrame({"neto": g.neto.mean(), "costo": g.costo.mean(), "validos": g.neto.count(),
                         "esperados": g.size()}).reset_index()


# ---------------- M2: prima de volatilidad ----------------

def m2_volatilidad(r: pd.DataFrame, vix: pd.Series, vix3m: pd.Series) -> pd.DataFrame:
    """Semanal: corto VIXY + corto SPY por su beta de 60 sesiones, si VIX < VIX3M en la sesión anterior a la entrada.
    Rendimiento sobre todo el capital comprometido (1 + |beta|)."""
    ses = list(r.index)
    vix, vix3m = vix.reindex(ses), vix3m.reindex(ses)  # cada serie de Cboe empieza en otra fecha
    contango = (vix < vix3m).where(vix.notna() & vix3m.notna())
    beta = (r.VIXY.rolling(60).cov(r.SPY) / r.SPY.rolling(60).var()).clip(upper=0)
    fin = [i for i in range(len(ses) - 1) if ses[i].isocalendar()[:2] != ses[i + 1].isocalendar()[:2]] + [len(ses) - 1]
    filas = []
    for e, z in itertools.pairwise(fin):
        if e < 61:
            continue
        b, senal = beta.iloc[e - 1], contango.iloc[e - 1]
        if senal is False or senal == 0:
            continue  # curva invertida: fuera
        v, m = (np.prod(1 + r[a].to_numpy()[e + 1: z + 1]) - 1 for a in ("VIXY", "SPY"))
        dias = (ses[z] - ses[e]).days / 365
        capital = 1 + abs(b)
        cst = (costo("VIXY") + PRESTAMO_VIXY * dias + abs(b) * (costo("SPY") + PRESTAMO * dias)) / capital
        bruto = (-v + b * m) / capital if pd.notna(senal) else np.nan
        filas.append({"fecha": ses[z], "neto": bruto - cst, "costo": cst})
    return pd.DataFrame(filas)


# ---------------- M3: cripto ----------------

def m3_cripto(c: pd.DataFrame) -> pd.DataFrame:
    """Cada lunes 00:00 UTC (cierre del domingo): comprado una semana si subió en las 4 anteriores; si no, fuera."""
    dom = c.loc[[d.weekday() == 6 for d in c.index]]
    pos = (dom / dom.shift(SEMANAS) - 1).gt(0).astype(float).where(dom.shift(SEMANAS).notna() & dom.notna())
    r = dom.shift(-1) / dom - 1
    cambio = pos.diff().abs().fillna(pos)
    neto = pos * r - cambio * COSTO_CRIPTO
    sale = pd.Series(dom.index).shift(-1)
    ev = pd.DataFrame({"fecha": sale.to_numpy(), "neto": neto.mean(axis=1, skipna=False).to_numpy(),
                       "costo": (cambio * COSTO_CRIPTO).mean(axis=1).to_numpy()})
    ev["x"] = np.nan
    for a, z in (DISENO, JUICIO):
        t = ((sale >= a) & (sale < z)).to_numpy()
        ev.loc[t, "x"] = (neto[t] - pos[t] * r[t].mean()).mean(axis=1, skipna=False).to_numpy()
    primera = int(pos.notna().all(axis=1).to_numpy().argmax())  # desde que cotizan las tres; un hueco posterior cuenta
    return ev.iloc[primera:].dropna(subset=["fecha"])


# ---------------- M4: inventarios ----------------

def miercoles_de_petroleo(ses: list[date]) -> list[date]:
    """Miércoles de informe a las 10:30 con fecha segura: sin feriado federal de lunes a miércoles."""
    feriados = {d.date() for d in USFederalHolidayCalendar().holidays(str(ses[0]), str(ses[-1] + timedelta(days=7)))}
    raros = feriados | set(SIN_FECHA_SEGURA)
    return [d for d in ses if d.weekday() == 2 and not {d - timedelta(days=k) for k in range(3)} & raros]


def m4_inventario(o: pd.DataFrame, c: pd.DataFrame, fechas: list[date], activo: str) -> pd.DataFrame:
    """Sigue de 11:00 al cierre la reacción de 10:30 a 11:00."""
    ses = o.index
    s = np.sign(o[90] / o[60] - 1)
    r = c[ULTIMA] / o[90] - 1
    es = pd.Series(ses.isin(fechas), index=ses)
    x = pd.DataFrame({"fecha": ses, "activo": activo, "s": s.to_numpy(), "bruto": r.to_numpy(), "costo": costo(activo)})
    return x.loc[es.to_numpy()]


# ---------------- M5: parejas ----------------

def m5_parejas(o: pd.DataFrame, c: pd.DataFrame) -> pd.DataFrame:
    """|z| ≥ 2 al cierre t: contra la brecha desde la apertura t+1 hasta el cierre t+5. Sin operaciones encimadas."""
    ses, filas = list(c.index), []
    for a, b in PAREJAS:
        brecha = np.log(c[a] / c[b])
        z = ((brecha - brecha.rolling(VENTANA).mean()) / brecha.rolling(VENTANA).std()).to_numpy()
        libre = 0
        for t in range(VENTANA, len(ses) - DURACION):
            if t < libre or not abs(z[t]) >= ENTRADA_Z:
                continue
            sale = t + DURACION
            r = (c[a].iloc[sale] / o[a].iloc[t + 1]) - (c[b].iloc[sale] / o[b].iloc[t + 1])
            dias = (ses[sale] - ses[t + 1]).days / 365
            cst = costo(a) + costo(b) + PRESTAMO * dias
            filas.append({"fecha": ses[sale], "pareja": f"{a}/{b}", "neto": -np.sign(z[t]) * r - cst, "costo": cst})
            libre = sale
    return pd.DataFrame(filas)


# ---------------- juicio ----------------

def resumir(ev: pd.DataFrame) -> dict:
    if ev.empty:
        return {"n": 0, "neto": np.nan, "x": np.nan, "doble": np.nan, "sin_mejor": np.nan, "peor": np.nan,
                "gana": np.nan, "error": np.nan, "p": 1.0}
    mes = ev.x.groupby([d.year * 100 + d.month for d in ev.fecha]).sum()
    return {"n": len(ev), "neto": 1e4 * ev.neto.mean(), "x": 1e4 * ev.x.mean(),
            "doble": 1e4 * (ev.x - ev.costo).mean(), "sin_mejor": 1e4 * ev.x[ev.x <= ev.x.quantile(0.9)].mean(),
            "peor": 1e4 * ev.neto.min(), "gana": 100 * float((ev.neto > 0).mean()),
            "error": 1e4 * float(np.sqrt((mes**2).sum())) / len(ev), "p": permutacion(list(ev.fecha), ev.x.to_numpy())}


def cobertura(ev: pd.DataFrame) -> bool:
    """≥ 90 % de los eventos (o de las patas, si la tabla las cuenta) con precio, en cada tramo."""
    def parte(t: pd.DataFrame) -> float:
        if t.empty:
            return 0.0
        if "esperados" in t:
            return t.validos.sum() / t.esperados.sum()
        return float(t.neto.notna().mean())
    return all(parte(bloque(ev, t)) >= 0.9 for t in (DISENO, JUICIO))


def juzgar(pruebas: dict[str, pd.DataFrame]) -> tuple[dict, dict[str, bool]]:
    res, ps = {}, {}
    for h, ev in pruebas.items():
        ev = ev if "x" in ev else ev.assign(x=ev.neto)
        datos = cobertura(ev)
        ev = ev.loc[ev.x.notna() & (ev.fecha >= DISENO[0]) & (ev.fecha < JUICIO[1])]
        d, j = resumir(bloque(ev, DISENO)), resumir(bloque(ev, JUICIO))
        ps[h] = j["p"] if datos and d["x"] > 0 and j["x"] > 0 and j["neto"] > 0 else 1.0
        res[h] = {"datos": datos, "diseno": d, "juicio": j,
                  "anios": {str(a): 1e4 * g.x.mean() for a, g in ev.groupby(ev.fecha.map(lambda v: v.year))}}
    return res, holm(ps)


# ---------------- datos (solo en el runner) ----------------

def _get(url: str) -> bytes:
    for intento in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}),
                                        timeout=60) as r:
                return r.read()
        except OSError:
            if intento == 3:
                raise
            time.sleep(5 * (intento + 1))
    raise RuntimeError("inalcanzable")


def indice_cboe(nombre: str) -> pd.Series:
    d = pd.read_csv(io.BytesIO(_get(f"https://cdn.cboe.com/api/global/us_indices/daily_prices/{nombre}_History.csv")))
    s = pd.Series(d["CLOSE"].to_numpy(float), index=pd.to_datetime(d["DATE"]).dt.date)
    return s[s.index < SELLO]


def monedas() -> pd.DataFrame:
    """Cierres diarios UTC de Coinbase, 2016–2024. El índice es el día que termina en ese cierre."""
    out = {}
    for m in MONEDAS:
        s, a = {}, datetime(2016, 1, 1, tzinfo=UTC)
        fin = datetime(2024, 12, 31, tzinfo=UTC)
        while a <= fin:
            z = min(a + timedelta(days=299), fin)
            for v in json.loads(_get(f"https://api.exchange.coinbase.com/products/{m}/candles?granularity=86400"
                                     f"&start={a:%Y-%m-%dT%H:%M:%SZ}&end={z:%Y-%m-%dT%H:%M:%SZ}")):
                s[datetime.fromtimestamp(v[0], UTC).date()] = float(v[4])
            a = z + timedelta(days=1)
            time.sleep(0.4)
        out[m] = pd.Series(s)
    c = pd.DataFrame(out).sort_index()
    return c.loc[c.index < SELLO]


def barras_15m(simbolos: list[str]) -> dict[str, tuple[pd.DataFrame, pd.DataFrame]]:
    import os

    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame, TimeFrameUnit

    cli = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    out = {}
    for s in simbolos:
        partes = []
        for anio in range(2016, 2025):
            partes.append(cli.get_stock_bars(StockBarsRequest(
                symbol_or_symbols=s, timeframe=TimeFrame(15, TimeFrameUnit.Minute), feed=DataFeed.SIP,
                start=datetime(anio, 1, 1, tzinfo=UTC), end=datetime(anio + 1, 1, 1, tzinfo=UTC),
                adjustment=Adjustment.ALL)).df.reset_index())
            time.sleep(1)  # la clave se comparte con la cuenta paper
        out[s] = velas(pd.concat(partes).drop_duplicates("timestamp"))
        print(f"{s}: {len(out[s][0])} sesiones", flush=True)
    return out


def informe(res: dict, pasa: dict[str, bool], notas: list[str]) -> str:
    txt = ["# LAB-MM1 · resultados", "",
           ("Generado por `herramientas/labmm1.py` con el protocolo de `investigacion/LAB_MM1.md` (subido antes de la "
            "corrida). En pb por evento, después de costos. «Exceso» es igual al neto salvo en M3, donde además resta "
            "la subida media de la moneda. «Error» es el error típico agrupado por mes."), "",
           "| prueba | tramo | eventos | neto | exceso | error | con costo doble | sin el mejor 10 % | peor | gana % | p |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for h, v in res.items():
        for k, tramo in (("diseno", "2016–21"), ("juicio", "2022–24")):
            a = v[k]
            txt.append(f"| {h} | {tramo} | {a['n']} | {a['neto']:+.1f} | {a['x']:+.1f} | {a['error']:.1f} | "
                       f"{a['doble']:+.1f} | {a['sin_mejor']:+.1f} | {a['peor']:+.0f} | {a['gana']:.0f} | {a['p']:.4f} |")
    txt += ["", f"## Veredicto (Holm al 5 % sobre {len(res)})", ""]
    dura = 0.05 / PRUEBAS_ACUMULADAS
    for h, v in res.items():
        dicho = "PASA" if pasa[h] else ("no pasa" if v["datos"] else "faltan datos")
        extra = f"; barra dura (p < {dura:.5f}): {'sí' if v['juicio']['p'] < dura else 'no'}" if pasa[h] else ""
        txt.append(f"- {h}: **{dicho}**{extra}")
    txt += ["", "## Exceso medio por año (descriptivo)", ""]
    txt += [f"- {h}: " + " · ".join(f"{a}: {x:+.0f}" for a, x in v["anios"].items()) for h, v in res.items()]
    return "\n".join([*txt, "", "## Datos y detalle (descriptivo)", "", *[f"- {n}" for n in notas]]) + "\n"


def main(carpeta: str) -> None:
    del carpeta  # el flujo la pasa siempre; aquí no se guarda ninguna barra
    sys.stdout.reconfigure(encoding="utf-8")
    notas = []
    diarias = barras(sorted({"SPY", "VIXY", *(a for p in PAREJAS for a in p)}), True)
    diarias = diarias.assign(fecha=pd.to_datetime(diarias.timestamp, utc=True).dt.tz_convert(intradia.ZONA).dt.date)
    o, c = (diarias.pivot_table(index="fecha", columns="symbol", values=v).sort_index() for v in ("open", "close"))
    o, c = o.loc[c.SPY.notna()], c.loc[c.SPY.notna()]
    en = c.loc[c.index >= DISENO[0]]
    flojos = {a: v for a, v in en.notna().mean().items() if v < 0.99}
    notas.append(f"Diarias: {len(en)} sesiones; símbolos con menos del 99 %: " + (str(flojos) if flojos else "ninguno"))

    m2 = m2_volatilidad(c[["SPY", "VIXY"]].pct_change(), indice_cboe("VIX"), indice_cboe("VIX3M"))
    m3 = m3_cripto(monedas())
    m5 = m5_parejas(o, c)
    intr = barras_15m(["SPY", *ASIA, *EUROPA, "USO", "UNG"])
    ses = list(intr["SPY"][0].index)
    m4 = pd.concat([m4_inventario(*intr["USO"], miercoles_de_petroleo(ses), "USO"),
                    m4_inventario(*intr["UNG"], [ses[i] for i in jueves_de_gas(ses)], "UNG")])
    m4 = m4.assign(neto=m4.s * m4.bruto - m4.costo)
    pruebas = {
        "M1 países de noche": m1_paises({a: v[0] for a, v in intr.items()}),
        "M2 prima de volatilidad": m2,
        "M3 tendencia en cripto": m3,
        "M4 petróleo y gas tras el inventario": m4,
        "M5 parejas parecidas": m5,
    }
    otros = []
    for a in ("USO", "UNG"):
        todos = m4_inventario(*intr[a], ses, a)
        resto = todos.loc[~todos.fecha.isin(m4.loc[m4.activo == a, "fecha"])]
        otros.append(f"{a} {1e4 * (resto.s * resto.bruto).mean():+.1f}")
    notas.append("M4, la misma regla en días sin informe, antes de costos (pb): " + ", ".join(otros))
    j = bloque(m5.dropna(), JUICIO).groupby("pareja").neto.mean().mul(1e4)
    notas.append(f"M5: {int((j > 0).sum())} de {len(j)} parejas ganan en 2022–24: "
                 + ", ".join(f"{a} {v:+.0f}" for a, v in j.sort_values(ascending=False).items()))
    res, pasa = juzgar(pruebas)
    txt = informe(res, pasa, notas)
    RESULTADOS.write_text(txt, encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "detalle": res}, ensure_ascii=False, indent=1, default=float),
                       encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1])
