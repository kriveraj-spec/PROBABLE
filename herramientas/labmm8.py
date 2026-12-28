"""LAB-MM8: ¿bajan las acciones con más apuestas en contra? (protocolo en investigacion/LAB_MM8.md).

Posiciones en corto que FINRA publica dos veces al mes, contra el volumen normal de cada acción. 2025+ sellado.
Uso: uv run python -m herramientas.labmm8 CARPETA_DATOS. Con SONDEO definido solo mira los archivos, sin rendimientos."""

from __future__ import annotations

import io
import itertools
import json
import os
import re
import sys
import time
from datetime import date, datetime, timedelta

import numpy as np
import pandas as pd
import requests

from herramientas.lab45 import holm
from herramientas.lab76 import bloque
from herramientas.labmm1 import resumir
from herramientas.labmm3 import RAIZ
from probable.adaptador_comparador import calendario_nyse

RESULTADOS = RAIZ / "investigacion" / "LAB_MM8_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labmm8_resumen.json"
URL = "https://cdn.finra.org/equity/otcmarket/biweekly/shrt{:%Y%m%d}.csv"
COLUMNAS = {"symbolCode": "simbolo", "issueName": "nombre", "marketClassCode": "mercado",
            "currentShortPositionQuantity": "corto", "averageDailyVolumeQuantity": "volumen"}
MERCADOS = {"NYSE", "NNM", "NASDAQ", "NSDQ", "NCM", "NGS", "SC", "AMEX"}  # NNM y SC son Nasdaq
# Los fondos se venden en corto para cubrirse, no como apuesta contra una empresa.
# FINRA corta el nombre a 30 letras, así que «Exchange-Traded Fund» puede llegar como «Exch-».
FONDO = re.compile(r"\b(?:ETF|ETN|ETFS|FUND|FUNDS|ISHARES|PROSHARES|SPDR|VANGUARD|DIREXION|WISDOMTREE|GRAYSCALE|INDEX|"
                   r"INVESCO QQQ|WARRANTS?|UNITS?|PREFERRED|PFD|RIGHTS?|NOTES?|EXCHANGE[- ]TRADED|"
                   r"SERIES TRU?S?T?|INVESTMENT SERIES?|TIDAL TRUST|DEFIANCE|GRANITESHARES|T-REX|ROUNDHILL|GLOBAL X|VANECK|"
                   r"INVESCO (?!LTD|MORTGAGE)|FIRST TRUST)(?:\b|(?<=\s))|\bEXCH(?:ANGE)?-", re.IGNORECASE)
SOSPECHA = re.compile(r"TRUST|SERIES|SHARES|PORTFOLIO|\b[23]X\b|BULL|BEAR|DAILY|STRATEG|INCOME|TREASURY|BOND", re.IGNORECASE)
INICIO, FIN = date(2021, 6, 1), date(2025, 1, 1)
MITADES = ((INICIO, date(2023, 1, 1)), (date(2023, 1, 1), FIN))
ESPERA = 8  # FINRA publica al 7.º día hábil; se entra al cierre del siguiente
UNIVERSO, DECIMA, MINIMO, VOLUMEN_MIN, PRECIO_MIN = 1000, 100, 800, 200_000, 5.0
COSTO, PRESTAMO = 5e-4, 0.03  # por lado operado; préstamo anual de lo vendido en corto
PUBLICADO = 55.0  # pb por periodo: 1,2 % al mes en el artículo, antes de costos
P1 = "P1 menos apostadas en contra, contra las más"
P2 = "P2 comprar las menos apostadas en contra, contra la media"


# ---------------- reglas ----------------

def informes(ses: list[date]) -> list[tuple[date, date, date]]:
    """(fecha del informe, entrada, salida). Informe: última sesión hasta el día 15 y última del mes."""
    fechas = []
    for a, m in sorted({(d.year, d.month) for d in ses}):
        mes = [d for d in ses if (d.year, d.month) == (a, m)]
        fechas += [max(d for d in mes if d.day <= 15), mes[-1]]
    lugar = {d: i for i, d in enumerate(ses)}
    entradas = [(f, ses[lugar[f] + ESPERA]) for f in fechas if lugar[f] + ESPERA < len(ses)]
    return [(f, e, s) for (f, e), (_, s) in itertools.pairwise(entradas)]


def leer(texto: str) -> pd.DataFrame:
    """Símbolo, posición en corto y volumen medio diario de las empresas que cotizan en bolsa."""
    d = pd.read_csv(io.StringIO(texto), sep="|" if "|" in texto.split("\n", 1)[0] else ",", dtype=str)
    falta = set(COLUMNAS) - set(d.columns)
    if falta:
        raise ValueError(f"al archivo de FINRA le faltan columnas {sorted(falta)}: trae {list(d.columns)}")
    d = d[list(COLUMNAS)].rename(columns=COLUMNAS)
    d["corto"], d["volumen"] = (pd.to_numeric(d[c], errors="coerce") for c in ("corto", "volumen"))
    bien = (d.mercado.str.upper().isin(MERCADOS) & d.simbolo.str.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?", na=False)
            & ~d.nombre.fillna("").str.contains(FONDO) & d.corto.notna() & (d.volumen >= VOLUMEN_MIN))
    return d[bien].drop_duplicates("simbolo").set_index("simbolo")[["corto", "volumen"]]


def elegir(t: pd.DataFrame, cierre: pd.Series) -> pd.Series:
    """Días para cubrir de las 1.000 acciones con más dólares negociados y precio de US$ 5 o más, de menos a más."""
    x = t.join(cierre.rename("cierre"), how="inner")
    x = x[x.cierre >= PRECIO_MIN]
    x = x.loc[(x.cierre * x.volumen).sort_values(ascending=False, kind="stable").index[:UNIVERSO]]
    return (x.corto / x.volumen).sort_values(kind="stable")


def rendimientos(precios: pd.DataFrame, entrada: date, salida: date) -> tuple[pd.Series, int]:
    """De cierre a cierre. Si la acción dejó de cotizar en medio, vale su último precio; también dice cuántas fueron."""
    p = precios.loc[(precios.index >= entrada) & (precios.index <= salida)]
    if p.empty or p.index[0] != entrada or p.index[-1] != salida:
        raise ValueError(f"faltan precios entre {entrada} y {salida}")
    hay = p.iloc[0].notna()
    p = p.loc[:, hay]
    return p.ffill().iloc[-1] / p.iloc[0] - 1, int(p.iloc[-1].isna().sum())


def giro(antes: pd.Index, ahora: pd.Index) -> float:
    """Parte de la cartera que se compra o se vende para pasar de una lista a otra (0 a 2)."""
    a = pd.Series(1 / len(antes), antes) if len(antes) else pd.Series(dtype=float)
    return float(pd.Series(1 / len(ahora), ahora).sub(a, fill_value=0).abs().sum())


def periodo(orden: pd.Series, r: pd.Series, antes: tuple[pd.Index, pd.Index], entrada: date, salida: date) -> tuple[dict, tuple]:
    # solo cuentan las que seguían cotizando al entrar, que es algo que ya se sabe en ese momento
    vivas = orden[orden.index.isin(r.index)]
    pocas, muchas = vivas.index[:DECIMA], vivas.index[-DECIMA:]
    gp, gm = COSTO * giro(antes[0], pocas), COSTO * giro(antes[1], muchas)
    fila = {"fecha": entrada, "salida": salida, "n": len(vivas), "sin_entrada": len(orden) - len(vivas),
            "pocas": r[pocas].mean(), "muchas": r[muchas].mean(), "media": r[vivas.index].mean(), "costo_pocas": gp,
            "costo_muchas": gm + PRESTAMO * (salida - entrada).days / 365, "dtc_pocas": vivas[pocas].median(),
            "dtc_muchas": vivas[muchas].median()}
    return fila, (pocas, muchas)


def evento(k: pd.DataFrame, bruto: pd.Series, costo: pd.Series | float) -> pd.DataFrame:
    x = (bruto - costo).to_numpy(float)
    return pd.DataFrame({"fecha": list(k.fecha), "neto": x, "x": x, "costo": costo})


def pruebas(k: pd.DataFrame, con_costo: bool) -> dict[str, pd.DataFrame]:
    c = 1.0 if con_costo else 0.0
    return {P1: evento(k, k.pocas - k.muchas, c * (k.costo_pocas + k.costo_muchas)),
            P2: evento(k, k.pocas - k.media, c * k.costo_pocas)}


def juzgar(ev: dict[str, pd.DataFrame], completo: bool) -> tuple[dict, dict[str, bool]]:
    res, ps = {}, {}
    for h, e in ev.items():
        r = {"total": resumir(bloque(e, (INICIO, FIN))), "mitad1": resumir(bloque(e, MITADES[0])),
             "mitad2": resumir(bloque(e, MITADES[1]))}
        r["datos"] = bool(completo and not e.neto.isna().any())
        ps[h] = r["total"]["p"] if r["datos"] and min(r[k]["neto"] for k in ("total", "mitad1", "mitad2")) > 0 else 1.0
        res[h] = r
    return res, holm(ps)


def lectura(res: dict, pasa: dict[str, bool], bruto: dict) -> str:
    if not all(r["datos"] for r in res.values()):
        return "faltan datos"
    if any(pasa.values()):
        return "sirve para seguir: falta el ataque"
    existe = any(min(r[k]["neto"] for k in ("total", "mitad1", "mitad2")) > 0 and r["total"]["p"] < 0.025 for r in bruto.values())
    if existe:
        return "existe, pero no paga el costo"
    b = bruto[P1]["total"]
    return "no concluyente: el tamaño publicado cabe en el margen de error" if b["neto"] + 1.96 * b["error"] >= PUBLICADO else "no"


# ---------------- datos (solo en el runner) ----------------

def archivo(f: date) -> str:
    """Archivo del informe. La fecha oficial es de días hábiles: si ese día no hay, se mira hasta tres días antes o después."""
    for salto in (0, 1, -1, 2, -2, 3, -3):
        for intento in range(5):
            try:
                r = requests.get(URL.format(f + timedelta(salto)), timeout=60)
                break
            except requests.RequestException:
                if intento == 4:
                    raise
                time.sleep(3 * (intento + 1))
        if r.status_code == 200:
            return r.text
        if r.status_code not in (403, 404):
            r.raise_for_status()
    raise ValueError(f"FINRA no tiene archivo cerca de {f}")


def barras(simbolos: list[str], a: date, z: date, cuando: date, ajustadas: bool) -> pd.DataFrame:
    """Cierres por sesión. `cuando` dice de qué empresa era el símbolo ese día, aunque hoy lo use otra."""
    cabeza = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
    filas = []
    for i in range(0, len(simbolos), 200):
        lote, pagina = list(simbolos[i:i + 200]), None
        while lote:
            r = None
            for intento in range(8):
                time.sleep(float(os.getenv("PAUSA_ALPACA", "0.75")))
                try:
                    r = requests.get("https://data.alpaca.markets/v2/stocks/bars", headers=cabeza, timeout=60, params={
                        "symbols": ",".join(lote), "timeframe": "1Day", "start": a.isoformat(), "end": z.isoformat(),
                        "feed": "sip", "adjustment": "all" if ajustadas else "raw", "asof": cuando.isoformat(), "limit": 10000,
                        **({"page_token": pagina} if pagina else {})})
                except requests.RequestException:
                    r = None
                if r is not None and r.status_code != 429 and r.status_code < 500:
                    break
                time.sleep(5 * (intento + 1))
            if r is None:
                raise ValueError("Alpaca no respondió")
            malo = re.search(r"invalid symbol: ?([A-Z.]+)", r.text) if r.status_code == 400 else None
            if malo and malo[1] in lote:
                lote.remove(malo[1])
                continue
            r.raise_for_status()
            x = r.json()
            filas += [(s, datetime.fromisoformat(b["t"]).date(), b["c"])
                      for s, bs in (x.get("bars") or {}).items() for b in bs]
            pagina = x.get("next_page_token")
            if not pagina:
                break
    d = pd.DataFrame(filas, columns=["simbolo", "fecha", "cierre"])
    return d.pivot_table(index="fecha", columns="simbolo", values="cierre", aggfunc="last")


def sondeo(plan: list[tuple[date, date, date]]) -> None:
    """Mira forma y tamaño de los archivos y si hay precio el día del informe. No calcula rendimientos."""
    for f, _, _ in plan[::16]:
        t = archivo(f)
        crudo = pd.read_csv(io.StringIO(t), sep="|" if "|" in t.split("\n", 1)[0] else ",", dtype=str)
        print(f, len(crudo), "filas;", list(crudo.columns))
        print(crudo.get("marketClassCode", pd.Series(dtype=str)).value_counts().to_dict())
        x = leer(t)
        c = barras(list(x.index), f, f, f, False)
        o = elegir(x, c.iloc[-1].dropna())
        nombres = crudo.drop_duplicates("symbolCode").set_index("symbolCode").issueName
        dentro = nombres.reindex(o.index)
        print(len(x), "empresas;", c.shape[1], "con precio;", len(o), "elegidas; extremos:",
              dentro.iloc[[*range(15), *range(-15, 0)]].to_dict(), flush=True)
        print("  quizá fondos:", dentro[dentro.str.contains(SOSPECHA, na=False)].to_dict(), flush=True)


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    plan = informes(list(calendario_nyse(INICIO, FIN - timedelta(1))))
    if os.getenv("SONDEO"):
        sondeo(plan)
        return
    filas, antes, cortadas, faltan = [], (pd.Index([]), pd.Index([])), 0, []
    for f, entrada, salida in plan:
        t = leer(archivo(f))
        cierre = barras(list(t.index), f, f, f, False)
        if cierre.empty:
            faltan.append(str(f))
            continue
        orden = elegir(t, cierre.iloc[-1].dropna())
        r, n = rendimientos(barras(list(orden.index), entrada, salida, f, True), entrada, salida)
        fila, antes = periodo(orden, r, antes, entrada, salida)
        filas.append(fila)
        cortadas += n
        print(f, entrada, salida, len(t), fila["n"], fila["sin_entrada"], flush=True)
    k = pd.DataFrame(filas)
    completo = not faltan and len(k) == len(plan) and k.n.min() >= MINIMO
    res, pasa = juzgar(pruebas(k, True), completo)
    bruto, _ = juzgar(pruebas(k, False), completo)
    beta = float(np.polyfit(k.media, k.pocas - k.muchas, 1)[0])
    control = {"P1 antes de costos, descontando cuánto se mueve con la media":
               resumir(evento(k, k.pocas - k.muchas - beta * k.media, 0.0)),
               "las más apostadas en contra, contra la media, antes de costos": resumir(evento(k, k.muchas - k.media, 0.0))}

    def linea(h: str, tramo: str, r: dict, fin: str) -> str:
        return (f"| {h} | {tramo} | {r['n']} | {r['neto']:+.1f} | {r['error']:.1f} | {r['sin_mejor']:+.1f} | {r['peor']:+.0f} | "
                f"{r['gana']:.0f} | {r['p']:.4f} | {fin} |")
    txt = ["# LAB-MM8 · resultados", "",
           ("Generado por `herramientas/labmm8.py` con el protocolo de `investigacion/LAB_MM8.md` (subido antes de la corrida). "
            "En pb por periodo de unas dos semanas, después de costos."), "",
           "| prueba | años | periodos | neto | error | sin el mejor 10 % | peor | gana % | p | pasa |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for h, r in res.items():
        txt += [linea(h, "jun 2021–2024", r["total"], "sí" if pasa[h] else "no"), linea(h, "jun 2021–2022", r["mitad1"], ""),
                linea(h, "2023–2024", r["mitad2"], ""), linea(f"{h[:2]} antes de costos", "jun 2021–2024", bruto[h]["total"], "")]
    txt += [linea(f"control: {h}", "jun 2021–2024", r, "no decide") for h, r in control.items()]
    dato = {"informes": len(plan), "usados": len(k), "faltan": faltan, "min_acciones": int(k.n.min()),
            "sin_precio_al_entrar": int(k.sin_entrada.sum()), "dejaron_de_cotizar": cortadas, "beta": beta,
            "dtc_pocas": float(k.dtc_pocas.median()), "dtc_muchas": float(k.dtc_muchas.median()),
            "costo_p1_pb": 1e4 * float((k.costo_pocas + k.costo_muchas).mean()), "costo_p2_pb": 1e4 * float(k.costo_pocas.mean())}
    txt += ["", f"**Lectura: {lectura(res, pasa, bruto)}.**", "", "## Datos", "",
            f"- Informes de FINRA usados: {len(k)} de {len(plan)}.",
            f"- El informe con menos acciones tuvo {dato['min_acciones']}. Sin precio al entrar, fuera: {dato['sin_precio_al_entrar']}.",
            f"- Dejaron de cotizar con la posición abierta, a su último precio: {cortadas}.",
            f"- Días para cubrir, mediana: {dato['dtc_pocas']:.1f} en las menos apostadas y {dato['dtc_muchas']:.1f} en las más.",
            f"- Costo medio por periodo: {dato['costo_p1_pb']:.1f} pb en P1 y {dato['costo_p2_pb']:.1f} en P2."]
    RESULTADOS.write_text("\n".join(txt) + "\n", encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "lectura": lectura(res, pasa, bruto), "datos": dato, "neto": res, "bruto": bruto,
                                   "controles": control}, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print("\n".join(txt))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
