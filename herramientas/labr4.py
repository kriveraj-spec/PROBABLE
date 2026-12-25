"""LAB-R4: tres ideas de blogs, juzgadas en años que sus autores no miraron (protocolo en investigacion/LAB_R4.md).

B1 mes de resultados (Quantpedia, SPY 1993–2026) → mercado de EE. UU. 1935–1992.
B2 las correlaciones entre sectores se aceleran (Quantpedia, SPY y nueve fondos desde 1998) → industrias 1927–1998.
B3 vender el hueco a la baja (QuantRocket, acciones 2014–2020) → 48 acciones en 2022–2024.
2025+ sellado. Uso: uv run python -m herramientas.labr4 CARPETA_DATOS"""

from __future__ import annotations

import io
import json
import sys
import zipfile
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import lab39, lab65
from herramientas.lab45 import holm
from herramientas.lab76 import DISENO, JUICIO
from herramientas.labe1 import FRENCH, _bajar
from herramientas.labfd1 import PRESTAMO, resumir
from herramientas.labr1 import FONDOS, medir, paneles, por_dia
from herramientas.labr2 import OTROS_FONDOS
from probable import french

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_R4_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labr4_resumen.json"
SECTORES = FRENCH.replace("F-F_Research_Data_Factors_daily", "10_Industry_Portfolios_daily")
# (primera mitad, segunda mitad, años que el autor ya miró)
B1_TRAMOS = ((date(1935, 1, 1), date(1964, 1, 1)), (date(1964, 1, 1), date(1993, 1, 1)), (date(1993, 1, 1), date(2025, 1, 1)))
B2_TRAMOS = ((date(1927, 1, 1), date(1963, 1, 1)), (date(1963, 1, 1), date(1998, 12, 1)), (date(1998, 12, 1), date(2025, 1, 1)))
CORTA, LARGA, SALTO = 20, 60, 1.19  # el 1,19 es el mejor umbral que publica el autor
MEDIA, DESVIO = 20, 90
COSTO_MERCADO = lab39.costo("SPY")
PRUEBAS_ACUMULADAS = 42
B1, B2, B3 = "B1 mes de resultados", "B2 correlaciones que se aceleran", "B3 vender el hueco a la baja"


# ---------------- reglas ----------------

def b1_meses(r: pd.Series) -> pd.Series:
    """¿Se tiene el mercado en cada mes? `r`: rendimiento mensual con índice de periodos. Enero, abril, julio y octubre:
    si el primer mes del trimestre anterior subió. Febrero, mayo, agosto y noviembre: si subió el mes anterior."""
    puesto = (r.index.month - 1) % 3  # 0, 1, 2 dentro del trimestre
    return pd.Series(((puesto == 0) & (r.shift(3) > 0)) | ((puesto == 1) & (r.shift(1) > 0)), r.index)


def b2_senal(ind: pd.DataFrame) -> pd.Series:
    """Al cierre de cada día: la correlación media de 20 días entre industrias supera 1,19 veces la de 60 días."""
    def media(n: int) -> pd.Series:
        # Correlación media por pares con sumas móviles; el triángulo superior da los 45 pares.
        x = ind.to_numpy(float)
        m, k = x.shape
        suma = np.vstack([np.zeros(k), np.cumsum(x, 0)])
        cruz = np.concatenate([np.zeros((1, k, k)), np.cumsum(x[:, :, None] * x[:, None, :], 0)])
        out, i = np.full(m, np.nan), np.triu_indices(k, 1)
        med = (suma[n:] - suma[:-n]) / n
        cov = (cruz[n:] - cruz[:-n]) / n - med[:, :, None] * med[:, None, :]
        s = np.sqrt(np.einsum("tii->ti", cov))
        with np.errstate(divide="ignore", invalid="ignore"):
            out[n - 1:] = np.nanmean((cov / (s[:, :, None] * s[:, None, :]))[:, i[0], i[1]], axis=1)
        return pd.Series(out, ind.index)
    return media(CORTA) > SALTO * media(LARGA)


def b3_hueco(p: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """−1 si la acción abre más de una desviación (90 días) bajo el mínimo de ayer y ayer cerró sobre su media de 20."""
    c1 = p["close"].shift(1)
    desvio = p["close"].pct_change(fill_method=None).rolling(DESVIO).std().shift(1)
    return -((p["open"] < p["low"].shift(1) - desvio * c1) & (c1 > c1.rolling(MEDIA).mean())).astype(int)


# ---------------- medir ----------------

def _dentro(f: np.ndarray, t: tuple[date, date]) -> np.ndarray:
    return (f >= t[0]) & (f < t[1])


def medir_mercado(tiene: np.ndarray, r: np.ndarray, fechas: np.ndarray, lado: int, cst: float, tramos: tuple) -> pd.DataFrame:
    """Cada mes o día con posición: neto de costo, y exceso sobre lo que dan todos los del mismo tramo."""
    filas = []
    for t in tramos:
        d = _dentro(fechas, t) & np.isfinite(r)
        media = r[d].mean() if d.any() else 0.0
        filas += [(fechas[i], lado * r[i] - cst, lado * (r[i] - media) - cst, cst) for i in np.flatnonzero(d & tiene)]
    return pd.DataFrame(filas, columns=["fecha", "neto", "x", "costo"])


def historico(ev: pd.DataFrame, tramos: tuple) -> dict:
    """Mitades y total de los años que el autor no miró, y aparte los que sí."""
    f = ev.fecha.to_numpy()
    nuevo = (tramos[0][0], tramos[1][1])
    return {"mitad1": resumir(ev[_dentro(f, tramos[0])]), "mitad2": resumir(ev[_dentro(f, tramos[1])]),
            "juicio": resumir(ev[_dentro(f, nuevo)]), "autor": resumir(ev[_dentro(f, tramos[2])])}


def datos_historicos(carpeta: Path) -> tuple[pd.Series, pd.DataFrame]:
    def texto(url: str, nombre: str) -> str:
        with zipfile.ZipFile(io.BytesIO(_bajar(url, carpeta / nombre))) as z:
            return z.read(z.namelist()[0]).decode("latin-1")
    f = french._seccion(texto(FRENCH, "french_diario.zip"), None)
    ind = french._seccion(texto(SECTORES, "french_10ind.zip"), "Average Value Weighted Returns -- Daily", "nan")
    return f["Mkt-RF"] + f["RF"], ind


def medir_historicas(mercado: pd.Series, ind: pd.DataFrame) -> tuple[dict, dict, dict]:
    mes = (1 + mercado).groupby(mercado.index.to_period("M")).prod() - 1
    fm = np.array([p.to_timestamp().date() for p in mes.index])
    b1 = historico(medir_mercado(b1_meses(mes).to_numpy(), mes.to_numpy(), fm, 1, COSTO_MERCADO, B1_TRAMOS), B1_TRAMOS)
    m = mercado.reindex(ind.index)
    s, fd = b2_senal(ind).to_numpy(), np.array([d.date() for d in ind.index])
    cst = COSTO_MERCADO + PRESTAMO / 365
    b2 = historico(medir_mercado(s, m.shift(-1).to_numpy(), fd, -1, cst, B2_TRAMOS), B2_TRAMOS)
    tarde = historico(medir_mercado(s, m.shift(-2).to_numpy(), fd, -1, cst, B2_TRAMOS), B2_TRAMOS)
    # ¿Avisa de riesgo? Tamaño medio del movimiento diario en las 5 sesiones siguientes, con señal y sin ella.
    despues = m.abs().rolling(5).mean().shift(-5).to_numpy()
    antes = m.abs().rolling(CORTA).mean().to_numpy()
    riesgo = {}
    for nombre, t in zip(("mitad1", "mitad2", "autor"), B2_TRAMOS, strict=True):
        d = _dentro(fd, t) & np.isfinite(despues) & np.isfinite(antes)
        riesgo[nombre] = {"con": 1e4 * despues[d & s].mean(), "sin": 1e4 * despues[d & ~s].mean(),
                          "antes_con": 1e4 * antes[d & s].mean(), "antes_sin": 1e4 * antes[d & ~s].mean(), "n": int((d & s).sum())}
    return b1, {**b2, "un_dia_tarde": tarde["juicio"]}, riesgo


def medir_hueco(p: dict[str, pd.DataFrame]) -> tuple[dict, int]:
    acciones = [a for a in p["close"] if a not in {*FONDOS, *OTROS_FONDOS}]
    p = {k: v[acciones] for k, v in p.items()}
    dia = p["close"] / p["open"] - 1
    ops = medir(b3_hueco(p), dia, dia, 1)
    ev = por_dia(ops)
    f = ev.fecha.to_numpy()
    return {"juicio": resumir(ev[_dentro(f, JUICIO)]), "autor": resumir(ev[_dentro(f, DISENO)])}, len(ops)


def veredicto(b1: dict, b2: dict, b3: dict) -> dict[str, bool]:
    """Holm al 5 % sobre tres; el que no cumple sus condiciones entra con p = 1."""
    bien = {B1: b1["mitad1"]["x"] > 0 and b1["mitad2"]["x"] > 0 and b1["juicio"]["neto"] > 0,
            B2: b2["mitad1"]["x"] > 0 and b2["mitad2"]["x"] > 0 and b2["juicio"]["neto"] > 0 and b2["un_dia_tarde"]["x"] > 0,
            B3: b3["juicio"]["x"] > 0 and b3["juicio"]["neto"] > 0 and b3["autor"]["x"] > 0}
    return holm({k: (v["juicio"]["p"] if bien[k] else 1.0) for k, v in ((B1, b1), (B2, b2), (B3, b3))})


# ---------------- informe ----------------

def informe(b1: dict, b2: dict, b3: dict, riesgo: dict, pasa: dict[str, bool], n3: int) -> str:
    nombres = {B1: (("mitad1", "1935–1963"), ("mitad2", "1964–1992"), ("juicio", "**1935–1992, decide**"), ("autor", "1993–2024, ya visto por el autor")),
               B2: (("mitad1", "1927–1962"), ("mitad2", "1963–nov 1998"), ("juicio", "**1927–1998, decide**"),
                    ("un_dia_tarde", "1927–1998, entrando un día después"), ("autor", "dic 1998–2024, ya visto por el autor")),
               B3: (("juicio", "**2022–2024, decide**"), ("autor", "2016–2021, casi todo visto por el autor"))}
    t = ["# LAB-R4 · resultados: tres ideas de blogs en años que sus autores no miraron", "",
         ("Generado por `herramientas/labr4.py` con el protocolo de `investigacion/LAB_R4.md` (subido antes de la corrida). "
          "En pb por mes (B1) o por día (B2 y B3). «Exceso» resta el costo y lo que da el mismo activo en promedio."), "",
         "| idea | años | casos | exceso | neto | gana | p |", "|---|---|---:|---:|---:|---:|---:|"]
    for k, v in ((B1, b1), (B2, b2), (B3, b3)):
        for c, tramo in nombres[k]:
            a = v[c]
            t.append(f"| {k} | {tramo} | {a['n']} | {a['x']:+.1f} | {a['neto']:+.1f} | {a['gana']:.1f} % | {a['p']:.4f} |")
    dura = 0.05 / PRUEBAS_ACUMULADAS
    t += ["", "## Veredicto (Holm al 5 % sobre tres)", ""]
    for k, v in ((B1, b1), (B2, b2), (B3, b3)):
        t.append(f"- {k}: **{'PASA' if pasa[k] else 'no pasa'}**"
                 + (f"; barra dura (p < {dura:.4f}): {'sí' if v['juicio']['p'] < dura else 'no'}" if pasa[k] else ""))
    t += ["", "## ¿La aceleración de correlaciones avisa de riesgo? (descriptivo)", "",
          "Movimiento diario medio del mercado, sin importar el signo, en pb.", "",
          "| años | señales | 5 días después, con señal | sin señal | 20 días antes, con señal | sin señal |", "|---|---:|---:|---:|---:|---:|"]
    for c, tramo in (("mitad1", "1927–1962"), ("mitad2", "1963–nov 1998"), ("autor", "dic 1998–2024")):
        a = riesgo[c]
        t.append(f"| {tramo} | {a['n']} | {a['con']:.0f} | {a['sin']:.0f} | {a['antes_con']:.0f} | {a['antes_sin']:.0f} |")
    return "\n".join([*t, "", "## Datos", "", "- B1 y B2: mercado total y 10 industrias de EE. UU., diarios (Kenneth French)",
                      f"- B3: 48 acciones del universo de 79, barras diarias SIP, {n3} operaciones", ""])


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    b1, b2, riesgo = medir_historicas(*datos_historicos(Path(carpeta)))
    b3, n3 = medir_hueco(paneles(lab65.barras(Path(carpeta))))
    pasa = veredicto(b1, b2, b3)
    txt = informe(b1, b2, b3, riesgo, pasa, n3)
    RESULTADOS.write_text(txt, encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "detalle": {B1: b1, B2: b2, B3: b3}, "riesgo": riesgo}, ensure_ascii=False,
                                  indent=1, default=float), encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1])
