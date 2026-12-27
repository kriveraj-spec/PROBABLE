"""LAB-T4 · ¿conviene copiar a los grandes? Fondos famosos (13F), activistas (13D) y congresistas.
Protocolo en investigacion/LAB_T4.md. Todo se mide desde la primera apertura DESPUÉS de que el dato se hizo público.

Cuatro carteras fijas, sin elegir plazo ni persona: cada compra copiada se mantiene 63 sesiones, todas con el mismo peso,
y se compara cada día con SPY y con acciones al azar igual de negociadas. 2016–2024; 2025+ sellado (no se baja).

Uso: uv run --with pypdf python -m herramientas.labt4 datos
Con SONDEO=1 solo cuenta lo que lee de cada fuente (sin precios ni rendimientos) para arreglar la lectura antes de probar.
"""

from __future__ import annotations

import json
import os
import sys
from collections import Counter
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import fuentes_publicas as fp
from probable import movimientos as mv

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_T4_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labt4_resumen.json"
INICIO, CORTE, FIN = date(2016, 1, 1), date(2022, 1, 1), date(2024, 12, 31)
PLAZO, COSTO = 63, 0.003  # sesiones que se mantiene cada compra; ida y vuelta conservadora (la de LAB-81)
MIN_PRECIO, MIN_DOLARES = 5.0, 2e6
AZAR, SEMILLA, SORTEOS, BLOQUE = 20, 20261227, 10_000, 21
NOMBRES = {"13f_nuevas": "Compras nuevas de 20 inversores famosos (13F)",
           "13f_top5": "Las 5 mayores posiciones de cada uno (13F)",
           "13d": "Entradas de activistas con más de 5 % (13D)",
           "camara": "Compras de congresistas (Cámara de Representantes)"}
FONDOS_QUE_COPIAN = {"GURU": "copia a fondos (13F)", "GVIP": "favoritas de los fondos (13F)", "ALFA": "copia a fondos (13F)",
                     "KNOW": "sigue a directivos", "NANC": "copia a congresistas demócratas",
                     "GOP": "copia a congresistas republicanos", "SJIM": "apuesta contra Jim Cramer"}


# ---------------- fuentes ----------------

def presentaciones() -> tuple[list[dict], list[dict]]:
    """13F-HR y 13D originales de las listas, de los índices trimestrales de EDGAR."""
    trimestres = [(2015, 4), *((a, q) for a in range(2016, 2025) for q in range(1, 5))]
    trece_f, trece_d = [], {}
    for forma, nombre, _cik, dia, archivo in (x for f in fp.en_paralelo(lambda t: fp.indice_trimestral(*t), trimestres, 4)
                                              for x in f):
        if dia > FIN:
            continue
        if forma == "13F-HR" and (quien := mv.persona(nombre, mv.FONDOS)):
            trece_f.append({"quien": quien, "publicado": dia, "archivo": archivo})
        elif forma in mv.FORMAS_13D and dia >= INICIO and (quien := mv.persona(nombre, mv.ACTIVISTAS)):
            trece_d.setdefault(archivo.rsplit("/", 1)[1], {"quien": quien, "publicado": dia, "archivo": archivo})
    return trece_f, list(trece_d.values())


def eventos_13f(lista: list[dict]) -> tuple[list[dict], set[tuple[str, date]]]:
    """Compras nuevas (≥ 1 % de la cartera y ausentes en la foto del trimestre anterior) y las 5 mayores de cada foto."""
    fotos: dict[tuple[str, date], dict] = {}
    for d, t in zip(lista, fp.en_paralelo(lambda d: fp.texto(fp.EDGAR + d["archivo"]), lista), strict=True):
        periodo, cartera = mv.cartera_13f(t)
        if periodo and cartera and (d["publicado"] - periodo).days <= 100:
            k = (d["quien"], periodo)
            if k not in fotos or d["publicado"] < fotos[k]["publicado"]:
                fotos[k] = {"publicado": d["publicado"], "cartera": cartera}
    out, vistos = [], set()
    for (quien, periodo), f in sorted(fotos.items()):
        vistos |= {(c, f["publicado"]) for c, x in f["cartera"].items() if x["peso"] >= 0.001}
        if f["publicado"] < INICIO:
            continue
        base = {"quien": quien, "publicado": f["publicado"]}
        mayores = sorted(f["cartera"].items(), key=lambda x: -x[1]["valor"])[:5]
        out += [base | {"fuente": "13f_top5", "cusip": c} for c, _ in mayores]
        previa = next((fotos[k] for k in fotos if k[0] == quien and 80 <= (periodo - k[1]).days <= 100), None)
        if previa:
            out += [base | {"fuente": "13f_nuevas", "cusip": x["cusip"]}
                    for x in mv.cambios_13f(previa["cartera"], f["cartera"]) if x["que"] == "compra nueva"]
    print(f"13F: {len(lista)} presentaciones, {len(fotos)} fotos leídas, de {len({k[0] for k in fotos})} inversores: "
          f"{dict(Counter(k[0] for k in fotos))}", flush=True)
    return out, vistos


def eventos_13d(lista: list[dict]) -> list[dict]:
    textos = fp.en_paralelo(lambda d: fp.texto(fp.EDGAR + d["archivo"], 400_000), lista)
    cusips = [mv.cusip_13d(t) for t in textos]
    if os.environ.get("SONDEO"):
        for d, t in [(d, t) for d, t, c in zip(lista, textos, cusips, strict=True) if not c][:3]:
            print(f"--- sin CUSIP: {d['archivo']} ({len(t)} letras)\n{t[2000:4500]!r}", flush=True)
    out = [{"fuente": "13d", "quien": d["quien"], "publicado": d["publicado"], "cusip": c}
           for d, c in zip(lista, cusips, strict=True) if c]
    print(f"13D: {len(lista)} presentaciones, {len(out)} con CUSIP: {dict(Counter(d['quien'] for d in lista))}", flush=True)
    return out


def eventos_camara() -> list[dict]:
    lista = [d | {"anio": a} for a in range(2016, 2025) for d in fp.camara(a) if INICIO <= d["publicado"] <= FIN]
    electronicas = [d for d in lista if d["doc"].startswith("2")]  # las demás son papel escaneado
    if os.environ.get("SONDEO"):
        electronicas = electronicas[::12]
    textos = fp.en_paralelo(lambda d: fp.texto_pdf(fp.url_camara(d)), electronicas)
    out, sin_leer, leidas, perdidas = [], [], 0, 0
    for d, t in zip(electronicas, textos, strict=True):
        ops = mv.operaciones_camara(t)
        perdidas += (n := mv.sin_leer_camara(t))
        leidas += len(ops)
        if n:
            sin_leer.append((d["doc"], t))
        out += [{"fuente": "camara", "quien": d["quien"], "publicado": d["publicado"], "operado": x["operado"],
                 "simbolo": x["simbolo"]} for x in ops if x["que"] == "compra"]
    print(f"Cámara: {len(lista)} declaraciones, {len(electronicas)} electrónicas ({sum(not t for t in textos)} sin "
          f"texto), {leidas} operaciones con acciones leídas y {perdidas} no, {len(out)} compras de {len({x['quien'] for x in out})} personas", flush=True)
    if os.environ.get("SONDEO"):
        for doc, t in [(d["doc"], t) for d, t in zip(electronicas, textos, strict=True)][:0] + sin_leer[:3]:
            print(f"--- {doc}\n{t[:1800]!r}", flush=True)
    return out


def con_simbolo(ev: list[dict], cod: fp.Codigos) -> pd.DataFrame:
    filas = []
    for e in ev:
        c = e.get("cusip") or cod.cusip(e["simbolo"], e.get("operado") or e["publicado"])
        s = cod.simbolo(c) if c else None
        filas.append(e | {"simbolo": fp.en_alpaca(s) if s else None})
    t = pd.DataFrame(filas)
    for f, x in t.groupby("fuente"):
        print(f"{f}: {len(x)} eventos, {x.simbolo.notna().mean():.0%} con símbolo", flush=True)
    return t.dropna(subset=["simbolo"])[["fuente", "quien", "publicado", "simbolo"]].drop_duplicates().reset_index(drop=True)


# ---------------- carteras ----------------

def entradas(ev: pd.DataFrame, o: pd.DataFrame, dolares: pd.DataFrame) -> pd.DataFrame:
    """Sesión de entrada (la primera posterior a publicarse) y filtro de operable con datos anteriores a ella."""
    fechas = np.array(o.index)
    i = np.searchsorted(fechas, np.array(ev.publicado), side="right")
    ev = ev.assign(i=i).loc[(i < len(fechas)) & ev.simbolo.isin(o.columns)].sort_values("i", kind="stable")
    col = o.columns.get_indexer(ev.simbolo)
    p, d = o.to_numpy()[ev.i, col], dolares.to_numpy()[ev.i, col]
    return ev.assign(col=col).loc[(p >= MIN_PRECIO) & (d >= MIN_DOLARES)].reset_index(drop=True)


def cartera(i: np.ndarray, col: np.ndarray, dia: np.ndarray, total: np.ndarray, plazo: int = PLAZO) -> tuple[np.ndarray, ...]:
    """Rendimiento diario neto y número de posiciones. `dia` = apertura→cierre (día de entrada); `total` = cierre→cierre.
    Mismo peso por acción distinta. Sin precio, la posición sale. Paga medio costo por cada punto de cartera que se mueve."""
    n, m = total.shape
    activa, nueva = np.zeros((n, m), bool), np.zeros((n, m), bool)
    for a, b in zip(i, col, strict=True):
        nueva[a, b] |= not activa[a, b]
        activa[a:a + plazo, b] = True
    r = np.where(nueva, dia, total)
    activa &= np.isfinite(r)
    k = activa.sum(axis=1)
    w = activa / np.maximum(k, 1)[:, None]
    giro = np.abs(np.diff(np.vstack([np.zeros(m), w]), axis=0)).sum(axis=1)
    return (w * np.where(activa, r, 0.0)).sum(axis=1) - giro * COSTO / 2, k


def al_azar(e: pd.DataFrame, dolares: np.ndarray, precio: np.ndarray, conocido: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Otra acción por cada evento: de las ya conocidas ese día por cualquiera de las fuentes, operable y del mismo quintil
    de dólares negociados."""
    out = np.empty(len(e), int)
    for n, (i, c) in enumerate(zip(e.i, e.col, strict=True)):
        d = dolares[i]
        sirve = np.flatnonzero((conocido <= i) & (precio[i] >= MIN_PRECIO) & (d >= MIN_DOLARES))
        cortes = np.quantile(d[sirve], [0.2, 0.4, 0.6, 0.8])
        q = np.searchsorted(cortes, d[sirve])
        iguales = sirve[(q == np.searchsorted(cortes, d[c])) & (sirve != c)]
        out[n] = rng.choice(iguales if len(iguales) else sirve)
    return out


def p_bloques(x: np.ndarray) -> float:
    """p de cola derecha de la media diaria, remuestreando bloques circulares de 21 sesiones centrados en cero."""
    x = np.asarray(x, float)
    n = len(x)
    k = int(np.ceil(n / BLOQUE))
    suma = np.concatenate([[0.0], np.cumsum(np.concatenate([x, x[:BLOQUE]]) - x.mean())])
    inicios = np.random.default_rng(SEMILLA).integers(0, n, size=(SORTEOS, k))
    medias = (suma[inicios + BLOQUE] - suma[inicios]).sum(axis=1) / (k * BLOQUE)
    return float((np.sum(medias >= x.mean()) + 1) / (SORTEOS + 1))


def holm(p: dict[str, float]) -> dict[str, float]:
    out, peor = {}, 0.0
    for n, (k, v) in enumerate(sorted(p.items(), key=lambda x: x[1])):
        peor = max(peor, min(1.0, v * (len(p) - n)))
        out[k] = peor
    return out


def anual(x: np.ndarray) -> float:
    return 100 * 252 * float(np.mean(x))


def mil_dolares(x: np.ndarray) -> float:
    return 1000 * float(np.prod(1 + x))


# ---------------- precios ----------------

def precios(carpeta: Path, simbolos: list[str]) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    import time

    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame

    from herramientas import lab81

    cli = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    partes = []

    def pedir(lote: list[str]) -> None:
        try:
            df = cli.get_stock_bars(StockBarsRequest(symbol_or_symbols=lote, timeframe=TimeFrame.Day,
                                                     start=datetime(2015, 11, 1, tzinfo=UTC), end=datetime(2025, 1, 1, tzinfo=UTC),
                                                     feed=DataFeed.SIP, adjustment=Adjustment.ALL)).df
            if len(df):
                partes.append(df.reset_index()[["symbol", "timestamp", "open", "close", "volume"]])
        except Exception as err:  # noqa: BLE001 — un símbolo raro no debe tumbar el lote: se parte en dos
            if len(lote) > 1:
                pedir(lote[:len(lote) // 2])
                pedir(lote[len(lote) // 2:])
            else:
                print(f"sin precios para {lote}: {type(err).__name__}", flush=True)
        time.sleep(float(os.environ.get("PAUSA_ALPACA", "0.75")))

    todos = sorted({*simbolos, "SPY", *FONDOS_QUE_COPIAN})
    for i in range(0, len(todos), 100):
        pedir(todos[i:i + 100])
    b = pd.concat(partes, ignore_index=True)
    b = b.loc[pd.to_datetime(b.timestamp, utc=True) < pd.Timestamp("2025-01-01", tz="UTC")]
    print(f"{b.symbol.nunique()} símbolos con precios de {len(todos)}", flush=True)
    return lab81.matrices(b)


# ---------------- estudio ----------------

def estudiar(ev: pd.DataFrame, vistos: pd.DataFrame, o: pd.DataFrame, c: pd.DataFrame, v: pd.DataFrame) -> dict:
    """`vistos`: símbolo y fecha en que alguna fuente lo mostró por primera vez (bolsa de donde sale el azar)."""
    dolares = (c * v).rolling(20, min_periods=15).median().shift(1)
    fechas = np.array(c.index)
    desde = int(np.searchsorted(fechas, INICIO))
    total = c.ffill(limit=3).pct_change(fill_method=None).to_numpy()
    dia = (c / o - 1).to_numpy()
    jspy = c.columns.get_loc("SPY")
    spy = total[:, jspy]
    desde = max(desde, int(np.argmax(np.isfinite(spy))))  # Alpaca empieza el 4-ene-2016: ese día no hay cierre anterior
    if not np.isfinite(spy[desde:]).all():
        raise ValueError("SPY tiene huecos: la comparación no vale")
    primera = vistos.groupby("simbolo").publicado.min().reindex(c.columns)
    conocido = np.array([np.searchsorted(fechas, x, side="right") if isinstance(x, date) else len(fechas) for x in primera])
    dol, pre = dolares.to_numpy(), o.to_numpy()
    e = entradas(ev, o, dolares)
    antes = np.array([f < CORTE for f in fechas[desde:]])
    out = {"sesiones": len(fechas) - desde, "spy_mil": mil_dolares(spy[desde:]), "carteras": {}}
    for fuente in NOMBRES:
        x = e.loc[e.fuente == fuente].drop_duplicates(["i", "col"])
        r, k = cartera(x.i.to_numpy(), x.col.to_numpy(), dia, total)
        r = np.where(k > 0, r, spy)  # sin nada que copiar, el dinero sigue en SPY
        rng = np.random.default_rng(SEMILLA)
        azar = []
        for _ in range(AZAR):
            ra, ka = cartera(x.i.to_numpy(), al_azar(x, dol, pre, conocido, rng), dia, total)
            azar.append(np.where(ka > 0, ra, spy))
        azar = np.mean(azar, axis=0)
        r, ds, da = r[desde:], (r - spy)[desde:], (r - azar)[desde:]
        beta = float(np.cov(r, spy[desde:])[0, 1] / np.var(spy[desde:], ddof=1))
        out["carteras"][fuente] = {
            "eventos": len(x), "acciones": int(x.simbolo.nunique()), "posiciones_mediana": float(np.median(k[desde:])),
            "mil": mil_dolares(r), "vs_spy": anual(ds), "vs_spy_16_21": anual(ds[antes]), "vs_spy_22_24": anual(ds[~antes]),
            "vs_azar": anual(da), "p_spy": p_bloques(ds), "p_azar": p_bloques(da), "beta": beta,
            "caida": 100 * float((np.cumprod(1 + r) / np.maximum.accumulate(np.cumprod(1 + r)) - 1).min()),
            "minimo_detectable": 100 * 252 * 2.5 * float(np.std(ds) / np.sqrt(len(ds)))}
    h = holm({f: x["p_spy"] for f, x in out["carteras"].items()})
    for f, x in out["carteras"].items():
        x["p_holm"] = h[f]
        x["pasa"] = bool(h[f] < 0.05 and x["p_azar"] < 0.05 and x["vs_azar"] > 0 and x["vs_spy_16_21"] > 0 and x["vs_spy_22_24"] > 0)
    # Descriptivo: cada compra por separado, de la apertura de entrada al cierre 63 sesiones después, contra SPY.
    cc, oo = c.ffill().to_numpy(), pre
    e = e.loc[e.i + PLAZO - 1 < len(fechas)]
    j = e.i.to_numpy() + PLAZO - 1
    e = e.assign(neto=cc[j, e.col] / oo[e.i, e.col] - cc[j, jspy] / oo[e.i, jspy] - COSTO)
    out["personas"] = [{"fuente": f, "quien": q, "compras": len(x), "neto_%": 100 * float(x.neto.mean()),
                        "acierto_%": 100 * float((x.neto > 0).mean())}
                       for (f, q), x in e.loc[e.fuente != "13f_top5"].groupby(["fuente", "quien"]) if len(x) >= 15]
    out["por_compra"] = {f: {"compras": len(x), "neto_%": 100 * float(x.neto.mean()), "mediana_%": 100 * float(x.neto.median()),
                             "acierto_%": 100 * float((x.neto > 0).mean())} for f, x in e.groupby("fuente")}
    out["fondos"] = {}
    for s, que in FONDOS_QUE_COPIAN.items():
        if s in c.columns and (y := c[s].dropna()).size > 200:
            huecos = np.flatnonzero(np.diff(pd.to_datetime(y.index)).astype("timedelta64[D]").astype(int) > 15)
            y = y.iloc[:huecos[0] + 1] if len(huecos) else y  # tras cerrar un fondo, su símbolo puede pasar a otro
            z = c["SPY"].reindex(y.index)
            out["fondos"][s] = {"que": que, "desde": str(y.index[0]), "hasta": str(y.index[-1]),
                                "mil": 1000 * float(y.iloc[-1] / y.iloc[0]), "spy_mil": 1000 * float(z.iloc[-1] / z.iloc[0])}
    return out


def redactar(r: dict) -> str:
    L = ["# LAB-T4 · resultados: ¿conviene copiar a los grandes?", "",
         ("Generado por `herramientas/labt4.py` con el protocolo de `investigacion/LAB_T4.md`. Cada compra se copia en la primera "
          f"apertura después de publicarse y se mantiene {PLAZO} sesiones (3 meses). 2016–2024, costo {100 * COSTO:.1f} % ida y vuelta."), "",
         "## Las cuatro carteras", "",
         ("| qué se copia | compras | US$1.000 terminan en | contra SPY (%/año) | 2016–21 | 2022–24 | contra azar (%/año) | p SPY (Holm) | "
          "p azar | peor caída | ¿pasa? |"), "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for f, x in r["carteras"].items():
        L.append(f"| {NOMBRES[f]} | {x['eventos']} | {x['mil']:,.0f} | {x['vs_spy']:+.1f} | {x['vs_spy_16_21']:+.1f} | "
                 f"{x['vs_spy_22_24']:+.1f} | {x['vs_azar']:+.1f} | {x['p_holm']:.3f} | {x['p_azar']:.3f} | {x['caida']:.0f} % | "
                 f"{'**sí**' if x['pasa'] else 'no'} |")
    L += [f"| SPY, sin copiar a nadie | | {r['spy_mil']:,.0f} | | | | | | | | |", "",
          "Beta y ventaja anual mínima que la prueba podía detectar con 80 % de potencia (una prueba): "
          + "; ".join(f"{NOMBRES[f].split(' (')[0].lower()} {x['beta']:.2f} y {x['minimo_detectable']:.1f} %" for f, x in r["carteras"].items()) + ".",
          "", "## Compra por compra (descriptivo)", "", "| qué se copia | compras | media contra SPY % | mediana % | le ganan a SPY % |",
          "|---|---:|---:|---:|---:|"]
    L += [f"| {NOMBRES[f]} | {x['compras']} | {x['neto_%']:+.2f} | {x['mediana_%']:+.2f} | {x['acierto_%']:.1f} |" for f, x in r["por_compra"].items()]
    L += ["", "## Por persona (descriptivo, al menos 15 compras)", "",
          "Con tantas personas, alguna sale arriba por suerte: esta tabla no sirve para elegir a quién copiar.", "",
          "| fuente | quién | compras | media contra SPY % a 3 meses | le ganan a SPY % |", "|---|---|---:|---:|---:|"]
    for f in ("13f_nuevas", "13d", "camara"):
        filas = sorted((x for x in r["personas"] if x["fuente"] == f), key=lambda x: -x["neto_%"])
        if f == "camara" and len(filas) > 20:
            filas = [x for n, x in enumerate(filas) if n < 10 or n >= len(filas) - 10 or "Pelosi" in x["quien"]]
        L += [f"| {f} | {x['quien']} | {x['compras']} | {x['neto_%']:+.1f} | {x['acierto_%']:.0f} |" for x in filas]
    L += ["", "## Fondos reales que ya copian (descriptivo, con sus comisiones)", "",
          "| fondo | qué hace | periodo | US$1.000 terminan en | SPY en el mismo periodo |", "|---|---|---|---:|---:|"]
    L += [f"| {s} | {x['que']} | {x['desde']} a {x['hasta']} | {x['mil']:,.0f} | {x['spy_mil']:,.0f} |" for s, x in r["fondos"].items()]
    return "\n".join(L) + "\n"


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    trece_f, trece_d = presentaciones()
    print(f"{len(trece_f)} 13F-HR y {len(trece_d)} 13D en las listas", flush=True)
    ev13f, vistos13f = eventos_13f(trece_f)
    ev = [*ev13f, *eventos_13d(trece_d), *eventos_camara()]
    cod = fp.codigos(date(2015, 10, 1), FIN)
    t = con_simbolo(ev, cod)
    otros = {(fp.en_alpaca(s), d) for c, d in vistos13f if (s := cod.simbolo(c))}
    vistos = pd.concat([t[["simbolo", "publicado"]], pd.DataFrame(sorted(otros), columns=["simbolo", "publicado"])])
    print(f"{t.simbolo.nunique()} acciones copiadas; {vistos.simbolo.nunique()} en la bolsa del azar", flush=True)
    if os.environ.get("SONDEO"):
        print(t.groupby(["fuente", pd.to_datetime(t.publicado).dt.year]).size().unstack(0), flush=True)
        return
    r = estudiar(t, vistos, *precios(Path(carpeta), sorted(vistos.simbolo.unique())))
    RESUMEN.write_text(json.dumps(r, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    RESULTADOS.write_text(redactar(r), encoding="utf-8")
    print(redactar(r), flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
