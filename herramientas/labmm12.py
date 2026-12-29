"""LAB-MM12: bonos rebajados de categoría, que muchos fondos están obligados a vender (protocolo en investigacion/LAB_MM12.md).

ANGL contra una mezcla de HYG e IEF con el mismo riesgo, mes a mes. Precios ajustados de Yahoo; 2025+ sellado.
Uso: uv run python -m herramientas.labmm12 CARPETA_DATOS. Con SONDEO definido cuenta fechas, sin rendimientos."""

from __future__ import annotations

import itertools
import json
import os
import sys
from datetime import date

import numpy as np
import pandas as pd

from herramientas.lab76 import bloque
from herramientas.labmm1 import resumir
from herramientas.labmm3 import RAIZ
from herramientas.labmm9 import CORTE, yahoo
from probable.adaptador_comparador import calendario_nyse

RESULTADOS = RAIZ / "investigacion" / "LAB_MM12_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labmm12_resumen.json"
MITADES = ((date(2013, 1, 1), date(2019, 1, 1)), (date(2019, 1, 1), CORTE))
SEMANAS, PASO, COSTO = 52, 5, 5e-4  # historia para medir el riesgo; costo por mes de reajustar y administrar
OLA = (date(2020, 2, 28), date(2020, 12, 31))  # meses que empiezan dentro de la ola de rebajas de 2020
ANGL, HYG, JNK, IEF, FALN = "ANGL", "HYG", "JNK", "IEF", "FALN"
BASE = "ANGL contra HYG e IEF con el mismo riesgo"
A1, A2, A3 = "A1 costo doble", "A2 sin la ola de 2020", "A3 contra JNK en vez de HYG"
A4, A5 = "A4 cambiar HYG por ANGL, sin descontar riesgo", "A5 FALN en vez de ANGL"


def meses(ses: list[date]) -> list[tuple[date, date]]:
    fines = [a for a, b in itertools.pairwise(ses) if a.month != b.month]
    if ses[-1].month == 12 and ses[-1].day >= 31:
        fines.append(ses[-1])
    return list(itertools.pairwise(fines))


def pesos(p: pd.DataFrame, fondo: str, otros: list[str], entrada: date) -> np.ndarray | None:
    """Cuánto de cada referencia se movió como el fondo en las 52 semanas que terminan una sesión antes de entrar."""
    t = p.loc[p.index < entrada, [fondo, *otros]].iloc[-(SEMANAS * PASO + 1)::PASO]
    if len(t) <= SEMANAS or t.isna().any().any():
        return None
    r = t.pct_change(fill_method=None).iloc[1:]
    x = np.column_stack([np.ones(len(r)), r[otros].to_numpy()])
    return np.linalg.lstsq(x, r[fondo].to_numpy(), rcond=None)[0][1:]


def serie(p: pd.DataFrame, ses: list[date], fondo: str, otros: list[str], costo: float = COSTO, riesgo: bool = True) -> pd.DataFrame:
    """Fondo menos sus referencias, por mes. Sin `riesgo`, menos la primera referencia entera."""
    filas = []
    for a, b in meses(ses):
        w = pesos(p, fondo, otros, a)
        if w is None:
            continue
        r = p.loc[b] / p.loc[a] - 1
        x = r[fondo] - (float(w @ r[otros].to_numpy()) if riesgo else r[otros[0]]) - costo
        filas.append({"fecha": a, "neto": x, "x": x, "costo": costo})
    return pd.DataFrame(filas)


def medir(e: pd.DataFrame) -> dict:
    r = {"total": resumir(e), "mitad1": resumir(bloque(e, MITADES[0])), "mitad2": resumir(bloque(e, MITADES[1]))}
    r["pasa"] = bool(not e.neto.isna().any() and min(r[t]["neto"] for t in ("total", "mitad1", "mitad2")) > 0 and r["total"]["p"] < 0.05)
    return r


def completa(e: pd.DataFrame, ses: list[date]) -> bool:
    """Todos los meses desde el primero que se pudo medir hasta el último, y con precio."""
    return bool(len(e) and len(e) == sum(a >= e.fecha.iloc[0] for a, _ in meses(ses)) and not e.neto.isna().any())


def ataques(p: pd.DataFrame, ses: list[date]) -> dict[str, dict]:
    base = serie(p, ses, ANGL, [HYG, IEF])
    jnk, faln = serie(p, ses, ANGL, [JNK, IEF]), serie(p, ses, FALN, [HYG, IEF])
    r = {A1: medir(serie(p, ses, ANGL, [HYG, IEF], 2 * COSTO)),
         A2: medir(base[[not OLA[0] <= d < OLA[1] for d in base.fecha]].reset_index(drop=True)),
         A3: medir(jnk), A4: medir(serie(p, ses, ANGL, [HYG, IEF], riesgo=False)),
         A5: medir(faln)}
    r[A3]["pasa"] = r[A3]["pasa"] and completa(jnk, ses) and len(jnk) == len(base)
    r[A5]["pasa"] = bool(r[A5]["total"]["neto"] > 0 and completa(faln, ses))  # pocos años: solo se le pide el mismo signo
    return r


def lectura(completo: bool, base: dict, otros: dict[str, dict]) -> str:
    if not completo:
        return "faltan datos"
    if not base["pasa"]:
        return "no"
    return "pasa y aguanta" if all(r["pasa"] for r in otros.values()) else "pasa, pero no aguanta los ataques"


def main(carpeta: str) -> None:
    del carpeta
    sys.stdout.reconfigure(encoding="utf-8")
    ses = [d for d in calendario_nyse(date(2012, 4, 2), date(2024, 12, 31)) if d < CORTE]
    p = pd.DataFrame({s: yahoo(s) for s in (ANGL, HYG, JNK, IEF, FALN)}).reindex(ses)
    e = serie(p, ses, ANGL, [HYG, IEF])
    if os.getenv("SONDEO"):
        for s in p:
            q = p[s].loc[p[s].first_valid_index():]
            print(s, "desde", q.index[0], "faltan", int(q.isna().sum()), "saltos > 8 %:", int((q.pct_change(fill_method=None).abs() > 0.08).sum()),
                  "días sin cambio %", round(100 * float((q.pct_change(fill_method=None) == 0).mean()), 1))
        print("meses", len(e), "desde", e.fecha.iloc[0], "hasta", e.fecha.iloc[-1], "; con FALN", len(serie(p, ses, FALN, [HYG, IEF])))
        return
    completo = completa(e, ses) and len(e) >= 135
    base = medir(e)
    otros = ataques(p, ses) if completo and base["pasa"] else {}
    lee = lectura(completo, base, otros)

    def linea(h: str, r: dict) -> str:
        t = r["total"]
        return (f"| {h} | {t['n']} | {t['neto']:+.1f} | {t['error']:.1f} | {t['sin_mejor']:+.1f} | {t['peor']:+.0f} | {t['gana']:.0f} | "
                f"{t['p']:.4f} | {r['mitad1']['neto']:+.1f} | {r['mitad2']['neto']:+.1f} | {'sí' if r['pasa'] else 'no'} |")
    w = np.array([pesos(p, ANGL, [HYG, IEF], d) for d in e.fecha])
    txt = ["# LAB-MM12 · resultados", "",
           ("Generado por `herramientas/labmm12.py` con el protocolo de `investigacion/LAB_MM12.md` (subido antes de la corrida). "
            "En pb por mes, después de costos."), "",
           "| prueba | meses | neto | error | sin el mejor 10 % | peor | gana % | p | hasta 2018 | desde 2019 | pasa |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|", linea(BASE, base), *(linea(h, r) for h, r in otros.items()),
           "", f"**Lectura: {lee}.**", "", "## Datos", "",
           f"- Primer mes: entra el {e.fecha.iloc[0]}. Peso medio de la referencia: {w[:, 0].mean():.2f} de HYG y {w[:, 1].mean():.2f} de IEF."]
    if not otros:
        txt += ["- Los ataques no se corrieron porque la prueba principal no pasó."]
    RESULTADOS.write_text("\n".join(txt) + "\n", encoding="utf-8")
    RESUMEN.write_text(json.dumps({"lectura": lee, "base": base, "ataques": otros, "pesos": w.mean(axis=0).tolist()},
                                  ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print("\n".join(txt))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
