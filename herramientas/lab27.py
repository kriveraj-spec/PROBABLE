"""LAB-27: deriva tras la reacción al reporte de resultados (protocolo en investigacion/LAB27.md).
Uso: uv run python -m herramientas.lab27"""

from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

from herramientas import activos
from herramientas.lab4 import RAIZ
from herramientas.lab24 import _edgar

# CIK propuestos; cada uno se verifica contra los tickers que EDGAR asocia a ese CIK y se descarta si no coincide.
CIK = {"AAPL": 320193, "MSFT": 789019, "AMZN": 1018724, "GOOGL": 1652044, "META": 1326801, "JNJ": 200406, "XOM": 34088,
       "JPM": 19617, "WFC": 72971, "PG": 80424, "CVX": 93410, "VZ": 732712, "PFE": 78003, "KO": 21344, "HD": 354950,
       "MRK": 310158, "PEP": 77476, "INTC": 50863, "CSCO": 858877, "DIS": 1744489, "BAC": 70858, "ORCL": 1341439,
       "CMCSA": 1166691, "V": 1403161, "MA": 1141391, "UNH": 731766, "WMT": 104169, "C": 831001, "IBM": 51143,
       "MO": 764180, "AMGN": 318154, "MCD": 63908, "MMM": 66740, "GILD": 882095, "BMY": 14272, "ABBV": 1551152,
       "QCOM": 804328, "SLB": 87347, "UPS": 1090727, "NKE": 320187, "CVS": 64803, "LLY": 59478, "MDT": 1613103,
       "HON": 773840, "BA": 12927, "COST": 909832, "TXN": 97476, "USB": 36104, "NVDA": 1045810, "T": 732717,
       "ADBE": 796343, "CRM": 1108524, "NFLX": 1065280, "TMO": 97745, "ABT": 1800, "LOW": 60667, "SBUX": 829224,
       "GS": 886982, "CAT": 18230, "DE": 315189}
UMBRAL, DIAS, COSTO = 0.03, 20, 0.0004
PRUEBA, FIN = "2022-01-01", "2024-12-31"
REPLICAS, SEMILLA = 4000, 20261209
CACHE = RAIZ / "datos" / "reportes_lab27.json"


def reportes() -> dict[str, list[str]]:
    """Fechas de 8-K ítem 2.02 por ticker verificado (las anteriores a 2016 y posteriores a 2024 no se usan aquí)."""
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    for t, cik in CIK.items():
        if t in cache:
            continue
        d = _edgar(f"https://data.sec.gov/submissions/CIK{cik:010d}.json")
        if t not in d.get("tickers", []):
            cache[t] = None  # CIK no verificado: se descarta
            continue
        bloques = [d["filings"]["recent"]] + [_edgar(f"https://data.sec.gov/submissions/{f['name']}") for f in d["filings"].get("files", [])]
        cache[t] = sorted({f for b in bloques for f, fm, it in zip(b["filingDate"], b["form"], b["items"])
                           if fm.startswith("8-K") and "2.02" in it})
        CACHE.parent.mkdir(exist_ok=True)
        CACHE.write_text(json.dumps(cache, indent=1), encoding="utf-8")
    return {t: v for t, v in cache.items() if v}


def eventos(ticker: str, fechas: list[str], c: pd.Series, spy: pd.Series) -> pd.DataFrame:
    """Un evento por 8-K: EAR (de t0−1 a t0+1 en exceso de SPY) y CAR en exceso de los 20 días siguientes."""
    d = pd.concat({"a": c, "m": spy}, axis=1, join="inner").dropna()
    idx, filas = d.index, []
    for f in fechas:
        i = idx.searchsorted(pd.Timestamp(f))
        if i < 1 or i + 1 + DIAS >= len(idx) or idx[i] - pd.Timestamp(f) > pd.Timedelta(days=4):
            continue
        a, m = d["a"].to_numpy(), d["m"].to_numpy()
        ear = (a[i + 1] / a[i - 1] - 1) - (m[i + 1] / m[i - 1] - 1)
        exc = (a[i + 2:i + 2 + DIAS] / a[i + 1] - 1) - (m[i + 2:i + 2 + DIAS] / m[i + 1] - 1)  # CAR acumulado día 1..20
        filas.append({"ticker": ticker, "fecha": idx[i + 1], "ear": ear, "car": exc[-1], **{f"d{k + 1}": exc[k] for k in range(DIAS)}})
    return pd.DataFrame(filas)


def senalar(e: pd.DataFrame) -> pd.DataFrame:
    s = np.where(e["ear"] > UMBRAL, 1, np.where(e["ear"] < -UMBRAL, -1, 0))
    e = e.assign(senal=s)
    e = e.loc[e.senal != 0]
    return e.assign(neto=e.senal * e.car - COSTO)


def prueba(e: pd.DataFrame) -> dict:
    g = e.assign(q=pd.PeriodIndex(e["fecha"], freq="Q").astype(str)).groupby("q")["neto"].agg(["sum", "count"])
    rng = np.random.default_rng(SEMILLA)
    idx = rng.integers(0, len(g), (REPLICAS, len(g)))
    bs = g["sum"].to_numpy()[idx].sum(1) / g["count"].to_numpy()[idx].sum(1)
    return {"media": float(e["neto"].mean()), "ic95": np.quantile(bs, [0.025, 0.975]).tolist(), "p": float(np.mean(bs <= 0)),
            "eventos": len(e), "trimestres": len(g)}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    rep = reportes()
    spy = activos.cierres("SPY") if (activos.DIR / "spy.parquet").exists() else None
    if spy is None:
        activos.DIR.mkdir(parents=True, exist_ok=True)
        activos.descargar("SPY").to_frame("cierre").to_parquet(activos.DIR / "spy.parquet")
        spy = activos.cierres("SPY")
    todos = []
    for t, fechas in rep.items():
        try:
            c = activos.cierres(t)
        except Exception as exc:  # noqa: BLE001
            print(f"{t}: sin precios ({exc})")
            continue
        todos.append(eventos(t, [f for f in fechas if "2016-01-01" <= f <= FIN], c, spy))
    e = senalar(pd.concat(todos, ignore_index=True))
    pr, dev = e.loc[(e.fecha >= PRUEBA) & (e.fecha <= FIN)], e.loc[e.fecha < PRUEBA]
    h1 = prueba(pr)
    pasa = h1["p"] < 0.05 and h1["media"] > 0

    def fila(nombre, x):
        return (f"| {nombre} | {len(x)} | {int((x.senal > 0).sum())} / {int((x.senal < 0).sum())} | {100 * x.neto.mean():+.2f} % | "
                f"{100 * x.loc[x.senal > 0, 'car'].mean():+.2f} % | {100 * x.loc[x.senal < 0, 'car'].mean():+.2f} % | "
                f"{100 * (x.neto > 0).mean():.1f} % |")
    curva = [f"{100 * (pr.senal * pr[f'd{k}']).mean():+.2f}" for k in (1, 5, 10, 15, 20)]
    texto = ["# LAB-27 · resultados", "", "Generado por `herramientas/lab27.py` con el protocolo de la etiqueta `LAB-27`.", "",
             f"Empresas con CIK verificado: {len(rep)} de {len(CIK)}.", "",
             "| periodo | eventos con señal | compra / venta | CAR neto firmado medio | CAR tras subidas | CAR tras caídas | aciertos |",
             "|---|---:|---|---:|---:|---:|---:|", fila("2016–2021", dev), fila("2022–2024", pr), "",
             f"CAR firmado medio en 2022–2024 a 1, 5, 10, 15 y 20 días: {', '.join(curva)} %.", "",
             (f"- **H1 (2022–2024):** media {100 * h1['media']:+.2f} %, IC 95 % {100 * h1['ic95'][0]:+.2f} a {100 * h1['ic95'][1]:+.2f} %, "
              f"p = {h1['p']:.4f} con {h1['eventos']} eventos en {h1['trimestres']} trimestres → **{'pasa' if pasa else 'no pasa'}**."),
             f"- **Adopción:** {'sí' if pasa else 'no'}.", ""]
    (RAIZ / "investigacion" / "LAB27_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
