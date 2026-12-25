"""LAB-R5: tres ideas más de Quantpedia, juzgadas en años que sus autores no miraron (protocolo en investigacion/LAB_R5.md).

C1 el índice muy subido (RSI de 6 días cruza 80; autor 2011–2026) → vender el mercado al día siguiente, 1927–2010.
C2 vencimiento del petróleo WTI (autor SPY 1998–2026) → vender el mercado ese día y el siguiente, 1983–1997.
C3 rotación de sectores (Faber 1928–2009) → las 3 de 10 industrias con mejor año, contra el mercado, 2010–2024.
2025+ sellado. Uso: uv run python -m herramientas.labr5 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab45 import holm
from herramientas.labfd1 import PRESTAMO
from herramientas.labr4 import COSTO_MERCADO, datos_historicos, historico, medir_mercado

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_R5_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labr5_resumen.json"
# (primera mitad, segunda mitad, años que el autor ya miró)
C1_TRAMOS = ((date(1927, 1, 1), date(1969, 1, 1)), (date(1969, 1, 1), date(2011, 1, 1)), (date(2011, 1, 1), date(2025, 1, 1)))
C2_TRAMOS = ((date(1983, 4, 1), date(1990, 1, 1)), (date(1990, 1, 1), date(1998, 1, 1)), (date(1998, 1, 1), date(2025, 1, 1)))
C3_TRAMOS = ((date(2010, 1, 1), date(2017, 1, 1)), (date(2017, 1, 1), date(2025, 1, 1)), (date(1928, 1, 1), date(2010, 1, 1)))
DIAS_RSI, UMBRAL = 6, 80.0
MESES, CUANTAS = 12, 3
PRUEBAS_ACUMULADAS = 45
C1, C2, C3 = "C1 índice muy subido (RSI)", "C2 vencimiento del petróleo", "C3 rotación de sectores"


# ---------------- reglas ----------------

def c1_senal(r: pd.Series) -> pd.Series:
    """Al cierre: el RSI de Wilder de 6 días cruza 80 hacia arriba. `r`: rendimientos diarios."""
    cambio = (1 + r).cumprod().diff()
    sube = cambio.clip(lower=0).ewm(alpha=1 / DIAS_RSI, adjust=False, min_periods=DIAS_RSI).mean()
    baja = (-cambio.clip(upper=0)).ewm(alpha=1 / DIAS_RSI, adjust=False, min_periods=DIAS_RSI).mean()
    rsi = 100 * sube / (sube + baja)
    return (rsi >= UMBRAL) & (rsi.shift(1) < UMBRAL)


def vencimientos(dias: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Último día del contrato WTI de cada mes: tercer día hábil antes del 25 (o del hábil previo si el 25 no lo es)."""
    fuera = []
    for p in pd.period_range(dias[0], dias[-1], freq="M"):
        dia25 = pd.Timestamp(p.year, p.month, 25)
        previos = dias[(dias <= dia25) & (dias >= p.start_time)]
        if dias[-1] < dia25 or len(previos) < 5:
            continue
        ancla = len(previos) - 1  # el 25, o el hábil anterior
        fuera.append(previos[ancla - 3])
    return pd.DatetimeIndex(fuera)


def c3_pesos(mensual: pd.DataFrame) -> pd.DataFrame:
    """Peso de cada industria en cada mes: 1/3 a las tres con mejor rendimiento en los 12 meses anteriores."""
    anual = np.log1p(mensual).rolling(MESES).sum().shift(1)
    puesto = anual.rank(axis=1, ascending=False, method="first")
    return ((puesto <= CUANTAS) & anual.notna().all(axis=1).to_numpy()[:, None]).astype(float) / CUANTAS


# ---------------- medir ----------------

def _fechas(i: pd.Index) -> np.ndarray:
    return np.array([(x.to_timestamp() if isinstance(x, pd.Period) else x).date() for x in i])


def medir_c1(m: pd.Series) -> tuple[dict, dict]:
    s, f = c1_senal(m).to_numpy(), _fechas(m.index)
    cst = COSTO_MERCADO + PRESTAMO / 365
    res = historico(medir_mercado(s, m.shift(-1).to_numpy(), f, -1, cst, C1_TRAMOS), C1_TRAMOS)
    mueve = 1e4 * m.shift(-1).abs().to_numpy()
    riesgo = {}
    for k, t in zip(("mitad1", "mitad2", "autor"), C1_TRAMOS, strict=True):
        d = (f >= t[0]) & (f < t[1]) & np.isfinite(mueve)
        riesgo[k] = {"con": mueve[d & s].mean(), "sin": mueve[d & ~s].mean(), "n": int((d & s).sum())}
    return res, riesgo


def medir_c2(m: pd.Series) -> dict:
    """Del cierre anterior al vencimiento al cierre del día siguiente: dos sesiones, vendido."""
    dos = (1 + m) * (1 + m.shift(-1)) - 1
    es = m.index.isin(vencimientos(m.index))
    return historico(medir_mercado(es, dos.to_numpy(), _fechas(m.index), -1, COSTO_MERCADO + 2 * PRESTAMO / 365, C2_TRAMOS), C2_TRAMOS)


def medir_c3(m: pd.Series, ind: pd.DataFrame) -> tuple[dict, dict]:
    """Rendimiento de las tres menos el mercado, con el costo de lo que se cambia cada mes; aparte, contra las diez por igual."""
    def mes(x):
        return (1 + x).groupby(x.index.to_period("M")).prod(min_count=1) - 1
    mi, mm = mes(ind), mes(m).reindex(mes(ind).index)
    w = c3_pesos(mi)
    cambio = w.diff().abs().sum(axis=1) / 2  # parte de la cartera que se reemplaza
    cst = 2 * COSTO_MERCADO * cambio  # los fondos de sectores cuestan más que SPY: se cobra el doble
    bruto = (w * mi).sum(axis=1)
    f, activo = _fechas(mi.index), (w.sum(axis=1) > 0).to_numpy()
    def contra(vara: pd.Series) -> dict:
        ev = pd.DataFrame({"fecha": f, "neto": bruto - cst, "x": bruto - vara - cst, "costo": cst})[activo]
        return historico(ev.reset_index(drop=True), C3_TRAMOS)
    return contra(mm), contra(mi.mean(axis=1))


def veredicto(c1: dict, c2: dict, c3: dict, c3_igual: dict) -> dict[str, bool]:
    """Holm al 5 % sobre tres; el que no cumple sus condiciones entra con p = 1."""
    bien = {k: v["mitad1"]["x"] > 0 and v["mitad2"]["x"] > 0 and v["juicio"]["neto"] > 0 for k, v in ((C1, c1), (C2, c2), (C3, c3))}
    bien[C3] = bien[C3] and c3_igual["juicio"]["x"] > 0
    return holm({k: (v["juicio"]["p"] if bien[k] else 1.0) for k, v in ((C1, c1), (C2, c2), (C3, c3))})


# ---------------- informe ----------------

def informe(c1: dict, c2: dict, c3: dict, c3_igual: dict, riesgo: dict, pasa: dict[str, bool]) -> str:
    def anos(a: str, b: str, total: str, autor: str) -> tuple:
        return (("mitad1", a), ("mitad2", b), ("juicio", f"**{total}, decide**"), ("autor", f"{autor}, ya visto por el autor"))
    filas = ((C1, c1, anos("1927–1968", "1969–2010", "1927–2010", "2011–2024")),
             (C2, c2, anos("1983–1989", "1990–1997", "1983–1997", "1998–2024")),
             (C3, c3, anos("2010–2016", "2017–2024", "2010–2024", "1928–2009")),
             (C3 + ", contra las diez por igual", c3_igual, (("juicio", "2010–2024"), ("autor", "1928–2009, ya visto por el autor"))))
    t = ["# LAB-R5 · resultados: tres ideas más de Quantpedia en años que sus autores no miraron", "",
         ("Generado por `herramientas/labr5.py` con el protocolo de `investigacion/LAB_R5.md` (subido antes de la corrida). "
          "En pb por operación (C1 y C2) o por mes (C3). «Exceso» resta el costo y lo que da el mercado."), "",
         "| idea | años | casos | exceso | neto | gana | p |", "|---|---|---:|---:|---:|---:|---:|"]
    for k, v, cuales in filas:
        for c, tramo in cuales:
            a = v[c]
            t.append(f"| {k} | {tramo} | {a['n']} | {a['x']:+.1f} | {a['neto']:+.1f} | {a['gana']:.1f} % | {a['p']:.4f} |")
    dura = 0.05 / PRUEBAS_ACUMULADAS
    t += ["", "## Veredicto (Holm al 5 % sobre tres)", ""]
    for k, v in ((C1, c1), (C2, c2), (C3, c3)):
        t.append(f"- {k}: **{'PASA' if pasa[k] else 'no pasa'}**"
                 + (f"; barra dura (p < {dura:.4f}): {'sí' if v['juicio']['p'] < dura else 'no'}" if pasa[k] else ""))
    t += ["", "## ¿El RSI alto avisa de más movimiento? (descriptivo)", "", "Movimiento medio del día siguiente, sin importar el signo, en pb.", "",
          "| años | señales | con señal | sin señal |", "|---|---:|---:|---:|"]
    for c, tramo in (("mitad1", "1927–1968"), ("mitad2", "1969–2010"), ("autor", "2011–2024")):
        t.append(f"| {tramo} | {riesgo[c]['n']} | {riesgo[c]['con']:.0f} | {riesgo[c]['sin']:.0f} |")
    return "\n".join([*t, "", "## Datos", "", "- Mercado total y 10 industrias de EE. UU., diarios (Kenneth French)", ""])


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    mercado, ind = datos_historicos(Path(carpeta))
    c1, riesgo = medir_c1(mercado)
    c2 = medir_c2(mercado)
    c3, c3_igual = medir_c3(mercado, ind)
    pasa = veredicto(c1, c2, c3, c3_igual)
    txt = informe(c1, c2, c3, c3_igual, riesgo, pasa)
    RESULTADOS.write_text(txt, encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "detalle": {C1: c1, C2: c2, C3: c3, "C3 contra las diez por igual": c3_igual}, "riesgo": riesgo},
                                  ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1])
