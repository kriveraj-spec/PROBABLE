"""LAB-MM9: el rebote de enero en los fondos cerrados de bonos municipales (protocolo en investigacion/LAB_MM9.md).

Precios ajustados de Yahoo; los fondos que ya no están allí salen de Alpaca. 2025+ sellado: el último enero es el de 2024.
Uso: uv run python -m herramientas.labmm9 CARPETA_DATOS. Con SONDEO definido cuenta fondos y fechas, sin rendimientos."""

from __future__ import annotations

import io
import json
import os
import re
import sys
import time
from datetime import UTC, date, datetime
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import requests

from herramientas.lab45 import holm
from herramientas.lab76 import bloque
from herramientas.labmm1 import resumir
from herramientas.labmm3 import RAIZ
from herramientas.labmm8 import archivo, barras
from probable.adaptador_comparador import calendario_nyse

RESULTADOS = RAIZ / "investigacion" / "LAB_MM9_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labmm9_resumen.json"
LISTA = date(2021, 6, 15)  # primer archivo de FINRA con las acciones que cotizan en bolsa
MUNICIPAL = re.compile(r"\bMUNI|TAX[- ]?(?:FREE|EXEMPT|ADVANTAGED MUNI)", re.IGNORECASE)
NO_CERRADO = re.compile(r"\bETFS?\b|EXCHANGE[- ]TRADED|ISHARES|SPDR|VANECK|VANGUARD|PREFERRED|\bPFD\b", re.IGNORECASE)
REFERENCIA = "MUB"  # fondo con todo el mercado de bonos municipales, cotiza desde septiembre de 2007
PRIMERO, ULTIMO, CORTE = 2008, 2024, date(2025, 1, 1)
MITADES = ((date(2007, 12, 1), date(2015, 12, 1)), (date(2015, 12, 1), CORTE))
LIMPIO = (date(2019, 12, 1), CORTE)  # después de los años del segundo artículo (1990–2019)
SESION_CORTA = 4  # la misma salida que pasó en LAB-MM3
COSTO, MINIMO = 30e-4, 30
P1 = "P1 hasta la 4.ª sesión de enero"
P2 = "P2 hasta la última sesión de enero"


# ---------------- reglas ----------------

def fondos(texto: str) -> dict[str, str]:
    """Fondos cerrados de bonos municipales por su nombre, en NYSE o AMEX (los ETF cotizan en ARCA, BZX o Nasdaq)."""
    d = pd.read_csv(io.StringIO(texto), sep="|" if "|" in texto.split("\n", 1)[0] else ",", dtype=str)
    n = d.issueName.fillna("")
    bien = (d.marketClassCode.isin({"NYSE", "AMEX"}) & n.str.contains(MUNICIPAL) & ~n.str.contains(NO_CERRADO)
            & d.symbolCode.str.fullmatch(r"[A-Z]{1,4}", na=False))
    return dict(sorted(zip(d.symbolCode[bien], n[bien], strict=True)))


def ventanas(ses: list[date], mes: int) -> list[tuple[date, date, date]]:
    """Por año: (entrada, salida corta, salida larga). Se entra al cierre de la penúltima sesión del mes anterior."""
    salida = []
    for a in range(PRIMERO, ULTIMO + 1):
        previo = [d for d in ses if (d.year, d.month) == ((a, mes - 1) if mes > 1 else (a - 1, 12))]
        este = [d for d in ses if (d.year, d.month) == (a, mes)]
        salida.append((previo[-2], este[SESION_CORTA - 1], este[-1]))
    return salida


def exceso(p: pd.DataFrame, entrada: date, salida: date) -> tuple[float, int, int]:
    """Media de los fondos con precio al entrar menos MUB. El que deja de cotizar en medio vale su último precio."""
    t = p.loc[(p.index >= entrada) & (p.index <= salida)]
    if t.empty or t.index[0] != entrada or t.index[-1] != salida or t[REFERENCIA].iloc[[0, -1]].isna().any():
        raise ValueError(f"falta la referencia entre {entrada} y {salida}")
    f = t.drop(columns=REFERENCIA)
    f = f.loc[:, f.iloc[0].notna()]
    r = f.ffill().iloc[-1] / f.iloc[0] - 1
    return float(r.mean() - (t[REFERENCIA].iloc[-1] / t[REFERENCIA].iloc[0] - 1)), f.shape[1], int(f.iloc[-1].isna().sum())


def eventos(p: pd.DataFrame, ses: list[date], mes: int, costo: float) -> dict[str, pd.DataFrame]:
    filas = {P1: [], P2: []}
    for entrada, corta, larga in ventanas(ses, mes):
        for h, s in ((P1, corta), (P2, larga)):
            x, n, m = exceso(p, entrada, s)
            filas[h].append({"fecha": entrada, "neto": x - costo, "x": x - costo, "costo": costo, "n": n, "cortados": m})
    return {h: pd.DataFrame(f) for h, f in filas.items()}


def juzgar(ev: dict[str, pd.DataFrame], otros: dict[str, float]) -> tuple[dict, dict[str, bool]]:
    """Pasa con Holm si gana en total, en las dos mitades y en 2020–2024, y si enero supera a los otros meses."""
    res, ps = {}, {}
    for h, e in ev.items():
        r = {"total": resumir(e), "mitad1": resumir(bloque(e, MITADES[0])), "mitad2": resumir(bloque(e, MITADES[1])),
             "limpio": resumir(bloque(e, LIMPIO)), "otros_meses": otros[h]}
        r["datos"] = bool(len(e) == ULTIMO - PRIMERO + 1 and e.n.min() >= MINIMO)
        gana = min(r[k]["neto"] for k in ("total", "mitad1", "mitad2", "limpio")) > 0 and r["total"]["neto"] > otros[h]
        ps[h] = r["total"]["p"] if r["datos"] and gana else 1.0
        res[h] = r
    return res, holm(ps)


# ---------------- datos (solo en el runner) ----------------

def yahoo(simbolo: str, ajustado: bool = True, corte: date = CORTE) -> pd.Series:
    """Cierre anterior a `corte` (2025, por el sello), ajustado por dividendos o tal como se vio. Vacío si Yahoo ya no tiene el símbolo."""
    a, z = (int(datetime(*f, tzinfo=UTC).timestamp()) for f in ((2007, 9, 1), (corte.year, corte.month, corte.day)))
    for intento in range(6):
        r = requests.get(f"https://query{1 + intento % 2}.finance.yahoo.com/v8/finance/chart/{simbolo}", timeout=60,
                         headers={"User-Agent": "Mozilla/5.0"},
                         params={"period1": a, "period2": z, "interval": "1d", "includeAdjustedClose": "true"})
        if r.status_code in (400, 404):
            return pd.Series(dtype=float)
        if r.status_code == 200:
            break
        time.sleep(5 * (intento + 1))
    r.raise_for_status()
    x = r.json()["chart"]["result"][0]
    if not x.get("timestamp"):
        return pd.Series(dtype=float)
    dias = [datetime.fromtimestamp(t, ZoneInfo("America/New_York")).date() for t in x["timestamp"]]
    valores = x["indicators"]["adjclose"][0]["adjclose"] if ajustado else x["indicators"]["quote"][0]["close"]
    s = pd.Series(valores, index=dias, dtype=float).dropna()
    s = s[(s > 0) & (s.index < corte)]
    return s[~s.index.duplicated(keep="last")]


def precios(lista: dict[str, str], ses: list[date]) -> tuple[pd.DataFrame, list[str]]:
    series = {}
    for s in (REFERENCIA, *lista):
        series[s] = yahoo(s)
        time.sleep(0.4)
    viejos = [s for s in lista if series[s].empty]
    p = pd.DataFrame({s: x for s, x in series.items() if not x.empty})
    if viejos:
        p = p.join(barras(viejos, date(2016, 1, 4), date(2024, 12, 31), LISTA, True), how="left")
    return p.reindex(ses), viejos


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ses = [d for d in calendario_nyse(date(2007, 9, 10), date(2024, 12, 31)) if d < CORTE]
    lista = fondos(archivo(LISTA))
    p, viejos = precios(lista, ses)
    if os.getenv("SONDEO"):
        print(len(lista), "fondos:", lista)
        print("fuera de Yahoo:", viejos, "; sin ningún precio:", [s for s in lista if s not in p or p[s].isna().all()])
        for e, c, z in ventanas(ses, 1):
            print(e, c, z, "con precio al entrar", int(p.loc[e].drop(REFERENCIA).notna().sum()), "al salir",
                  int(p.loc[z].drop(REFERENCIA).notna().sum()), "referencia", bool(p.loc[[e, c, z], REFERENCIA].notna().all()))
        return
    ev, bruto = eventos(p, ses, 1, COSTO), eventos(p, ses, 1, 0.0)
    otros = [eventos(p, ses, m, COSTO) for m in range(2, 13)]
    media = {h: float(np.mean([o[h].neto.mean() for o in otros])) * 1e4 for h in ev}
    res, pasa = juzgar(ev, media)

    def linea(h: str, tramo: str, r: dict, fin: str) -> str:
        return (f"| {h} | {tramo} | {r['n']} | {r['neto']:+.0f} | {r['error']:.0f} | {r['peor']:+.0f} | {r['gana']:.0f} | "
                f"{r['p']:.4f} | {fin} |")
    txt = ["# LAB-MM9 · resultados", "",
           ("Generado por `herramientas/labmm9.py` con el protocolo de `investigacion/LAB_MM9.md` (subido antes de la corrida). "
            "En pb por enero, contra MUB y después de 30 pb de costo."), "",
           "| prueba | eneros | n | neto | error | peor | gana % | p | pasa |", "|---|---|---:|---:|---:|---:|---:|---:|---|"]
    for h, r in res.items():
        txt += [linea(h, "2008–2024", r["total"], "sí" if pasa[h] else "no"), linea(h, "2008–2015", r["mitad1"], ""),
                linea(h, "2016–2024", r["mitad2"], ""), linea(h, "2020–2024, posteriores a los artículos", r["limpio"], ""),
                linea(f"{h[:2]} antes de costos", "2008–2024", resumir(bruto[h]), "")]
    txt += ["", "| enero | fondos | " + " | ".join(h[:2] for h in ev) + " |", "|---|---:|---:|---:|"]
    txt += [f"| {a.fecha.year + 1} | {a.n} | {1e4 * a.neto:+.0f} | {1e4 * b.neto:+.0f} |"
            for a, b in zip(ev[P1].itertuples(), ev[P2].itertuples(), strict=True)]
    dato = {"fondos": len(lista), "fuera_de_yahoo": viejos, "min_fondos": int(ev[P2].n.min()),
            "dejaron_de_cotizar": int(ev[P2].cortados.sum()), "otros_meses_pb": media}
    lee = "sirve para seguir: falta el ataque" if any(pasa.values()) else \
        ("no" if all(r["datos"] for r in res.values()) else "faltan datos")
    txt += ["", f"**Lectura: {lee}.**", "", "## Datos", "",
            f"- Fondos en la lista: {len(lista)}; el enero con menos tuvo {dato['min_fondos']}. Fuera de Yahoo: {len(viejos)}.",
            f"- Dejaron de cotizar con la posición abierta: {dato['dejaron_de_cotizar']}.",
            f"- La misma ventana en los otros once meses, neta: {media[P1]:+.0f} pb en P1 y {media[P2]:+.0f} en P2."]
    RESULTADOS.write_text("\n".join(txt) + "\n", encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "lectura": lee, "datos": dato, "neto": res}, ensure_ascii=False, indent=1,
                                  default=float), encoding="utf-8")
    print("\n".join(txt))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
