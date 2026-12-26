"""LAB-MM3: dos flujos con fecha conocida, juzgados en muchos años que no miramos (protocolo en investigacion/LAB_MM3.md).

D1 bonos a fin de mes: regla de LAB-71 (hallada en 2016–2024) → bono del Tesoro a 10 años en 1990–2015.
D2 rebote de enero: perdedoras del año contra el mercado, última sesión de diciembre y cuatro primeras de enero.
2025+ sellado. Uso: uv run python -m herramientas.labmm3 CARPETA_DATOS"""

from __future__ import annotations

import io
import json
import sys
import zipfile
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab39 import costo
from herramientas.lab45 import holm
from herramientas.lab71 import marca_fin_mes
from herramientas.lab76 import bloque
from herramientas.labe1 import FRENCH, TESORO, _bajar, bono_par
from herramientas.labmm1 import resumir
from probable import french

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_MM3_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labmm3_resumen.json"
PERDEDORAS = FRENCH.replace("F-F_Research_Data_Factors_daily", "10_Portfolios_Prior_12_2_Daily")
D1, D2 = "D1 bonos a fin de mes", "D2 rebote de enero"
TRAMOS = {D1: ((date(1990, 1, 1), date(2003, 1, 1)), (date(2003, 1, 1), date(2016, 1, 1))),
          D2: ((date(1994, 1, 1), date(2009, 1, 1)), (date(2009, 1, 1), date(2025, 1, 1)))}
VISTO = (date(2016, 1, 1), date(2025, 1, 1))  # años donde nació la regla de D1: solo descriptivo
COSTO_D1 = costo("IEF")
COSTO_D2 = 60e-4  # ida y vuelta de las perdedoras, incluido el cambio de lista de fin de año, y del mercado
SESIONES_ENERO = 4
MIN_SESIONES = 15


def d1_bonos(exceso: pd.Series) -> pd.DataFrame:
    """Un evento por mes. `exceso`: rendimiento diario del bono menos la letra, con índice de fechas.
    neto: las 3 últimas sesiones menos costo. x: neto menos tres sesiones cualquiera de ese mismo mes."""
    marca = marca_fin_mes(list(exceso.index))
    filas = []
    for _, g in exceso.groupby([f"{d.year}{d.month:02d}" for d in exceso.index]):
        if len(g) < MIN_SESIONES:  # primer mes del archivo a medias
            continue
        fin = marca[g.index]
        bruto = g[fin].sum(min_count=int(fin.sum()))
        filas.append((g.index[-1], bruto - COSTO_D1, bruto - COSTO_D1 - fin.sum() * g[~fin].mean(), COSTO_D1))
    return pd.DataFrame(filas, columns=["fecha", "neto", "x", "costo"])


def d2_enero(perdedoras: pd.Series, mercado: pd.Series) -> pd.DataFrame:
    """Un evento por cambio de año, con fecha en enero: perdedoras menos mercado en las cinco sesiones, menos costo."""
    d = (perdedoras - mercado).sort_index()
    filas = []
    for a in sorted({f.year for f in d.index})[1:]:
        dic = [f for f in d.index if (f.year, f.month) == (a - 1, 12)]
        ene = [f for f in d.index if (f.year, f.month) == (a, 1)]
        if not dic or len(ene) < SESIONES_ENERO:
            continue
        neto = d[[dic[-1], *ene[:SESIONES_ENERO]]].sum(min_count=1 + SESIONES_ENERO) - COSTO_D2
        filas.append((ene[SESIONES_ENERO - 1], neto, neto, COSTO_D2))
    return pd.DataFrame(filas, columns=["fecha", "neto", "x", "costo"])


def juzgar(pruebas: dict[str, pd.DataFrame]) -> tuple[dict, dict[str, bool]]:
    """Holm sobre todas; además el neto debe ser positivo y las dos mitades ir en la misma dirección."""
    res, ps = {}, {}
    for h, ev in pruebas.items():
        t1, t2 = TRAMOS[h]
        todo = bloque(ev, (t1[0], t2[1]))
        meses = {(d.year, d.month) for d in todo.fecha}
        esperados = (t2[1].year - t1[0].year) * (12 if h == D1 else 1)
        datos = todo.x.notna().sum() >= 0.9 * esperados and len(meses) == len(todo)
        todo = todo.loc[todo.x.notna()]
        r = {"total": resumir(todo), "mitad1": resumir(bloque(todo, t1)), "mitad2": resumir(bloque(todo, t2))}
        bien = datos and r["total"]["neto"] > 0 and r["mitad1"]["x"] > 0 and r["mitad2"]["x"] > 0
        ps[h] = r["total"]["p"] if bien else 1.0
        res[h] = {"datos": bool(datos), **r}
    return res, holm(ps)


# ---------------- datos (solo en el runner) ----------------

def _fechas(s: pd.DataFrame | pd.Series) -> pd.DataFrame | pd.Series:
    s = s.copy()
    s.index = [t.date() for t in s.index]
    return s


def leer_french(url: str, carpeta: Path, titulo: str | None) -> pd.DataFrame:
    with zipfile.ZipFile(io.BytesIO(_bajar(url, carpeta / url.rsplit("/", 1)[1]))) as z:
        texto = z.read(z.namelist()[0]).decode("latin-1")
    return _fechas(french._seccion(texto, titulo, faltantes="nan"))


def tasa_10a(carpeta: Path) -> pd.Series:
    partes = []
    for y in range(1990, 2025):
        t = pd.read_csv(io.BytesIO(_bajar(TESORO.format(y=y), carpeta / f"tesoro_{y}.csv")))
        partes.append(pd.Series(t["10 Yr"].to_numpy(dtype=float) / 100, index=pd.to_datetime(t["Date"])))
    s = pd.concat(partes).sort_index()
    return _fechas(s[~s.index.duplicated() & (s.index <= french.CORTE)].dropna())


def fila(nombre: str, tramo: str, r: dict) -> str:
    return (f"| {nombre} | {tramo} | {r['n']} | {r['neto']:+.1f} | {r['x']:+.1f} | {r['error']:.1f} | {r['doble']:+.1f} | "
            f"{r['sin_mejor']:+.1f} | {r['peor']:+.0f} | {r['gana']:.0f} | {r['p']:.4f} |")


def informe(res: dict, pasa: dict[str, bool], visto: dict, notas: list[str]) -> str:
    txt = ["# LAB-MM3 · resultados", "",
           ("Generado por `herramientas/labmm3.py` con el protocolo de `investigacion/LAB_MM3.md` (subido antes de la corrida). "
           "En pb por evento. «Neto» descuenta costos; «contra lo normal» descuenta además lo que rinde un día cualquiera del "
           "mismo mes (D1) y es lo que decide. «Costo doble» y «sin el mejor 10 %» son contra lo normal."), "",
           "| prueba | tramo | eventos | neto | contra lo normal | error | costo doble | sin el mejor 10 % | peor | gana % | p |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for h, r in res.items():
        a, b = TRAMOS[h]
        txt += [fila(h, f"{a[0].year}–{b[1].year - 1} (decide)", r["total"]),
                fila(h, f"{a[0].year}–{a[1].year - 1}", r["mitad1"]), fila(h, f"{b[0].year}–{b[1].year - 1}", r["mitad2"])]
    txt.append(fila(D1, "2016–2024 (ya visto, no decide)", visto))
    txt += ["", "## Veredicto (Holm al 5 % sobre 2)", ""]
    for h, r in res.items():
        txt.append(f"- {h}: **{'PASA' if pasa[h] else ('no pasa' if r['datos'] else 'faltan datos')}**")
    return "\n".join([*txt, "", "## Detalle (descriptivo)", "", *[f"- {n}" for n in notas]]) + "\n"


def notas_d1(ev: pd.DataFrame, mercado: pd.Series, bono: pd.Series) -> list[str]:
    """¿Es la misma señal que el rebalanceo? Separa los meses por quién iba ganando 6 sesiones antes del cierre."""
    t = bloque(ev, (TRAMOS[D1][0][0], TRAMOS[D1][1][1])).set_index("fecha").x.dropna()
    ventaja = {}
    for _, g in (mercado - bono).groupby([f"{d.year}{d.month:02d}" for d in bono.index]):
        ventaja[g.index[-1]] = g.iloc[:-5].sum()
    v = pd.Series(ventaja).reindex(t.index)
    refin = np.array([d.month in (2, 5, 8, 11) for d in t.index])
    return [(f"D1 cuando las acciones iban ganando el mes: {1e4 * t[v > 0].mean():+.1f} pb ({int((v > 0).sum())} meses); "
            f"cuando iban perdiendo: {1e4 * t[v <= 0].mean():+.1f} pb ({int((v <= 0).sum())} meses)"),
            f"D1 en febrero, mayo, agosto y noviembre: {1e4 * t[refin].mean():+.1f} pb; en los demás: {1e4 * t[~refin].mean():+.1f} pb"]


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    dir_ = Path(carpeta)
    f = leer_french(FRENCH, dir_, None)
    p = leer_french(PERDEDORAS, dir_, "Average Value Weighted Returns -- Daily")
    mercado = f["Mkt-RF"] + f["RF"]
    y = tasa_10a(dir_)
    y = y[y.index.isin(f.index)]  # solo días en que también abre la bolsa: es donde se podría operar IEF
    bono = bono_par(y).pct_change().dropna()
    ev1 = d1_bonos(bono - f["RF"].reindex(bono.index))
    ev2 = d2_enero(p["Lo PRIOR"], mercado.reindex(p.index))
    res, pasa = juzgar({D1: ev1, D2: ev2})
    visto = resumir(bloque(ev1, VISTO).dropna())
    por_anio = " · ".join(f"{d.year}: {1e4 * x:+.0f}" for d, x in zip(ev2.fecha, ev2.x) if d >= TRAMOS[D2][0][0])
    notas = [*notas_d1(ev1, mercado.reindex(bono.index), bono), f"D2 por año (enero de cada año): {por_anio}",
             f"Datos: tasa a 10 años {y.index[0]} a {y.index[-1]}; carteras de French hasta {p.index[-1]}"]
    txt = informe(res, pasa, visto, notas)
    RESULTADOS.write_text(txt, encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "detalle": res, "visto_2016_2024": visto}, ensure_ascii=False, indent=1,
                                  default=float), encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1])
