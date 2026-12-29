"""LAB-MM10: ¿se acercan a su valor los fondos cerrados que están más baratos de lo normal? (investigacion/LAB_MM10.md)

Precio y valor de los bonos de cada fondo, de Yahoo. 2025+ sellado.
Uso: uv run python -m herramientas.labmm10 CARPETA_DATOS. Con SONDEO definido cuenta fondos y fechas, sin rendimientos."""

from __future__ import annotations

import itertools
import json
import os
import sys
import time
from collections.abc import Callable
from datetime import date

import pandas as pd

from herramientas.lab45 import holm
from herramientas.lab76 import bloque
from herramientas.labmm1 import resumir
from herramientas.labmm3 import RAIZ
from herramientas.labmm8 import archivo, giro
from herramientas.labmm9 import CORTE, LISTA, fondos, yahoo
from probable.adaptador_comparador import calendario_nyse

RESULTADOS = RAIZ / "investigacion" / "LAB_MM10_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labmm10_resumen.json"
INICIO = date(2009, 1, 1)
MITADES = ((INICIO, date(2017, 7, 1)), (date(2017, 7, 1), CORTE))  # el artículo se publicó en junio de 2017
HISTORIA, HISTORIA_MIN, QUINTA, MINIMO = 250, 200, 0.2, 30
COSTO, PRESTAMO = 15e-4, 0.05  # por lado operado; préstamo anual de lo vendido en corto
P1 = "P1 comprar los más baratos, contra la media del grupo"
P2 = "P2 comprar los más baratos y vender los más caros"


# ---------------- reglas ----------------

def fechas(ses: list[date], espera: int = 1) -> list[tuple[date, date, date]]:
    """(señal, entrada, salida). Señal al cierre del mes; se entra `espera` sesiones después y se sale en la entrada siguiente."""
    fines = [i for i, (a, b) in enumerate(itertools.pairwise(ses)) if a.month != b.month and a >= INICIO]
    return [(ses[i], ses[i + espera], ses[j + espera]) for i, j in itertools.pairwise(fines) if j + espera < len(ses)]


def baratos(precio: pd.DataFrame, valor: pd.DataFrame, senal: date) -> pd.Series:
    """Distancia entre precio y valor contra lo normal de cada fondo en las 250 sesiones anteriores. De más barato a más caro."""
    d = (precio / valor - 1).loc[lambda x: x.index <= senal].iloc[-HISTORIA - 1:]
    antes = d.iloc[:-1]
    z = (d.iloc[-1] - antes.mean()) / antes.std().where(lambda s: s > 1e-6)
    return z[antes.notna().sum() >= HISTORIA_MIN].dropna().sort_values(kind="stable")


def periodos(ajustado: pd.DataFrame, precio: pd.DataFrame, valor: pd.DataFrame, ses: list[date],
             espera: int = 1, senales: Callable[[pd.DataFrame, pd.DataFrame, date], pd.Series] = baratos) -> pd.DataFrame:
    filas, antes = [], (pd.Index([]), pd.Index([]))
    for senal, entrada, salida in fechas(ses, espera):
        z = senales(precio, valor, senal)
        t = ajustado.loc[(ajustado.index >= entrada) & (ajustado.index <= salida), z.index]
        t = t.loc[:, t.iloc[0].notna()]  # solo los que tienen precio al entrar, que ya se sabe en ese momento
        r, z = t.ffill().iloc[-1] / t.iloc[0] - 1, z[t.columns]
        n = int(len(z) * QUINTA)
        bajos, altos = z.index[:n], z.index[len(z) - n:]
        if n:
            gb, ga = COSTO * giro(antes[0], bajos), COSTO * giro(antes[1], altos)
            antes = (bajos, altos)
        else:
            gb = ga = 0.0
        filas.append({"fecha": entrada, "salida": salida, "n": len(z), "bajos": r[bajos].mean(), "altos": r[altos].mean(), "media": r.mean(),
                      "costo_bajos": gb, "costo_altos": ga + PRESTAMO * (salida - entrada).days / 365})
    return pd.DataFrame(filas)


def pruebas(k: pd.DataFrame, con_costo: bool = True) -> dict[str, pd.DataFrame]:
    c = 1.0 if con_costo else 0.0

    def ev(x: pd.Series, costo: pd.Series) -> pd.DataFrame:
        return pd.DataFrame({"fecha": k.fecha, "neto": x - costo, "x": x - costo, "costo": costo})
    return {P1: ev(k.bajos - k.media, c * k.costo_bajos), P2: ev(k.bajos - k.altos, c * (k.costo_bajos + k.costo_altos))}


def juzgar(ev: dict[str, pd.DataFrame], completo: bool) -> tuple[dict, dict[str, bool]]:
    res, ps = {}, {}
    for h, e in ev.items():
        r = {"total": resumir(e), "mitad1": resumir(bloque(e, MITADES[0])), "mitad2": resumir(bloque(e, MITADES[1]))}
        r["datos"] = bool(completo and not e.neto.isna().any())
        ps[h] = r["total"]["p"] if r["datos"] and min(r[t]["neto"] for t in ("total", "mitad1", "mitad2")) > 0 else 1.0
        res[h] = r
    return res, holm(ps)


def lectura(res: dict, pasa: dict[str, bool], bruto: dict) -> str:
    if not all(r["datos"] for r in res.values()):
        return "faltan datos"
    if any(pasa.values()):
        return "sirve para seguir: falta el ataque"
    existe = any(min(r[t]["neto"] for t in ("total", "mitad1", "mitad2")) > 0 and r["total"]["p"] < 0.025 for r in bruto.values())
    return "existe, pero no paga el costo" if existe else "no"


# ---------------- datos (solo en el runner) ----------------

def tablas(lista: dict[str, str], ses: list[date], corte: date = CORTE) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Cierre ajustado, cierre visto y valor por participación (Yahoo lo publica como «X» + símbolo + «X»)."""
    a, p, v = {}, {}, {}
    for s in lista:
        for donde, simbolo, ajustado in ((a, s, True), (p, s, False), (v, f"X{s}X", False)):
            x = yahoo(simbolo, ajustado, corte)
            if not x.empty:
                donde[s] = x
            time.sleep(0.3)
    comunes = sorted(set(a) & set(p) & set(v))
    return tuple(pd.DataFrame({s: t[s] for s in comunes}).reindex(ses) for t in (a, p, v))


def main(carpeta: str) -> None:
    del carpeta
    sys.stdout.reconfigure(encoding="utf-8")
    ses = [d for d in calendario_nyse(date(2007, 9, 10), date(2024, 12, 31)) if d < CORTE]
    lista = fondos(archivo(LISTA))
    a, p, v = tablas(lista, ses)
    if os.getenv("SONDEO"):
        d = p / v - 1
        print(len(lista), "fondos;", a.shape[1], "con precio y valor:", list(a.columns))
        for s, _, _ in fechas(ses)[::12]:
            print(s, "con señal", len(baratos(p, v, s)), "; distancia al valor: mediana", round(float(d.loc[s].median()), 3),
                  "min", round(float(d.loc[s].min()), 3), "max", round(float(d.loc[s].max()), 3))
        print("valor que no cambia de un día a otro:", round(float((v.pct_change(fill_method=None) == 0).mean().median()), 2),
              "; saltos de más de 10 %:", int((v.pct_change(fill_method=None).abs() > 0.1).sum().sum()))
        return
    k = periodos(a, p, v, ses)
    completo = len(k) == len(fechas(ses)) and k.n.min() >= MINIMO
    res, pasa = juzgar(pruebas(k), completo)
    bruto, _ = juzgar(pruebas(k, False), completo)

    def linea(h: str, tramo: str, r: dict, fin: str) -> str:
        return (f"| {h} | {tramo} | {r['n']} | {r['neto']:+.1f} | {r['error']:.1f} | {r['sin_mejor']:+.1f} | {r['peor']:+.0f} | "
                f"{r['gana']:.0f} | {r['p']:.4f} | {fin} |")
    txt = ["# LAB-MM10 · resultados", "",
           ("Generado por `herramientas/labmm10.py` con el protocolo de `investigacion/LAB_MM10.md` (subido antes de la corrida). "
            "En pb por mes, después de costos."), "",
           "| prueba | años | meses | neto | error | sin el mejor 10 % | peor | gana % | p | pasa |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for h, r in res.items():
        txt += [linea(h, "2009–2024", r["total"], "sí" if pasa[h] else "no"), linea(h, "2009–jun 2017", r["mitad1"], ""),
                linea(h, "jul 2017–2024", r["mitad2"], ""), linea(f"{h[:2]} antes de costos", "2009–2024", bruto[h]["total"], "")]
    lee = lectura(res, pasa, bruto)
    dato = {"fondos_lista": len(lista), "fondos_usados": a.shape[1], "min_fondos": int(k.n.min()), "meses": len(k),
            "costo_p1_pb": 1e4 * float(k.costo_bajos.mean()), "costo_p2_pb": 1e4 * float((k.costo_bajos + k.costo_altos).mean())}
    txt += ["", f"**Lectura: {lee}.**", "", "## Datos", "",
            f"- Fondos con precio y valor en Yahoo: {a.shape[1]} de {len(lista)}. El mes con menos tuvo {dato['min_fondos']}.",
            f"- Costo medio por mes: {dato['costo_p1_pb']:.1f} pb en P1 y {dato['costo_p2_pb']:.1f} en P2."]
    RESULTADOS.write_text("\n".join(txt) + "\n", encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "lectura": lee, "datos": dato, "neto": res, "bruto": bruto}, ensure_ascii=False,
                                  indent=1, default=float), encoding="utf-8")
    print("\n".join(txt))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
