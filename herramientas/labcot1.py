"""LAB-COT1: el índice COT de los comerciales («smart money») como indicador semanal (protocolo en investigacion/LAB_COT1.md).

H1: comprar con el índice en 80 o más y vender con 20 o menos gana tras costos, en 1993–2015 y otra vez en 2016–2024.
H2: gana más que la misma regla hecha solo con el precio, sin mirar el informe. 2025+ sellado.
Uso: uv run python -m herramientas.labcot1 CARPETA_DATOS   (con SONDEO=1 solo dice qué datos hay, sin resultados)"""

from __future__ import annotations

import html
import io
import json
import os
import re
import sys
import time
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab39 import bootstrap, costo
from herramientas.lab45 import holm
from probable import cot

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_COT1_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labcot1_resumen.json"
DISENO, JUICIO = ("1993-01-01", "2016-01-01"), ("2016-01-01", "2025-01-01")
SEMANAS = (26, 52, 156)
GRUPO, SEMILLA = "comerciales", 101
VOLATILIDAD, VENTANA = 0.10, 60  # cada mercado apunta a 10 % anual con su σ de 60 sesiones, sin pasar de 1 vez
COSTO_VIEJO = 5e-4  # ida y vuelta en los mercados de 1993–2015
CORTE = pd.Timestamp("2015-12-31")

# Mercado → códigos CFTC. 1993–2015: divisas, bolsa, bonos y energía con precios públicos.
VIEJOS = {"EUR": ("099741",), "GBP": ("096742",), "JPY": ("097741",), "CHF": ("092741",), "CAD": ("090741",),
          "AUD": ("232741",), "MXN": ("095741",), "BOLSA": ("138741",), "BONO2": ("042601",), "BONO10": ("043602",),
          "PETROLEO": ("067651",), "CALEFACCION": ("022651",), "GAS": ("023651",)}
DIVISAS = {"EUR": ("DEXUSEU", 1), "GBP": ("DEXUSUK", 1), "AUD": ("DEXUSAL", 1), "JPY": ("DEXJPUS", -1),
           "CHF": ("DEXSZUS", -1), "CAD": ("DEXCAUS", -1), "MXN": ("DEXMXUS", -1)}  # −1: viene en unidades por dólar
EIA = "https://www.eia.gov/dnav/{}/hist/{}D.htm"
ENERGIA = {"PETROLEO": ("pet", "rclc1", "rclc2"), "GAS": ("ng", "rngc1", "rngc2"),
           "CALEFACCION": ("pet", "eer_epd2f_pe1_y35ny_dpg", "eer_epd2f_pe2_y35ny_dpg")}
# 2016–2024: los ETF que PROBABLE sí puede operar
# El futuro del Russell 2000 estuvo en ICE (23977A) entre 2008 y 2018: se suman los dos
NUEVOS = {"SPY": ("13874A",), "QQQ": ("209742",), "IWM": ("239742", "23977A"), "DIA": ("124603",), "TLT": ("020601",),
          "IEF": ("043602",), "SHY": ("042601",), "GLD": ("088691",), "SLV": ("084691",), "CPER": ("085692",),
          "USO": ("067651",), "UNG": ("023651",), "CORN": ("002602",), "SOYB": ("005602",), "WEAT": ("001602",),
          "FXE": ("099741",), "FXB": ("096742",), "FXY": ("097741",), "FXA": ("232741",), "FXC": ("090741",),
          "FXF": ("092741",)}
MESES = {m: i for i, m in enumerate(("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"), 1)}


# ---------------- datos ----------------

def bajar(url: str, ruta: Path) -> bytes:
    if not ruta.exists():
        time.sleep(2)
        with urllib.request.urlopen(urllib.request.Request(url, headers={"Accept": "*/*"}), timeout=120) as r:
            ruta.parent.mkdir(parents=True, exist_ok=True)
            ruta.write_bytes(r.read())
    return ruta.read_bytes()


def leer_eia(texto: str) -> pd.Series:
    """Tabla semanal de la EIA: «1983 Apr- 4 to Apr- 8» y cinco celdas, de lunes a viernes."""
    datos = {}
    for fila in re.findall(r"<tr[^>]*>(.*?)</tr>", texto, re.DOTALL | re.IGNORECASE):
        celdas = re.findall(r"<td[^>]*>(.*?)</td>", fila, re.DOTALL | re.IGNORECASE)
        c = [html.unescape(re.sub(r"<[^>]+>", "", x)).replace("\xa0", " ").strip() for x in celdas]
        m = re.match(r"(\d{4})\s+([A-Z][a-z]{2})-\s*(\d+)\s+to", c[0]) if c else None
        if m and m[2] in MESES:
            lunes = pd.Timestamp(int(m[1]), MESES[m[2]], int(m[3]))
            datos |= {lunes + pd.Timedelta(days=k): float(v) for k, v in enumerate(c[1:6]) if re.fullmatch(r"\d+\.?\d*|\.\d+", v)}
    if not datos:
        raise ValueError("la tabla de la EIA no tiene el formato esperado")
    return pd.Series(datos).sort_index()


def cambios_de_contrato(producto: str, ses: pd.DatetimeIndex) -> np.ndarray:
    """Posición de la primera sesión de cada mes en que el «contrato 1» ya es el siguiente (reglas de vencimiento de NYMEX)."""
    mes = ses.to_period("M")
    out = []
    for p in mes.unique():
        i = np.flatnonzero(mes == p)
        if producto == "PETROLEO":  # vence tres días hábiles antes del 25
            dia25 = pd.Timestamp(p.year, p.month, 25)
            antes = i[ses[i] < dia25]
            k = 3 if dia25 in ses else 4
            out += [antes[-k] + 1] if len(antes) >= k else []
        elif producto == "GAS":  # vence tres días hábiles antes de que empiece el mes de entrega
            out += [i[-3] + 1] if len(i) >= 3 else []
        else:  # el combustible de calefacción vence el último día hábil del mes
            out.append(i[-1] + 1)
    return np.array([k for k in out if 0 < k < len(ses)], dtype=int)


def futuro_continuo(producto: str, c1: pd.Series, c2: pd.Series) -> pd.Series:
    """Índice de tener siempre el contrato más cercano: el día del cambio compara con el segundo contrato de la víspera."""
    r = c1.pct_change().to_numpy(copy=True)
    segundo = c2.reindex(c1.index).to_numpy()
    k = cambios_de_contrato(producto, c1.index)
    r[k] = c1.to_numpy()[k] / segundo[k - 1] - 1
    return (1 + pd.Series(np.nan_to_num(r), index=c1.index)).cumprod()


def precios_viejos(carpeta: Path) -> dict[str, pd.Series]:
    from herramientas.labe1 import TESORO, bono_par, mercado_french
    p = {"BOLSA": mercado_french(carpeta, pd.Timestamp("1991-01-01"))}
    for a, (serie, signo) in DIVISAS.items():
        t = pd.read_csv(io.BytesIO(bajar(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={serie}", carpeta / f"{serie}.csv")))
        p[a] = pd.Series(pd.to_numeric(t.iloc[:, 1], errors="coerce").to_numpy() ** signo, index=pd.to_datetime(t.iloc[:, 0])).dropna()
    curva = pd.concat([pd.read_csv(io.BytesIO(bajar(TESORO.format(y=y), carpeta / f"tesoro_{y}.csv"))) for y in range(1991, 2016)])
    curva.index = pd.to_datetime(curva["Date"])
    for a, col, n in (("BONO2", "2 Yr", 2), ("BONO10", "10 Yr", 10)):
        p[a] = bono_par(curva[col].astype(float).sort_index().dropna() / 100, n)
    for a, (ruta, c1, c2) in ENERGIA.items():
        x, y = (leer_eia(bajar(EIA.format(ruta, c), carpeta / f"{c}.htm").decode("latin-1")) for c in (c1, c2))
        p[a] = futuro_continuo(a, x, y)
    return {a: s.loc[(s.index >= "1991-01-01") & (s.index <= CORTE)] for a, s in p.items()}


def precios_nuevos(carpeta: Path) -> dict[str, pd.Series]:
    destino = carpeta / "labcot1_etf.parquet"
    if not destino.exists():
        from alpaca.data.enums import Adjustment, DataFeed
        from alpaca.data.historical import StockHistoricalDataClient
        from alpaca.data.requests import StockBarsRequest
        from alpaca.data.timeframe import TimeFrame
        cli = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
        b = cli.get_stock_bars(StockBarsRequest(
            symbol_or_symbols=list(NUEVOS), timeframe=TimeFrame.Day, start=datetime(2015, 1, 1, tzinfo=UTC),
            end=datetime(2025, 1, 1, tzinfo=UTC), feed=DataFeed.SIP, adjustment=Adjustment.ALL)).df.reset_index()
        carpeta.mkdir(parents=True, exist_ok=True)
        b.to_parquet(destino, index=False)
    b = pd.read_parquet(destino)
    f = pd.to_datetime(b.timestamp, utc=True).dt.tz_convert("America/New_York").dt.normalize().dt.tz_localize(None)
    b = b.assign(f=f).loc[f < JUICIO[1]]
    return {str(a): g.set_index("f").close.sort_index().astype(float) for a, g in b.groupby("symbol")}


def informes(carpeta: Path) -> pd.DataFrame:
    codigos = sorted({c for m in (VIEJOS, NUEVOS) for x in m.values() for c in x})
    return cot.guardados(codigos, "1989-01-01", JUICIO[1], carpeta / "cot_clasico.csv")


# ---------------- cálculo ----------------

def rendimiento(precio: pd.Series, decision: pd.Series, cst: float) -> pd.Series:
    """Neto diario de un mercado. `decision` es el lado conocido antes de cada sesión: se cambia a su cierre y cuenta desde
    la siguiente. El tamaño se fija al cambiar de lado o cada lunes nuevo, con la σ conocida."""
    r = precio.pct_change().fillna(0)
    sigma = r.rolling(VENTANA, min_periods=VENTANA).std() * np.sqrt(252)
    tam = (VOLATILIDAD / sigma.where(sigma > 0)).clip(upper=1.0)
    semana = precio.index.to_period("W")
    nueva = np.r_[True, semana[1:] != semana[:-1]]
    d = decision.reindex(precio.index)
    cambia = nueva | (d.fillna(0) != d.fillna(0).shift()).to_numpy()
    w = (d.fillna(0) * tam.fillna(0)).where(cambia).ffill().fillna(0)
    return w.shift().fillna(0) * r - w.diff().abs().fillna(w.abs()) * cst / 2


def decisiones(precios: dict[str, pd.Series], neto: dict[str, pd.DataFrame], semanas: int, grupo: str = GRUPO,
               signo: int = 1) -> dict[str, pd.Series]:
    return {a: signo * cot.en_sesiones(cot.lado(cot.indice(neto[a][grupo], semanas)).where(
        cot.indice(neto[a][grupo], semanas).notna()), p.index) for a, p in precios.items()}


def solo_precio(precios: dict[str, pd.Series], neto: dict[str, pd.DataFrame], semanas: int) -> dict[str, pd.Series]:
    """El control: la misma regla con el precio del martes al revés (caro = vender), sin mirar el informe."""
    out = {}
    for a, p in precios.items():
        martes = p.reindex(p.index.union(neto[a].index)).ffill().reindex(neto[a].index)
        i = cot.indice(-martes, semanas)
        out[a] = cot.en_sesiones(cot.lado(i).where(i.notna()), p.index)
    return out


def cartera(precios: dict[str, pd.Series], dec: dict[str, pd.Series], costos: dict[str, float],
            tramo: tuple[str, str]) -> pd.DataFrame:
    """Neto diario por mercado. Un mercado cuenta desde su primera lectura."""
    d = pd.DataFrame({a: rendimiento(p, dec[a], costos[a]).where(dec[a].notna().cummax()) for a, p in precios.items()}).sort_index()
    return d.loc[(d.index >= tramo[0]) & (d.index < tramo[1])]


def sharpe(x: pd.Series) -> float:
    return float(x.mean() / x.std() * np.sqrt(252)) if len(x) > 20 and x.std() > 0 else float("nan")


def medir(x: pd.Series) -> dict:
    b = bootstrap(x.to_numpy(), semilla=SEMILLA)
    return {"pb_dia": round(1e4 * b["media"], 3), "sharpe": round(sharpe(x), 3), "p": b["p"], "dias": len(x),
            "anual_%": round(100 * 252 * b["media"], 2)}


def estudio(muestras: dict[str, tuple]) -> dict:
    """`muestras`: diseño y juicio → (precios, netos, costos, tramo)."""
    s: dict = {"variantes": {}, "control": {}, "grupos": {}, "mercados": {}}
    series: dict = {}
    for m, (p, n, c, t) in muestras.items():
        for w in SEMANAS:
            d = cartera(p, decisiones(p, n, w), c, t)
            x, y = d.mean(axis=1).dropna(), cartera(p, solo_precio(p, n, w), c, t).mean(axis=1).dropna()
            series[m, w] = x
            s["variantes"][f"{m} {w}"] = medir(x)
            f = x.index.intersection(y.index)
            s["control"][f"{m} {w}"] = medir(y) | {"diferencia": medir(x[f] / x[f].std() - y[f] / y[f].std())}
            s["mercados"][f"{m} {w}"] = {a: {"pb_dia": round(1e4 * float(d[a].mean()), 3), "sharpe": round(sharpe(d[a].dropna()), 2)} for a in d}
        for g, signo in (("especuladores", -1), ("pequeños", -1)):
            s["grupos"][f"{m} {g}"] = medir(cartera(p, decisiones(p, n, SEMANAS[0], g, signo), c, t).mean(axis=1).dropna())
        s["grupos"][f"{m} siempre comprado"] = medir(cartera(
            p, {a: pd.Series(1.0, index=q.index) for a, q in p.items()}, c, t).mean(axis=1).dropna())
    v = s["variantes"]
    firmes = holm({str(w): v[f"diseño {w}"]["p"] for w in SEMANAS})
    elegida = max(SEMANAS, key=lambda w: v[f"diseño {w}"]["sharpe"])
    d, j = v[f"diseño {elegida}"], v[f"juicio {elegida}"]
    h2 = s["control"][f"juicio {elegida}"]["diferencia"]
    return s | {"elegida": elegida, "pasa_diseno": bool(firmes[str(elegida)] and d["pb_dia"] > 0),
                "pasa_juicio": bool(j["pb_dia"] > 0 and j["p"] < 0.05),
                "pasa_h1": bool(firmes[str(elegida)] and d["pb_dia"] > 0 and j["pb_dia"] > 0 and j["p"] < 0.05),
                "pasa_h2": bool(h2["pb_dia"] > 0 and h2["p"] < 0.05)}


# ---------------- informe ----------------

def informe(s: dict) -> str:
    def fila(n: str, v: dict) -> str:
        return f"| {n} | {v['pb_dia']:+.2f} | {v['anual_%']:+.2f} | {v['sharpe']:+.2f} | {v['p']:.4f} | {v['dias']:,} |"

    def si(x: bool) -> str:
        return "PASA" if x else "no pasa"
    w = s["elegida"]
    cab = ["| regla | pb por día | % al año | Sharpe | p | sesiones |", "|---|---:|---:|---:|---:|---:|"]
    c = s["control"][f"juicio {w}"]
    L = ["# LAB-COT1 · resultados: el índice COT de los comerciales («smart money»)", "",
         ("Generado por `herramientas/labcot1.py` con el protocolo de `investigacion/LAB_COT1.md` (subido antes de la corrida). "
          "Diseño = 13 mercados, 1993–2015. Juicio = 21 ETF, 2016–2024. 2025+ sellado. Neto de costos; cada mercado apunta a 10 % "
          "de volatilidad y la cartera es su promedio."), "",
         f"## Veredicto: {'PASA' if s['pasa_h1'] else 'NO PASA'}", "",
         (f"- **H1** (índice de {w} semanas, el mejor de 1993–2015): diseño Sharpe {s['variantes'][f'diseño {w}']['sharpe']:+.2f}, "
          f"p {s['variantes'][f'diseño {w}']['p']:.4f} ({si(s['pasa_diseno'])} con Holm sobre 3); 2016–2024 Sharpe "
          f"{s['variantes'][f'juicio {w}']['sharpe']:+.2f}, p {s['variantes'][f'juicio {w}']['p']:.4f} ({si(s['pasa_juicio'])})."),
         (f"- **H2** (mejor que la misma regla solo con el precio, 2016–2024): el control da Sharpe {c['sharpe']:+.2f}; "
          f"diferencia con p {c['diferencia']['p']:.4f}. {si(s['pasa_h2'])}. Alpaca no da precios SIP antes de 2016 y el control "
          f"necesita {w} semanas de arranque: la comparación usa solo las {c['diferencia']['dias']:,} sesiones que tienen los dos."), "",
         "## Comerciales: comprar en 80 o más, vender en 20 o menos", "", *cab, *[fila(k, v) for k, v in s["variantes"].items()], "",
         "## La misma regla solo con el precio (control)", "", *cab, *[fila(k, v) for k, v in s["control"].items()], "",
         "## Otros grupos leídos al revés, 26 semanas (descriptivo)", "", *cab, *[fila(k, v) for k, v in s["grupos"].items()], "",
         f"## Por mercado, {w} semanas (descriptivo)", ""]
    for m in ("diseño", "juicio"):
        t = s["mercados"][f"{m} {w}"]
        L += [f"- {m}: " + " · ".join(f"{a} {v['sharpe']:+.2f}" for a, v in sorted(t.items(), key=lambda x: -x[1]["sharpe"])) + " (Sharpe)"]
    return "\n".join(L) + "\n"


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ruta = Path(carpeta)
    tabla = informes(ruta)
    muestras = {}
    for m, precios, codigos, t in (("diseño", precios_viejos(ruta), VIEJOS, DISENO), ("juicio", precios_nuevos(ruta), NUEVOS, JUICIO)):
        n = {a: cot.netos(tabla, c) for a, c in codigos.items()}
        for a in codigos:
            x, p = n[a].loc[n[a].index < t[1]], precios[a]
            huecos = x.index.to_series().diff().dt.days.loc[lambda s: s > 10]
            print(f"{m} {a}: {len(x)} informes {x.index[0]:%Y-%m-%d}–{x.index[-1]:%Y-%m-%d}, {len(huecos)} huecos (mayor "
                  f"{huecos.max() if len(huecos) else 0:.0f} días); {len(p)} precios {p.index[0]:%Y-%m-%d}–{p.index[-1]:%Y-%m-%d}", flush=True)
        muestras[m] = ({a: precios[a] for a in codigos}, n,
                       {a: costo(a) if m == "juicio" else COSTO_VIEJO for a in codigos}, t)
    if os.getenv("SONDEO"):
        print("Sondeo: solo datos, sin resultados.")
        return
    s = estudio(muestras)
    RESUMEN.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    RESULTADOS.write_text(informe(s), encoding="utf-8")
    print(informe(s))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
