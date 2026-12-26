"""LAB-R6: la regla de Quantpedia que LAB-R5 leyó mal (protocolo en investigacion/LAB_R6.md).

El artículo calcula el RSI sobre el fondo de volatilidad VIXM, no sobre la bolsa. Lo que promete: tras un salto de la
volatilidad (RSI de 6 días cruza 80), la volatilidad sigue subiendo al día siguiente, o sea que la bolsa cae.
D1 → vender el mercado al día siguiente de que el RSI del VIX cruce 80, 1990–2010 (el autor miró 2011–2026).
Aparte, el propio VIXM en 2016–2024. 2025+ sellado. Uso: uv run python -m herramientas.labr6 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab76 import DISENO, JUICIO
from herramientas.labfd1 import PRESTAMO, barras, resumir
from herramientas.labmm1 import COSTO_ANCHO, indice_cboe
from herramientas.labr4 import COSTO_MERCADO, datos_historicos, historico, medir_mercado
from herramientas.labr5 import c1_senal
from probable.intradia import ZONA

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_R6_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labr6_resumen.json"
# (primera mitad, segunda mitad, años que el autor ya miró)
TRAMOS = ((date(1990, 1, 1), date(2000, 1, 1)), (date(2000, 1, 1), date(2011, 1, 1)), (date(2011, 1, 1), date(2025, 1, 1)))
PRUEBAS_ACUMULADAS = 47


def senal(cierres: pd.Series) -> pd.Series:
    """Al cierre: el RSI de Wilder de 6 días de la serie cruza 80 hacia arriba."""
    return c1_senal(cierres.pct_change().fillna(0.0))


def medir_vix(vix: pd.Series, mercado: pd.Series) -> dict:
    """Vendido en el mercado de un cierre al siguiente, tras la señal del VIX."""
    m = mercado.copy()
    m.index = [d.date() for d in m.index]
    s = senal(vix).reindex(m.index, fill_value=False).to_numpy(bool)
    dias = np.array(list(m.index))
    ev = medir_mercado(s, m.shift(-1).to_numpy(), dias, -1, COSTO_MERCADO + PRESTAMO / 365, TRAMOS)
    return historico(ev, TRAMOS)


def medir_vixm(cierres: pd.Series) -> dict:
    """La regla tal como la escribe el autor: tener VIXM el día siguiente a su propia señal."""
    c = cierres.dropna()
    r = c.pct_change().shift(-1).to_numpy()
    tramos = (DISENO, JUICIO)
    ev = medir_mercado(senal(c).to_numpy(), r, np.array(list(c.index)), 1, COSTO_ANCHO, tramos)
    f = ev.fecha.to_numpy()
    return {"2016–2021": resumir(ev[(f >= DISENO[0]) & (f < DISENO[1])]), "2022–2024": resumir(ev[(f >= JUICIO[0]) & (f < JUICIO[1])]),
            "2016–2024": resumir(ev)}


def veredicto(d1: dict) -> bool:
    return bool(d1["juicio"]["p"] < 0.05 and d1["mitad1"]["x"] > 0 and d1["mitad2"]["x"] > 0 and d1["juicio"]["neto"] > 0)


def informe(d1: dict, fondo: dict, pasa: bool) -> str:
    def fila(nombre: str, a: dict) -> str:
        return f"| {nombre} | {a['n']} | {a['x']:+.1f} | {a['neto']:+.1f} | {a['gana']:.1f} % | {a['p']:.4f} |"
    cab = ["| años | casos | exceso | neto | gana | p |", "|---|---:|---:|---:|---:|---:|"]
    dura = 0.05 / PRUEBAS_ACUMULADAS
    return "\n".join([
        "# LAB-R6 · resultados: comprar volatilidad cuando su RSI cruza 80", "",
        ("Generado por `herramientas/labr6.py` con el protocolo de `investigacion/LAB_R6.md` (subido antes de la corrida). "
         "En pb por operación de un día. «Exceso» resta el costo y lo que da el mismo activo en promedio."), "",
        "## D1: el RSI del VIX cruza 80 y se vende el mercado", "", *cab,
        fila("1990–1999", d1["mitad1"]), fila("2000–2010", d1["mitad2"]), fila("**1990–2010, decide**", d1["juicio"]),
        fila("2011–2024, ya visto por el autor", d1["autor"]), "",
        f"Veredicto: **{'PASA' if pasa else 'no pasa'}**" + (f"; barra dura (p < {dura:.4f}): {'sí' if d1['juicio']['p'] < dura else 'no'}" if pasa else "") + ".", "",
        "## La regla del autor con VIXM (solo describe: son sus mismos años)", "", *cab, *(fila(k, v) for k, v in fondo.items()), "",
        "## Datos", "", "- VIX diario de Cboe, mercado total de EE. UU. de Kenneth French y barras diarias SIP de VIXM", ""])


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    mercado, _ = datos_historicos(Path(carpeta))
    d1 = medir_vix(indice_cboe("VIX"), mercado)
    b = barras(["VIXM"], True)
    fondo = medir_vixm(pd.Series(b.close.to_numpy(float), pd.to_datetime(b.timestamp, utc=True).dt.tz_convert(ZONA).dt.date))
    pasa = veredicto(d1)
    txt = informe(d1, fondo, pasa)
    RESULTADOS.write_text(txt, encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "D1": d1, "vixm": fondo}, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1])
