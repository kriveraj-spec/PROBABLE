"""LAB-MM3B: cinco ataques al rebote de enero que pasó en LAB-MM3 (protocolo en investigacion/LAB_MM3B.md).

2025+ sellado. Uso: uv run python -m herramientas.labmm3b CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab76 import bloque
from herramientas.labe1 import FRENCH
from herramientas.labmm1 import resumir
from herramientas.labmm3 import COSTO_D2, PERDEDORAS, RAIZ, SESIONES_ENERO, leer_french

RESULTADOS = RAIZ / "investigacion" / "LAB_MM3B_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labmm3b_resumen.json"
TAMANOS = FRENCH.replace("F-F_Research_Data_Factors_daily", "25_Portfolios_ME_Prior_12_2_Daily")
TITULO = "Average Value Weighted Returns -- Daily"
JUICIO = (date(1994, 1, 1), date(2025, 1, 1))
RECIENTE = (date(2010, 1, 1), date(2025, 1, 1))
COSTO_GRANDES = 40e-4
VENTANA_BETA = 250
P_MAX = 0.05


def ventanas(cartera: pd.Series, mercado: pd.Series, costo: float, *, solo_enero: bool = True, cubrir: bool = True,
             saltar_primera: bool = False, mes: int = 1) -> pd.DataFrame:
    """Cartera menos β veces el mercado desde la última sesión de un mes hasta la cuarta del siguiente.
    β sale de las 250 sesiones anteriores a la entrada. `saltar_primera` entra un día después; `mes` cambia enero por otro mes."""
    ses = list(cartera.index)
    p, m = cartera.to_numpy(float), mercado.reindex(cartera.index).to_numpy(float)
    filas = []
    for i in range(VENTANA_BETA + 1, len(ses) - SESIONES_ENERO + 1):
        # i = primera sesión del mes; i−1 = última del mes anterior
        if ses[i].month == ses[i - 1].month or (solo_enero and ses[i].month != mes):
            continue
        a, b = p[i - 1 - VENTANA_BETA:i - 1], m[i - 1 - VENTANA_BETA:i - 1]
        beta = np.cov(a, b)[0, 1] / np.var(b, ddof=1) if cubrir else 1.0
        d = slice(i if saltar_primera else i - 1, i + SESIONES_ENERO)
        neto = float((p[d] - beta * m[d]).sum()) - costo
        filas.append((ses[i + SESIONES_ENERO - 1], neto, neto, costo, beta))
    return pd.DataFrame(filas, columns=["fecha", "neto", "x", "costo", "beta"])


def contra_otros_meses(todos: pd.DataFrame) -> pd.DataFrame:
    """Cada enero menos el promedio de los otros once cambios de mes de ese mismo año."""
    filas = []
    for _, g in todos.groupby([f.year for f in todos.fecha]):
        ene = np.array([f.month == 1 for f in g.fecha])
        if ene.sum() == 1 and (~ene).sum() >= 10:
            x = float(g.neto[ene].iloc[0] - g.neto[~ene].mean())
            filas.append((g.fecha[ene].iloc[0], x, x, 0.0))
    return pd.DataFrame(filas, columns=["fecha", "neto", "x", "costo"])


def ataques(dec: pd.Series, grandes: pd.Series, mercado: pd.Series) -> dict[str, pd.DataFrame]:
    a1 = ventanas(dec, mercado, COSTO_D2)
    return {"A1 descontando que se mueven más que el mercado": bloque(a1, JUICIO),
            "A2 solo empresas grandes": bloque(ventanas(grandes, mercado, COSTO_GRANDES), JUICIO),
            "A3 enero contra los otros cambios de mes":
                bloque(contra_otros_meses(ventanas(dec, mercado, COSTO_D2, solo_enero=False)), JUICIO),
            "A4 solo 2010–2024": bloque(a1, RECIENTE),
            "A5 entrar un día después": bloque(ventanas(dec, mercado, COSTO_D2, saltar_primera=True), JUICIO)}


def veredicto(res: dict[str, dict]) -> dict[str, bool]:
    """A1, A2 y A3 piden p < 0,05; A4 y A5, solo ganancia positiva."""
    return {h: bool(r["neto"] > 0 and (r["p"] < P_MAX or h[:2] in ("A4", "A5"))) for h, r in res.items()}


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    dir_ = Path(carpeta)
    f = leer_french(FRENCH, dir_, None)
    mercado = f["Mkt-RF"] + f["RF"]
    dec = leer_french(PERDEDORAS, dir_, TITULO)["Lo PRIOR"]
    t = leer_french(TAMANOS, dir_, TITULO)
    grandes = t["BIG LoPRIOR"]
    desde = date(1992, 1, 1)
    dec, grandes = dec[dec.index >= desde], grandes[grandes.index >= desde]
    ev = ataques(dec, grandes, mercado)
    res = {h: resumir(e) for h, e in ev.items()}
    ok = veredicto(res)
    txt = ["# LAB-MM3B · resultados", "",
           ("Generado por `herramientas/labmm3b.py` con el protocolo de `investigacion/LAB_MM3B.md` (subido antes de la corrida). "
           "En pb por enero, después de costos."), "",
           "| ataque | eneros | neto | error | costo doble | sin el mejor 10 % | peor | gana % | p | aguanta |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    txt += [f"| {h} | {r['n']} | {r['neto']:+.0f} | {r['error']:.0f} | {r['doble']:+.0f} | {r['sin_mejor']:+.0f} | {r['peor']:+.0f} | "
            f"{r['gana']:.0f} | {r['p']:.4f} | {'sí' if ok[h] else 'no'} |" for h, r in res.items()]
    txt += ["", f"**Veredicto: {'AGUANTA' if all(ok.values()) else 'no aguanta'}** ({sum(ok.values())} de {len(ok)} ataques).", "",
            "## Por año (descriptivo)", ""]
    txt += [f"- {h[:2]}: " + " · ".join(f"{d.year}: {1e4 * x:+.0f}" for d, x in zip(ev[h].fecha, ev[h].neto))
            for h in list(ev)[:2]]
    a1 = ev["A1 descontando que se mueven más que el mercado"]
    txt.append(f"- Las perdedoras se movieron en promedio {a1.beta.mean():.2f} veces lo que el mercado")
    RESULTADOS.write_text("\n".join(txt) + "\n", encoding="utf-8")
    RESUMEN.write_text(json.dumps({"aguanta": ok, "detalle": res}, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print("\n".join(txt))


if __name__ == "__main__":
    main(sys.argv[1])
