"""LAB-R7: dos ideas más de Quantpedia, en años que sus autores no miraron (protocolo en investigacion/LAB_R7.md).

F1 ciclo de los sectores dentro del mes (autor 1998–2026) → 10 industrias, 1927–noviembre de 1998.
F2 comprar tres caídas seguidas en tendencia alcista (autor 2006–2025) → mercado de EE. UU., 1927–2005.
2025+ sellado. Uso: uv run python -m herramientas.labr7 CARPETA_DATOS"""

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
RESULTADOS = RAIZ / "investigacion" / "LAB_R7_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labr7_resumen.json"
# (primera mitad, segunda mitad, años que el autor ya miró)
F1_TRAMOS = ((date(1927, 1, 1), date(1963, 1, 1)), (date(1963, 1, 1), date(1998, 12, 1)), (date(1998, 12, 1), date(2025, 1, 1)))
F2_TRAMOS = ((date(1927, 1, 1), date(1966, 1, 1)), (date(1966, 1, 1), date(2006, 1, 1)), (date(2006, 1, 1), date(2025, 1, 1)))
ANUAL, CUANTAS = 252, 3
MEDIA, CAIDAS = 200, 3
# F1: tres entradas y salidas al mes en dos patas; los sectores cuestan el doble que SPY. El corto paga ocho sesiones de préstamo.
COSTO_F1 = 3 * 2 * 2 * COSTO_MERCADO + PRESTAMO * 8 / 252
PRUEBAS_ACUMULADAS = 49
F1, F2 = "F1 ciclo de los sectores en el mes", "F2 tres caídas en tendencia alcista"


def f1_meses(ind: pd.DataFrame) -> pd.DataFrame:
    """Por mes, con el orden de los 252 días previos: ganadoras menos perdedoras el día 1; al revés los días 2 y 3; y otra
    vez a favor en las cinco sesiones que terminan cinco antes del cierre de mes (del cierre D−10 al cierre D−5)."""
    anual = np.log1p(ind).rolling(ANUAL).sum()
    mes = ind.index.to_period("M")
    filas = []
    for p, d in ind.groupby(mes):
        previo = anual[mes < p]
        if len(d) < 14 or previo.empty or previo.iloc[-1].isna().any():
            continue
        orden = previo.iloc[-1].rank(method="first")
        gana, pierde = (d.loc[:, orden > len(orden) - CUANTAS], d.loc[:, orden <= CUANTAS])
        def tramo(a: int, b: int, g: pd.DataFrame = gana, q: pd.DataFrame = pierde) -> float:
            r = [((1 + x.iloc[a:b]).prod() - 1).mean() for x in (g, q)]
            return float(r[0] - r[1])
        n = len(d)
        partes = (tramo(0, 1), -tramo(1, 3), tramo(n - 10, n - 5))
        filas.append((p.to_timestamp().date(), *partes, sum(partes)))
    return pd.DataFrame(filas, columns=["fecha", "dia1", "dias2y3", "previo", "bruto"])


def medir_f1(ind: pd.DataFrame) -> tuple[dict, dict]:
    m = f1_meses(ind)
    ev = pd.DataFrame({"fecha": m.fecha, "neto": m.bruto - COSTO_F1, "x": m.bruto - COSTO_F1, "costo": COSTO_F1})
    f = m.fecha.to_numpy()
    partes = {}
    for k, (a, b) in {"decide": (F1_TRAMOS[0][0], F1_TRAMOS[1][1]), "autor": F1_TRAMOS[2]}.items():
        partes[k] = {c: 1e4 * m.loc[(f >= a) & (f < b), c].mean() for c in ("dia1", "dias2y3", "previo", "bruto")}
    return historico(ev, F1_TRAMOS), partes


def f2_senal(m: pd.Series) -> pd.Series:
    """Al cierre: precio sobre su media de 200 días y tres rendimientos negativos seguidos."""
    p = (1 + m).cumprod()
    return (p > p.rolling(MEDIA).mean()) & ((m < 0).rolling(CAIDAS).sum() == CAIDAS)


def medir_f2(m: pd.Series) -> dict:
    f = np.array([d.date() for d in m.index])
    return historico(medir_mercado(f2_senal(m).to_numpy(), m.shift(-1).to_numpy(), f, 1, COSTO_MERCADO, F2_TRAMOS), F2_TRAMOS)


def veredicto(f1: dict, f2: dict) -> dict[str, bool]:
    """Holm al 5 % sobre dos; la que no cumple sus condiciones entra con p = 1."""
    bien = {k: v["mitad1"]["x"] > 0 and v["mitad2"]["x"] > 0 and v["juicio"]["neto"] > 0 for k, v in ((F1, f1), (F2, f2))}
    return holm({k: (v["juicio"]["p"] if bien[k] else 1.0) for k, v in ((F1, f1), (F2, f2))})


def informe(f1: dict, f2: dict, partes: dict, pasa: dict[str, bool]) -> str:
    t = ["# LAB-R7 · resultados: dos ideas más de Quantpedia en años que sus autores no miraron", "",
         ("Generado por `herramientas/labr7.py` con el protocolo de `investigacion/LAB_R7.md` (subido antes de la corrida). En pb "
          "por mes (F1) o por día (F2), con costos. En F2, «exceso» resta además lo que da el mercado un día cualquiera."), "",
         "| idea | años | casos | exceso | neto | gana | p |", "|---|---|---:|---:|---:|---:|---:|"]
    for k, v, anos in ((F1, f1, ("1927–1962", "1963–nov 1998", "1927–1998", "dic 1998–2024")), (F2, f2, ("1927–1965", "1966–2005", "1927–2005", "2006–2024"))):
        for c, tramo in zip(("mitad1", "mitad2", "juicio", "autor"), (*anos[:2], f"**{anos[2]}, decide**", f"{anos[3]}, ya visto por el autor"), strict=True):
            a = v[c]
            t.append(f"| {k} | {tramo} | {a['n']} | {a['x']:+.1f} | {a['neto']:+.1f} | {a['gana']:.1f} % | {a['p']:.4f} |")
    dura = 0.05 / PRUEBAS_ACUMULADAS
    t += ["", "## Veredicto (Holm al 5 % sobre dos)", ""]
    for k, v in ((F1, f1), (F2, f2)):
        t.append(f"- {k}: **{'PASA' if pasa[k] else 'no pasa'}**"
                 + (f"; barra dura (p < {dura:.4f}): {'sí' if v['juicio']['p'] < dura else 'no'}" if pasa[k] else ""))
    t += ["", "## F1 por partes, antes de costos (pb por mes)", "", "| años | día 1 | días 2 y 3, al revés | cinco días antes del cierre | suma |", "|---|---:|---:|---:|---:|"]
    for c, tramo in (("decide", "1927–1998"), ("autor", "dic 1998–2024")):
        a = partes[c]
        t.append(f"| {tramo} | {a['dia1']:+.1f} | {a['dias2y3']:+.1f} | {a['previo']:+.1f} | {a['bruto']:+.1f} |")
    return "\n".join([*t, "", f"Costo cobrado: {1e4 * COSTO_F1:.0f} pb por mes.", "", "## Datos", "",
                      "- Mercado total y 10 industrias de EE. UU., diarios (Kenneth French)", ""])


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    mercado, ind = datos_historicos(Path(carpeta))
    ind = ind[ind.index < pd.Timestamp(2025, 1, 1)]
    f1, partes = medir_f1(ind)
    f2 = medir_f2(mercado)
    pasa = veredicto(f1, f2)
    txt = informe(f1, f2, partes, pasa)
    RESULTADOS.write_text(txt, encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "detalle": {F1: f1, F2: f2}, "partes": partes}, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1])
