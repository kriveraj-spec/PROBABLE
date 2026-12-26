"""LAB-MM4: el rebote de las perdedoras en otros países, según su año de impuestos (protocolo en investigacion/LAB_MM4.md).

2025+ sellado. Uso: uv run python -m herramientas.labmm4 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import pandas as pd

from herramientas.lab45 import holm
from herramientas.lab76 import bloque
from herramientas.labe1 import FRENCH
from herramientas.labmm1 import resumir
from herramientas.labmm3 import RAIZ, leer_french
from herramientas.labmm3b import COSTO_GRANDES, TITULO, contra_otros_meses, ventanas

RESULTADOS = RAIZ / "investigacion" / "LAB_MM4_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labmm4_resumen.json"
ARCHIVO = "F-F_Research_Data_Factors_daily"
JUICIO = (date(1992, 1, 1), date(2025, 1, 1))
MITADES = ((date(1992, 1, 1), date(2009, 1, 1)), (date(2009, 1, 1), date(2025, 1, 1)))
ENERO, JULIO = 1, 7
PRUEBAS = {"P1 Europa, enero": ("Europe", ENERO), "P2 Japón, enero": ("Japan", ENERO),
           "P3 Asia-Pacífico (sobre todo Australia), julio": ("Asia_Pacific_ex_Japan", JULIO)}
CONTROLES = {"Europa, julio": ("Europe", JULIO), "Japón, julio": ("Japan", JULIO),
             "Asia-Pacífico, enero": ("Asia_Pacific_ex_Japan", ENERO)}


def cerrado(d: date, region: str) -> bool:
    """El archivo trae días laborables sin bolsa: Año Nuevo en todas y del 31 de diciembre al 3 de enero en Japón."""
    if (d.month, d.day) == (1, 1):
        return True
    return region == "Japan" and ((d.month, d.day) == (12, 31) or (d.month == 1 and d.day <= 3))


def abierto(s: pd.Series, region: str) -> pd.Series:
    """Quita solo los días sin bolsa. Un rendimiento que falta se queda como NaN e invalida las ventanas que lo usan."""
    return s[[not cerrado(d, region) for d in s.index]]


def eventos(perdedoras: pd.Series, mercado: pd.Series, region: str, mes: int) -> pd.DataFrame:
    return bloque(ventanas(abierto(perdedoras, region), mercado, COSTO_GRANDES, mes=mes), JUICIO)


def huecos(cartera: pd.Series, mercado: pd.Series, region: str) -> int:
    """Rendimientos que faltan en sesiones abiertas, desde el primer dato de la cartera hasta 2024."""
    c = abierto(cartera, region)
    c = c[(c.index >= c.first_valid_index()) & (c.index < JUICIO[1])]
    return int((c.isna() | mercado.reindex(c.index).isna()).sum())


def juzgar(ev: dict[str, pd.DataFrame]) -> tuple[dict, dict[str, bool]]:
    """Holm sobre las tres; además, ganancia neta y las dos mitades positivas, y al menos 30 de los 33 años."""
    res, ps = {}, {}
    for h, e in ev.items():
        r = {"total": resumir(e), "mitad1": resumir(bloque(e, MITADES[0])), "mitad2": resumir(bloque(e, MITADES[1]))}
        r["datos"] = len(e) >= 30 and not e.neto.isna().any()
        ps[h] = r["total"]["p"] if r["datos"] and min(r[k]["neto"] for k in ("total", "mitad1", "mitad2")) > 0 else 1.0
        res[h] = r
    return res, holm(ps)


def lectura(res: dict, pasa: dict[str, bool]) -> str:
    if not all(r["datos"] for r in res.values()):
        return "faltan datos"
    positivas = sum(r["total"]["neto"] > 0 for r in res.values())
    if positivas == len(res) and any(pasa.values()):
        return "se repite fuera de Estados Unidos"
    return "no se repite de forma clara" if positivas >= 2 else "no se repite"


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    dir_, series = Path(carpeta), {}
    for region in ("Europe", "Japan", "Asia_Pacific_ex_Japan"):
        f = leer_french(FRENCH.replace(ARCHIVO, f"{region}_3_Factors_Daily"), dir_, None)
        c = leer_french(FRENCH.replace(ARCHIVO, f"{region}_6_Portfolios_ME_Prior_250_20_daily"), dir_, TITULO)
        series[region] = (c["BIG LoPRIOR"], f["Mkt-RF"] + f["RF"])
    ev = {h: eventos(*series[r], r, m) for h, (r, m) in PRUEBAS.items()}
    control = {h: resumir(eventos(*series[r], r, m)) for h, (r, m) in CONTROLES.items()}
    res, pasa = juzgar(ev)
    # Añadido después de ver los resultados (fe de adición del protocolo): la misma cesta amplia, en Estados Unidos
    f = leer_french(FRENCH, dir_, None)
    c = leer_french(FRENCH.replace(ARCHIVO, "6_Portfolios_ME_Prior_12_2_Daily"), dir_, TITULO)["BIG LoPRIOR"]
    c = c[c.index >= date(1990, 11, 1)]
    control["Estados Unidos, enero, con esta cesta más amplia"] = resumir(eventos(c, f["Mkt-RF"] + f["RF"], "US", ENERO))
    otros = {}
    for h, (r, m) in PRUEBAS.items():
        if m == ENERO:
            todos = ventanas(abierto(series[r][0], r), series[r][1], COSTO_GRANDES, solo_enero=False)
            otros[h] = resumir(bloque(contra_otros_meses(todos), JUICIO))

    def fila(h: str, tramo: str, r: dict, fin: str) -> str:
        return (f"| {h} | {tramo} | {r['n']} | {r['neto']:+.0f} | {r['error']:.0f} | {r['sin_mejor']:+.0f} | {r['peor']:+.0f} | "
                f"{r['gana']:.0f} | {r['p']:.4f} | {fin} |")
    txt = ["# LAB-MM4 · resultados", "",
           ("Generado por `herramientas/labmm4.py` con el protocolo de `investigacion/LAB_MM4.md` (subido antes de la corrida). "
            "En pb por año, después de costos y descontando cuánto se mueven con su mercado."), "",
           "| prueba | años | eventos | neto | error | sin el mejor 10 % | peor | gana % | p | pasa |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for h, r in res.items():
        txt += [fila(h, "1992–2024", r["total"], "sí" if pasa[h] else "no"), fila(h, "1992–2008", r["mitad1"], ""),
                fila(h, "2009–2024", r["mitad2"], "")]
    txt += [fila(f"control: {h}", "1992–2024", r, "no decide") for h, r in control.items()]
    txt += ["", f"**Lectura: {lectura(res, pasa)}.**", "", "## Detalle (descriptivo)", ""]
    txt += ["- Rendimientos que faltan en sesiones abiertas: "
            + " · ".join(f"{r} {huecos(*s, r)}" for r, s in {**series, "US": (c, f["Mkt-RF"] + f["RF"])}.items())]
    txt += [f"- {h} contra los otros cambios de mes: {r['neto']:+.0f} pb (p {r['p']:.4f})" for h, r in otros.items()]
    txt += [f"- {h}: " + " · ".join(f"{d.year}: {1e4 * x:+.0f}" for d, x in zip(e.fecha, e.neto)) for h, e in ev.items()]
    RESULTADOS.write_text("\n".join(txt) + "\n", encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "lectura": lectura(res, pasa), "detalle": res, "controles": control},
                                  ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print("\n".join(txt))


if __name__ == "__main__":
    main(sys.argv[1])
