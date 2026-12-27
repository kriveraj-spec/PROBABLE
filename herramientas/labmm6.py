"""LAB-MM6: sectores que rinden más en el mismo mes del año (protocolo en investigacion/LAB_MM6.md).

2025+ sellado. Uso: uv run python -m herramientas.labmm6 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab45 import holm
from herramientas.lab76 import bloque
from herramientas.labmm1 import resumir
from herramientas.labmm3 import RAIZ
from herramientas.labmm5 import carteras
from probable.adaptador_comparador import calendario_nyse

RESULTADOS = RAIZ / "investigacion" / "LAB_MM6_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labmm6_resumen.json"
SECTORES, ANIOS, PUNTAS, COSTO = 17, 20, 2, 20e-4
INICIO, SELLO = date(1927, 1, 1), date(2025, 1, 1)
VIEJO, NUEVO, AUTOR = (date(1947, 1, 1), date(1963, 1, 1)), (date(2012, 1, 1), SELLO), (date(1963, 1, 1), date(2012, 1, 1))
P1, P2 = "P1 existe fuera de los años del artículo", "P2 se puede cobrar hoy"
TRAMOS = {P1: (VIEJO, NUEVO), P2: ((date(2012, 1, 1), date(2018, 1, 1)), (date(2018, 1, 1), SELLO))}


def mensual(diario: pd.DataFrame) -> pd.DataFrame:
    """Rendimiento compuesto por mes. Un día sin dato, o un mes que la fuente no trae, deja el mes entero sin dato."""
    clave = pd.PeriodIndex([pd.Period(d, "M") for d in diario.index])
    m = (1 + diario).groupby(clave).prod(min_count=1).where(diario.notna().groupby(clave).all()) - 1
    return m.reindex(pd.period_range(m.index[0], m.index[-1], freq="M"))


def eventos(m: pd.DataFrame, costo: float, *, saltar: int = 0) -> pd.DataFrame:
    """Un evento por mes: los 2 sectores con mejor promedio en ese mes de los 20 años previos menos los 2 peores.
    `saltar` deja fuera los años más recientes de ese promedio."""
    filas = []
    for t in m.index:
        previos = [t - 12 * k for k in range(1 + saltar, ANIOS + 1)]
        if previos[-1] not in m.index:
            continue
        orden = m.loc[previos].mean(skipna=False)
        if orden.isna().any() or m.loc[t].isna().any():
            bruto = np.nan
        else:
            s = orden.sort_values(kind="stable").index
            bruto = float(m.loc[t, s[-PUNTAS:]].mean() - m.loc[t, s[:PUNTAS]].mean())
        filas.append((t.end_time.date(), bruto - costo, bruto - costo, costo))
    return pd.DataFrame(filas, columns=["fecha", "neto", "x", "costo"])


def ausentes(diario: pd.DataFrame) -> list[date]:
    return sorted(set(calendario_nyse(INICIO, date(SELLO.year - 1, 12, 31))) - set(diario.index))


def juzgar(ev: dict[str, pd.DataFrame], faltan: list[date]) -> tuple[dict, dict[str, bool]]:
    res, ps = {}, {}
    for h, e in ev.items():
        a, b = (bloque(e, t) for t in TRAMOS[h])
        t = pd.concat([a, b])
        r = {"total": resumir(t), "tramo1": resumir(a), "tramo2": resumir(b)}
        meses = sum(12 * (z.year - i.year) for i, z in TRAMOS[h])
        r["datos"] = bool(not faltan and len(t) == meses and not t.neto.isna().any())
        ps[h] = r["total"]["p"] if r["datos"] and min(r[k]["neto"] for k in ("total", "tramo1", "tramo2")) > 0 else 1.0
        res[h] = r
    return res, holm(ps)


def lectura(res: dict, pasa: dict[str, bool]) -> str:
    if not all(r["datos"] for r in res.values()):
        return "faltan datos"
    if pasa[P1] and pasa[P2]:
        return "sirve para seguirlo en vivo sin órdenes"
    return "existe, pero no está probado que pague hoy" if pasa[P1] else "no"


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    d = carteras("17_Industry_Portfolios_daily", Path(carpeta))
    d = d[(d.index >= INICIO) & (d.index < SELLO)]
    if d.shape[1] != SECTORES:
        raise ValueError(f"se esperaban {SECTORES} sectores: {list(d)}")
    m, faltan = mensual(d), ausentes(d)
    res, pasa = juzgar({P1: eventos(m, 0.0), P2: eventos(m, COSTO)}, faltan)
    sin_anio = eventos(m, 0.0, saltar=1)
    control = {"1963–2011, los años de los autores": bloque(eventos(m, 0.0), AUTOR),
               "1947–1962 y 2012–2024 sin contar el año anterior": pd.concat([bloque(sin_anio, VIEJO), bloque(sin_anio, NUEVO)])}
    control = {h: resumir(e) for h, e in control.items()}

    def fila(h: str, r: dict, fin: str) -> str:
        return (f"| {h} | {r['n']} | {r['neto']:+.1f} | {r['error']:.1f} | {r['sin_mejor']:+.1f} | {r['peor']:+.0f} | "
                f"{r['gana']:.0f} | {r['p']:.4f} | {fin} |")
    txt = ["# LAB-MM6 · resultados", "",
           ("Generado por `herramientas/labmm6.py` con el protocolo de `investigacion/LAB_MM6.md` (subido antes de la corrida). "
            "En pb por mes; P2 descuenta costos."), "",
           "| prueba | meses | ganancia | error | sin el mejor 10 % | peor | gana % | p | pasa |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for h, r in res.items():
        txt.append(fila(h, r["total"], "sí" if pasa[h] else "no"))
        txt += [fila(f"{h[:2]}, {i.year}–{z.year - 1}", r[k], "") for k, (i, z) in zip(("tramo1", "tramo2"), TRAMOS[h])]
    txt += [fila(f"control: {h}", r, "no decide") for h, r in control.items()]
    txt += ["", (f"Sesiones que faltan frente al calendario de la bolsa de Nueva York, 1927–2024: {len(faltan)}"
                 f"{' (' + ', '.join(map(str, faltan[:12])) + ')' if faltan else ''}."), "", f"**Lectura: {lectura(res, pasa)}.**"]
    RESULTADOS.write_text("\n".join(txt) + "\n", encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "lectura": lectura(res, pasa), "faltan": [str(x) for x in faltan],
                                   "detalle": res, "controles": control}, ensure_ascii=False, indent=1, default=float),
                       encoding="utf-8")
    print("\n".join(txt))


if __name__ == "__main__":
    main(sys.argv[1])
