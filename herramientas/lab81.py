"""LAB-81 · compras de directivos (formulario 4 de la SEC) como dato que no sale del precio. Protocolo en investigacion/LAB81.md.

Un directivo o consejero que compra acciones de su empresa en bolsa con su dinero suele saber algo (Lakonishok y Lee 2001;
Cohen, Malloy y Pomorski 2012). Se baja el conjunto trimestral de la SEC 2016–2024, se arma un evento por empresa y día de
presentación, y se mide si la acción le gana a SPY y a un control de otras acciones con compras, de la apertura de la
sesión siguiente a la presentación hasta 5 o 21 sesiones después. El plazo se elige con 2016–2021; 2022–2024 verifica una
vez; 2025+ sellado (no se baja).

Uso: uv run python -m herramientas.lab81 datos
"""

from __future__ import annotations

import io
import json
import os
import sys
import time
import zipfile
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import lab76

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB81_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "lab81_resumen.json"
URL = "https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/{t}_form345.zip"
AGENTE = "PROBABLE investigacion research@probable.invalid"  # la SEC pide identificarse; sin datos personales
TRIMESTRES = [f"{a}q{q}" for a in range(2016, 2025) for q in range(1, 5)]
MIN_VALOR = 25_000  # US$ comprados por empresa y día
MIN_PRECIO, MIN_DOLARES = 5.0, 2e6  # acción operable: precio y mediana de US$ negociados en 20 sesiones previas
COSTO = 0.003  # ida y vuelta conservadora para acciones fuera del universo medido (spread de empresas pequeñas)
PLAZOS = (5, 21)
CONTROLES, SEMILLA = 20, 20261222
ELEGIR = (date(2016, 1, 1), date(2021, 12, 31))
VERIFICAR = (date(2022, 1, 1), date(2024, 12, 31))


def _tabla(z: zipfile.ZipFile, nombre: str) -> pd.DataFrame:
    archivo = next(n for n in z.namelist() if n.upper().endswith(nombre))
    df = pd.read_csv(z.open(archivo), sep="\t", dtype=str, quoting=3, on_bad_lines="skip")
    df.columns = df.columns.str.upper()
    return df


def compras_trimestre(contenido: bytes) -> pd.DataFrame:
    """Compras en bolsa (código P) de directivos o consejeros en un formulario 4: una fila por presentación."""
    z = zipfile.ZipFile(io.BytesIO(contenido))
    sub = _tabla(z, "SUBMISSION.TSV")
    sub = sub.loc[sub.DOCUMENT_TYPE.str.strip() == "4", ["ACCESSION_NUMBER", "FILING_DATE", "ISSUERTRADINGSYMBOL"]]
    duenos = _tabla(z, "REPORTINGOWNER.TSV")
    rel = duenos.RPTOWNER_RELATIONSHIP.fillna("").str.upper()
    directivos = set(duenos.loc[rel.str.contains("DIRECTOR|OFFICER"), "ACCESSION_NUMBER"])
    tr = _tabla(z, "NONDERIV_TRANS.TSV")
    tr = tr.loc[(tr.TRANS_CODE.str.strip() == "P") & (tr.TRANS_ACQUIRED_DISP_CD.str.strip() == "A")]
    valor = pd.to_numeric(tr.TRANS_SHARES, errors="coerce") * pd.to_numeric(tr.TRANS_PRICEPERSHARE, errors="coerce")
    v = tr.assign(valor=valor).groupby("ACCESSION_NUMBER").valor.sum().rename("valor").reset_index()
    x = sub.merge(v, on="ACCESSION_NUMBER")
    x = x.loc[x.ACCESSION_NUMBER.isin(directivos)]
    return pd.DataFrame({"simbolo": x.ISSUERTRADINGSYMBOL.str.strip().str.upper(),
                         "presentado": pd.to_datetime(x.FILING_DATE, format="mixed", dayfirst=True).dt.date,
                         "valor": x.valor})


def compras(carpeta: Path) -> pd.DataFrame:
    destino = carpeta / "sec_compras_directivos_2016_2024.parquet"
    if destino.exists():
        return pd.read_parquet(destino)
    import requests

    partes = []
    for t in TRIMESTRES:
        r = requests.get(URL.format(t=t), headers={"User-Agent": AGENTE}, timeout=120)
        r.raise_for_status()
        partes.append(compras_trimestre(r.content))
        print(f"{t}: {len(partes[-1])} compras", flush=True)
        time.sleep(0.5)
    c = pd.concat(partes, ignore_index=True)
    c = c.loc[c.simbolo.str.fullmatch(r"[A-Z]{1,5}") & (c.presentado <= date(2024, 12, 31))]
    carpeta.mkdir(parents=True, exist_ok=True)
    c.to_parquet(destino, index=False)
    return c


def eventos(c: pd.DataFrame) -> pd.DataFrame:
    e = c.groupby(["simbolo", "presentado"], as_index=False).valor.sum()
    return e.loc[e.valor >= MIN_VALOR].reset_index(drop=True)


def precios(carpeta: Path, simbolos: list[str]) -> pd.DataFrame:
    destino = carpeta / "lab81_diarias_sip.parquet"
    if destino.exists():
        return pd.read_parquet(destino)
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame

    cli = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    partes = []
    todos = sorted({*simbolos, "SPY"})
    def bajar(lote: list[str]) -> pd.DataFrame:
        df = cli.get_stock_bars(StockBarsRequest(symbol_or_symbols=lote, timeframe=TimeFrame.Day,
                                                 start=datetime(2015, 10, 1, tzinfo=UTC),
                                                 end=datetime(2025, 1, 1, tzinfo=UTC), feed=DataFeed.SIP,
                                                 adjustment=Adjustment.ALL)).df.reset_index()
        return df[["symbol", "timestamp", "open", "close", "volume"]]

    for i in range(0, len(todos), 200):
        lote = todos[i:i + 200]
        try:
            partes.append(bajar(lote))
        except Exception:  # noqa: BLE001 — un símbolo raro no debe tumbar el lote: se reintenta de a 20
            for k in range(0, len(lote), 20):
                try:
                    partes.append(bajar(lote[k:k + 20]))
                except Exception as err:  # noqa: BLE001
                    print(f"sin precios para {lote[k:k + 20]}: {err}", flush=True)
    b = pd.concat(partes, ignore_index=True)
    b = b.loc[pd.to_datetime(b.timestamp, utc=True) < pd.Timestamp("2025-01-01", tz="UTC")]
    b.to_parquet(destino, index=False)
    print(f"{b.symbol.nunique()} acciones con precios de {len(todos)}", flush=True)
    return b


def matrices(b: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    fecha = pd.to_datetime(b.timestamp, utc=True).dt.tz_convert("America/New_York").dt.date
    b = b.assign(fecha=fecha)
    o = b.pivot_table(index="fecha", columns="symbol", values="open").sort_index()
    c = b.pivot_table(index="fecha", columns="symbol", values="close").sort_index()
    v = b.pivot_table(index="fecha", columns="symbol", values="volume").sort_index()
    return o, c, v


def medir_eventos(e: pd.DataFrame, o: pd.DataFrame, c: pd.DataFrame, v: pd.DataFrame, plazo: int) -> pd.DataFrame:
    """Rendimiento de apertura del día siguiente a la presentación a cierre plazo−1 sesiones después, menos SPY y menos
    el promedio de hasta CONTROLES otras acciones con compras en algún momento, en la misma ventana. Filtros con datos
    anteriores a la entrada."""
    fechas = np.array(c.index)
    dolares = (c * v).rolling(20, min_periods=15).median().shift(1)
    con_eventos = sorted(set(e.simbolo) & set(c.columns) - {"SPY"})
    rng = np.random.default_rng(SEMILLA + plazo)
    filas = []
    for f in e.itertuples():
        if f.simbolo not in c.columns:
            continue
        i = int(np.searchsorted(fechas, f.presentado, side="right"))  # primera sesión después de presentar
        j = i + plazo - 1
        if j >= len(fechas):
            continue
        d0, d1 = fechas[i], fechas[j]
        p0, p1 = o.at[d0, f.simbolo], c.at[d1, f.simbolo]
        if not (np.isfinite(p0) and np.isfinite(p1)) or p0 < MIN_PRECIO or not dolares.at[d0, f.simbolo] >= MIN_DOLARES:
            continue
        r = p1 / p0 - 1
        spy = c.at[d1, "SPY"] / o.at[d0, "SPY"] - 1
        otros = [s for s in rng.choice(con_eventos, size=min(len(con_eventos), 3 * CONTROLES), replace=False)
                 if s != f.simbolo and np.isfinite(o.at[d0, s]) and np.isfinite(c.at[d1, s]) and o.at[d0, s] >= MIN_PRECIO
                 and dolares.at[d0, s] >= MIN_DOLARES][:CONTROLES]
        control = float(np.mean([c.at[d1, s] / o.at[d0, s] - 1 for s in otros])) if otros else np.nan
        filas.append({"simbolo": f.simbolo, "entrada": d0, "r": r, "spy": spy, "control": control,
                      "neto_spy": r - spy - COSTO, "neto_control": r - control - COSTO})
    return pd.DataFrame(filas)


def resumen(t: pd.DataFrame, tramo: tuple[date, date]) -> dict:
    x = t.loc[(t.entrada >= tramo[0]) & (t.entrada <= tramo[1])].dropna(subset=["control"])
    if x.empty:
        return {"eventos": 0}
    f = list(x.entrada)
    return {"eventos": len(x), "empresas": int(x.simbolo.nunique()),
            "neto_spy_%": 100 * float(x.neto_spy.mean()), "neto_control_%": 100 * float(x.neto_control.mean()),
            "acierto_spy_%": 100 * float((x.r > x.spy).mean()), "acierto_control_%": 100 * float((x.r > x.control).mean()),
            "p_spy": lab76.permutacion(f, x.neto_spy.to_numpy()),
            "p_control": lab76.permutacion(f, x.neto_control.to_numpy())}


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    d = Path(carpeta)
    e = eventos(compras(d))
    print(f"{len(e)} eventos (empresa × día) con ≥ US${MIN_VALOR:,} comprados por directivos", flush=True)
    o, c, v = matrices(precios(d, sorted(e.simbolo.unique())))
    tablas = {p: medir_eventos(e, o, c, v, p) for p in PLAZOS}
    elegir = {p: resumen(t, ELEGIR) for p, t in tablas.items()}
    for p, r in elegir.items():
        print(f"plazo {p}: {r}", flush=True)
    plazo = max(elegir, key=lambda p: elegir[p].get("neto_control_%", -1e9))
    ver = resumen(tablas[plazo], VERIFICAR)
    h1 = ver["eventos"] > 0 and ver["neto_spy_%"] > 0 and ver["p_spy"] < 0.05
    h2 = ver["eventos"] > 0 and ver["neto_control_%"] > 0 and ver["p_control"] < 0.05
    anual = {y: resumen(tablas[plazo], (date(y, 1, 1), date(y, 12, 31))) for y in range(2016, 2025)}
    out = {"eventos_totales": len(e), "con_precio": len(tablas[plazo]), "plazo": plazo, "elegir": elegir,
           "verificar": ver, "por_anio": anual, "pasa": bool(h1 and h2), "h1": bool(h1), "h2": bool(h2)}
    RESUMEN.parent.mkdir(parents=True, exist_ok=True)
    RESUMEN.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    L = ["# LAB-81 · resultados (compras de directivos, formulario 4 de la SEC)", "",
         (f"{len(e)} eventos empresa × día con ≥ US${MIN_VALOR:,} comprados por directivos o consejeros (2016–2024); "
         f"{len(tablas[plazo])} con precios y operables (precio ≥ US${MIN_PRECIO:.0f}, ≥ US$2 M diarios). Costo "
         f"{100 * COSTO:.1f} % ida y vuelta."), "",
         "| plazo (sesiones) | eventos 2016–21 | neto vs SPY % | neto vs control % | le gana a SPY % | le gana al control % |",
         "|---|---|---|---|---|---|"]
    for p, r in elegir.items():
        L.append(f"| {p} | {r['eventos']} | {r['neto_spy_%']:+.2f} | {r['neto_control_%']:+.2f} | {r['acierto_spy_%']:.1f} | "
                 f"{r['acierto_control_%']:.1f} |")
    L += ["", (f"Elegido con 2016–21: {plazo} sesiones. **Verificación 2022–24 (una vez):** {ver['eventos']} eventos, neto "
               f"{ver['neto_spy_%']:+.2f} % vs SPY (p {ver['p_spy']:.3f}) y {ver['neto_control_%']:+.2f} % vs control "
               f"(p {ver['p_control']:.3f}); le gana al control el {ver['acierto_control_%']:.1f} %. H1: "
               f"**{'PASA' if h1 else 'NO PASA'}**. H2: **{'PASA' if h2 else 'NO PASA'}**."), "",
          "| año | eventos | neto vs SPY % | neto vs control % | le gana al control % |", "|---|---|---|---|---|"]
    for y, r in anual.items():
        if r["eventos"]:
            L.append(f"| {y} | {r['eventos']} | {r['neto_spy_%']:+.2f} | {r['neto_control_%']:+.2f} | "
                     f"{r['acierto_control_%']:.1f} |")
    RESULTADOS.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L), flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
